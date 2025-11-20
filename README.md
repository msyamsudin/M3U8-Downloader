# ⬇️ M3U8 Downloader (CLI)

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-green)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange)](https://github.com/msyamsudin/M3U8-Streaming/blob/main/LICENSE)


Tool **multi-thread** untuk mengunduh video **HLS (.m3u8)** melalui terminal.  
Mendukung **resume otomatis**, **kontrol interaktif**, serta **konversi otomatis ke MP4** menggunakan FFmpeg.

---

## ⚡ Fitur Utama

| Fitur | Deskripsi |
|-------|-----------|
| 🔥 **Multi-thread** | Unduh cepat (default 3, dapat diatur) |
| ♻️ **Resume Otomatis** | Lanjut otomatis jika koneksi terputus |
| ⏯️ **Kontrol Interaktif** | Pause/Resume `P`, Stop aman `S` / `Q` |
| 🎞️ **Otomatis Convert MP4** | Merge + convert ke `.mp4` memakai FFmpeg |
| 🔐 **Header Kustom** | Custom `Referer` & `User-Agent` |
| 🔁 **Retry Pintar** | Otomatis retry + exponential backoff |

---

## 📌 Prasyarat

| Software | Keterangan |
|----------|------------|
| Python | Versi **3.8+** |
| FFmpeg | Wajib untuk menghasilkan MP4 |

📥 **Download FFmpeg:** https://ffmpeg.org/download.html  
➕ Tambahkan folder `bin` ke **PATH**  
🔎 Cek instalasi dengan:
```bash
ffmpeg -version
````

---

## 📦 Instalasi

```bash
git clone https://github.com/msyamsudin/M3U8-Downloader.git
cd M3U8-Downloader
pip install -r requirements.txt
```

---

## ▶️ Cara Penggunaan

### 1) Mode Interaktif (paling mudah)

```bash
python main.py
```

Masukkan informasi sesuai prompt:
URL → Referer → User-Agent → Folder → Nama File → Jumlah Thread.

---

### 2) Mode CLI (cepat & cocok untuk script)

```bash
python main.py "https://example.com/video.m3u8" [opsi]
```

#### 🧰 Opsi CLI Penting

| Opsi           | Alias | Fungsi                                            | Default                   |
| -------------- | ----- | ------------------------------------------------- | ------------------------- |
| `--name`       | `-n`  | Nama file output (tanpa `.mp4`)                   | Nama otomatis             |
| `--output`     | `-o`  | Folder penyimpanan                                | `./downloads`             |
| `--referer`    | `-r`  | Header Referer                                    | `https://www.patreon.com` |
| `--user-agent` | `-u`  | 1=Chrome, 2=Safari, 3=Firefox, atau string custom | Chrome Windows            |
| `--workers`    | `-w`  | Jumlah thread                                     | `3`                       |

#### 📍 Contoh Penggunaan

```bash
# Paling simpel
python main.py "https://example.com/playlist.m3u8" -n "Film Ku"

# Full custom
python main.py "https://example.com/playlist.m3u8" -n "Tutorial" -o "D:/Video" -r "https://kursus.com" -u 2 -w 10
```

---

## 🎛️ Kontrol Saat Download Berjalan

| Tombol    | Fungsi                                            |
| --------- | ------------------------------------------------- |
| `P`       | Pause / Resume                                    |
| `S` / `Q` | Stop aman (progress tersimpan, bisa lanjut nanti) |

---

## 🛠️ Troubleshooting

| Masalah                  | Solusi                                                      |
| ------------------------ | ----------------------------------------------------------- |
| `FFmpeg not found`       | Segmen `.ts` tetap tersimpan, tetapi tidak diubah ke `.mp4` |
| `403 Forbidden`          | Atur `--referer` dan `--user-agent` yang sesuai             |
| Download lambat / macet  | Cek koneksi, tool akan retry otomatis                       |
| Hasil tidak bisa diputar | Beberapa server memakai enkripsi → belum didukung           |

---

## 📄 Lisensi

Proyek ini bersifat **Open Source**.
Silakan gunakan, modifikasi, dan distribusikan sesuai lisensi yang digunakan.