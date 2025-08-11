# 🎵 GEKAI Discord Music Bot

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Discord](https://img.shields.io/badge/Discord-GEKAI%20Bot-7289DA?logo=discord&logoColor=white)](https://discord.gg/your-invite)

**GEKAI tarafından geliştirilen yeni nesil Discord müzik botu** 🎶  
YouTube & Spotify entegrasyonu, yüksek kaliteli ses akışı, otomatik kanal yönetimi ve güçlü hata toleranslı sistem ile kusursuz müzik deneyimi!

---

## ✨ Özellikler

- 🎵 **YouTube & Spotify Entegrasyonu**
- 🔊 **Otomatik Ses Kanalı Yönetimi**
- 📱 **Mobil Uyumlu Komutlar**
- 🎧 **Yüksek Kaliteli Ses Akışı**
- 🔄 **Otomatik Playlist İşleme**
- 📊 **Gelişmiş Çalma Listesi Yönetimi**
- 🛡️ **Hata Toleranslı Sistem**
- ⚡ **Hızlı ve Stabil Performans**

---

## 🚀 Kurulum

### Gereksinimler
- Python **3.8+**
- [FFmpeg](https://ffmpeg.org/download.html)
- Discord Bot Token
- Spotify API Anahtarları

### Adım Adım Kurulum

1️⃣ **Projeyi İndir veya Klonla**  
```bash
git clone https://github.com/GEKAI/discord-music-bot.git
cd discord-music-bot
```

2️⃣ **Bağımlılıkları Kur**  
```bash
pip install -r requirements.txt
```

3️⃣ **.env Dosyasını Düzenle**  
`.env` dosyasına kendi bilgilerinizi girin:  
```env
DISCORD_TOKEN=discord_bot_tokeniniz
SPOTIFY_CLIENT_ID=spotify_client_id
SPOTIFY_CLIENT_SECRET=spotify_client_secret
```

4️⃣ **FFmpeg Kurulumunu Kontrol Et**  
Windows için [FFmpeg indir](https://ffmpeg.org/download.html) ve PATH'e ekleyin.  
Linux/Mac için:
```bash
sudo apt install ffmpeg
```

5️⃣ **Botu Başlat**  
```bash
python music_bot.py
```

---

## 📜 Komutlar

| Komut | Açıklama |
|-------|----------|
| `!play <şarkı>` | Belirtilen şarkıyı çalar |
| `!playlist <spotify_playlist_url>` | Spotify playlist çalar |
| `!skip` | Mevcut şarkıyı atlar |
| `!queue` | Çalma listesini gösterir |
| `!leave` | Botu ses kanalından çıkarır |

---

## 📄 Lisans

Bu proje **MIT Lisansı** ile lisanslanmıştır.  
Geliştirici: **GEKAI**  
Ayrıntılar için [LICENSE](LICENSE) dosyasına göz atın.
