import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
import yt_dlp
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import asyncio
from collections import deque

# Çevre değişkenlerini yükle
load_dotenv()

# Değişkenleri al
TOKEN = os.getenv('DISCORD_TOKEN', '').strip('" ')
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID', '').strip('" ')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET', '').strip('" ')

# Hata kontrolü
if not TOKEN:
    print("HATA: Discord token bulunamadı!")
    exit()

if not SPOTIFY_CLIENT_ID:
    print("HATA: Spotify Client ID bulunamadı!")
    exit()

if not SPOTIFY_CLIENT_SECRET:
    print("HATA: Spotify Client Secret bulunamadı!")
    exit()

print("✅ Discord Token yüklendi")
print("✅ Spotify Client ID yüklendi")
print("✅ Spotify Client Secret yüklendi")

# Spotify istemcisini yapılandır
try:
    sp = spotipy.Spotify(auth_manager=SpotifyClientCredentials(
        client_id=SPOTIFY_CLIENT_ID,
        client_secret=SPOTIFY_CLIENT_SECRET
    ))
    print("✅ Spotify bağlantısı başarılı")
except Exception as e:
    print(f"❌ Spotify bağlantı hatası: {e}")
    exit()

# Bot ayarları
bot = commands.Bot(command_prefix='!', intents=discord.Intents.all())
song_queue = {}
voice_clients = {}

# yt-dlp ayarları
ytdl_opts = {
    'format': 'bestaudio/best',
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
}

ffmpeg_options = {
    'options': '-vn',
    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5'
}

ytdl = yt_dlp.YoutubeDL(ytdl_opts)

# Bot başlangıcı
@bot.event
async def on_ready():
    print(f'{bot.user} olarak giriş yapıldı!')
    print('------')

# Otomatik ses kanalına katılma
async def auto_join(ctx):
    if ctx.guild.id not in voice_clients:
        if ctx.author.voice:
            channel = ctx.author.voice.channel
            try:
                voice_client = await channel.connect(
                    timeout=30.0,
                    reconnect=True,
                    self_deaf=True,
                    self_mute=False
                )
                voice_clients[ctx.guild.id] = voice_client
                await ctx.send(f"🔊 {channel} kanalına katıldım!")
                return True
            except asyncio.TimeoutError:
                await ctx.send("⏱️ Ses kanalına bağlanırken zaman aşımı!")
                return False
            except Exception as e:
                await ctx.send(f"❌ Bağlantı hatası: {str(e)}")
                return False
        else:
            await ctx.send("⚠️ Bir ses kanalında olmalısınız!")
            return False
    return True

# Ses kanalından ayrıl
@bot.command(name='leave', help='Botu ses kanalından çıkarır')
async def leave(ctx):
    if ctx.guild.id in voice_clients:
        await voice_clients[ctx.guild.id].disconnect()
        del voice_clients[ctx.guild.id]
        if ctx.guild.id in song_queue:
            del song_queue[ctx.guild.id]
        await ctx.send("👋 Ses kanalından ayrıldım!")
    else:
        await ctx.send("⚠️ Herhangi bir ses kanalında değilim!")

# Şarkı çal (otomatik katılım ile)
@bot.command(name='play', help='Şarkıyı çalar')
async def play(ctx, *, query):
    # Otomatik ses kanalına katıl
    if not await auto_join(ctx):
        return
    
    voice_client = voice_clients.get(ctx.guild.id)
    
    # Kuyruğu başlat
    if ctx.guild.id not in song_queue:
        song_queue[ctx.guild.id] = deque()
    
    # YouTube'dan şarkı bilgilerini al
    loop = asyncio.get_event_loop()
    try:
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(query, download=False))
    except Exception as e:
        await ctx.send(f"❌ Şarkı bulunamadı: {str(e)}")
        return
    
    if 'entries' in data:
        # Playlist ise
        for entry in data['entries']:
            song_queue[ctx.guild.id].append(entry['url'])
        await ctx.send(f"📀 **{data['title']}** playlist'i kuyruğa eklendi!")
    else:
        # Tek şarkı ise
        song_queue[ctx.guild.id].append(data['url'])
        await ctx.send(f"🎵 **{data['title']}** kuyruğa eklendi!")
    
    # Çalmaya başla
    if not voice_client.is_playing():
        await play_next(ctx)

