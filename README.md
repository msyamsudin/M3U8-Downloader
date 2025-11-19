# M3U8 Downloader

CLI tool multi-thread untuk download video HLS (.m3u8) dengan resume, kontrol interaktif, dan konversi otomatis ke MP4.

<img width="1483" height="762" alt="image" src="https://github.com/user-attachments/assets/d6cf3911-ec85-4ec9-9602-2e1499e2fd3e" />

## Fitur Utama
- Multi-thread (default 3, bisa diatur)
- Resume otomatis jika terputus
- Pause/Resume (tekan `P`), Stop aman (tekan `S` atau `Q`)
- Otomatis merge + convert ke MP4 pakai FFmpeg
- Support custom Referer & User-Agent
- Retry + exponential backoff

## Prasyarat
- Python 3.6+
- FFmpeg (wajib untuk konversi MP4)  
  → Download: https://ffmpeg.org/download.html  
  → Tambahkan folder `bin` ke PATH  
  → Cek: `ffmpeg -version`

## Instalasi
```bash
git clone https://github.com/...  # atau download ZIP
cd folder-proyek
pip install -r requirements.txt
```

## Cara Pakai

### 1. Mode Interaktif (paling mudah)
```bash
python main.py
```
Ikuti prompt: URL → Referer → User-Agent → folder → nama file → jumlah thread.

### 2. Mode CLI (cepat / script)
```bash
python main.py "https://example.com/video.m3u8" [opsi]
```

**Opsi penting:**
| Opsi              | Alias | Keterangan                              | Default                |
|-------------------|-------|-----------------------------------------|------------------------|
| --name            | -n    | Nama file output (tanpa .mp4)           | nama otomatis          |
| --output          | -o    | Folder tujuan                           | ./downloads            |
| --referer         | -r    | Referer header                          | https://www.patreon.com|
| --user-agent      | -u    | 1=Chrome, 2=Safari, 3=Firefox, atau string custom | Chrome Windows |
| --workers         | -w    | Jumlah thread                           | 3                      |

**Contoh:**
```bash
# Simpel
python main.py "https://example.com/playlist.m3u8" -n "Film Ku"

# Full custom
python main.py "https://example.com/playlist.m3u8" -n "Tutorial" -o "D:/Video" -r "https://kursus.com" -u 2 -w 10
```

## Kontrol Saat Download Berjalan
- `P` → Pause / Resume
- `S` atau `Q` → Stop + simpan progress (bisa dilanjutkan nanti)

## Troubleshooting
- FFmpeg not found → segmen .ts tetap tersimpan, tapi tidak jadi MP4
- 403 Forbidden → set `--referer` dan `--user-agent` yang sesuai
- Stuck → cek internet, tool akan retry otomatis

## Lisensi
Open Source