# Spotify playlist'i çal
@bot.command(name='playlist', help='Spotify playlist\'ini çalar')
async def playlist(ctx, playlist_url):
    # Otomatik ses kanalına katıl
    if not await auto_join(ctx):
        return
    
    voice_client = voice_clients.get(ctx.guild.id)
    
    # Kuyruğu başlat
    if ctx.guild.id not in song_queue:
        song_queue[ctx.guild.id] = deque()
    
    # Playlist ID'sini URL'den çıkar
    playlist_id = playlist_url.split('/')[-1].split('?')[0]
    
    try:
        # Playlist bilgilerini al
        playlist = sp.playlist(playlist_id)
        tracks = playlist['tracks']['items']
        
        await ctx.send(f"🔄 **{playlist['name']}** playlist'i işleniyor...")
        
        added_count = 0
        for item in tracks:
            track = item['track']
            artists = ', '.join([artist['name'] for artist in track['artists']])
            song_name = f"{artists} - {track['name']}"
            
            # YouTube'dan şarkı ara
            loop = asyncio.get_event_loop()
            try:
                data = await loop.run_in_executor(None, lambda: ytdl.extract_info(f"ytsearch:{song_name}", download=False))
            except:
                continue
            
            if 'entries' in data and data['entries']:
                song_url = data['entries'][0]['url']
                song_queue[ctx.guild.id].append(song_url)
                added_count += 1
        
        if added_count > 0:
            await ctx.send(f"✅ Playlist'ten {added_count} şarkı kuyruğa eklendi!")
            if not voice_client.is_playing():
                await play_next(ctx)
        else:
            await ctx.send("❌ Playlist'te desteklenen şarkı bulunamadı!")
            
    except Exception as e:
        await ctx.send(f"❌ Playlist işlenirken hata oluştu: {str(e)}")

# Bir sonraki şarkıyı çal
async def play_next(ctx):
    voice_client = voice_clients.get(ctx.guild.id)
    
    if ctx.guild.id in song_queue and song_queue[ctx.guild.id]:
        url = song_queue[ctx.guild.id].popleft()
        
        def after_playing(error):
            if error:
                print(f'Player error: {error}')
            coro = play_next(ctx)
            fut = asyncio.run_coroutine_threadsafe(coro, bot.loop)
            try:
                fut.result()
            except Exception as e:
                print(f'Error in play_next: {e}')
        
        try:
            player = discord.FFmpegPCMAudio(url, **ffmpeg_options)
            voice_client.play(player, after=after_playing)
            
            # Şarkı bilgilerini al
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=False))
            await ctx.send(f"🎶 Çalınıyor: **{data['title']}**")
        except Exception as e:
            await ctx.send(f"❌ Şarkı çalınamadı: {str(e)}")
            await play_next(ctx)
    else:
        # Kuyruk boşsa 1 dakika bekle ve ayrıl
        await ctx.send("📭 Kuyruk boş! 1 dakika içinde ayrılacağım...")
        await asyncio.sleep(60)
        
        # Hala çalmıyorsa ve kuyruk boşsa ayrıl
        if ctx.guild.id in voice_clients and not voice_clients[ctx.guild.id].is_playing():
            if ctx.guild.id in song_queue and not song_queue[ctx.guild.id]:
                await voice_clients[ctx.guild.id].disconnect()
                del voice_clients[ctx.guild.id]
                if ctx.guild.id in song_queue:
                    del song_queue[ctx.guild.id]
                await ctx.send("👋 Ses kanalından ayrıldım!")

# Şarkıyı atla
@bot.command(name='skip', help='Mevcut şarkıyı atlar')
async def skip(ctx):
    voice_client = voice_clients.get(ctx.guild.id)
    
    if voice_client and voice_client.is_playing():
        voice_client.stop()
        await ctx.send("⏭️ Şarkı atlandı!")
    else:
        await ctx.send("⚠️ Şu an çalan bir şarkı yok!")

# Çalma listesini göster
@bot.command(name='queue', help='Çalma listesini gösterir')
async def queue(ctx):
    if ctx.guild.id in song_queue and song_queue[ctx.guild.id]:
        queue_list = "\n".join([f"{i+1}. Şarkı {i+1}" for i in range(len(song_queue[ctx.guild.id]))])
        await ctx.send(f"📋 **Çalma Listesi ({len(song_queue[ctx.guild.id])} şarkı):**\n{queue_list}")
    else:
        await ctx.send("📭 Çalma listesi boş!")

# Botu çalıştır
try:
    bot.run(TOKEN)
except Exception as e:
    print(f"Bot çalıştırılırken hata: {e}")