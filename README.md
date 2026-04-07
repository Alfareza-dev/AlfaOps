<div align="center">

# 🖥️ AlfaOps

### *Your Infrastructure, Always Under Control.*

**AlfaOps** adalah Telegram Bot berbasis Python yang dirancang sebagai **asisten manajemen infrastruktur VPS** generasi berikutnya. Dibangun di atas `pyTelegramBotAPI` dan berjalan secara native via **Systemd**, bot ini memberi Anda akses penuh ke metrik sistem, manajemen layanan, serta eksekusi terminal — langsung dari genggaman Anda.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Ubuntu%20%7C%20Linux-orange?style=for-the-badge&logo=linux)](https://ubuntu.com/)
[![Telegram](https://img.shields.io/badge/Bot-Telegram-2CA5E0?style=for-the-badge&logo=telegram)](https://core.telegram.org/bots)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

</div>

---

## 📋 Daftar Isi

- [✨ Fitur Utama](#-fitur-utama)
- [🔧 Prasyarat](#-prasyarat)
- [🚀 Panduan Instalasi](#-panduan-instalasi)
- [⚙️ Konfigurasi Systemd](#️-konfigurasi-systemd)
- [📡 Perintah Bot](#-perintah-bot)
- [🗂️ Struktur Proyek](#️-struktur-proyek)
- [🔒 Catatan Keamanan](#-catatan-keamanan)
- [🤝 Kontribusi](#-kontribusi)

---

## ✨ Fitur Utama

### 📊 Live Dashboard
Pantau kondisi server secara real-time langsung dari Telegram. Dashboard diperbarui setiap kali diminta dan menampilkan metrik komprehensif:

| Metrik | Detail |
|---|---|
| 🔥 CPU | Persentase penggunaan CPU saat ini |
| 🧠 RAM | Persentase memory terpakai & tersisa |
| 💾 Disk | Total, terpakai, dan sisa kapasitas penyimpanan |
| ⏱️ Uptime | Durasi server aktif sejak boot terakhir |
| 📈 Load Average | Rata-rata beban sistem (1m / 5m / 15m) |
| 🌐 Network I/O | Total data masuk (RX) dan keluar (TX) |
| 📍 Public IP | Alamat IP publik VPS secara dinamis |

---

### 🛠️ Dynamic Service Discovery
AlfaOps memindai **semua layanan yang aktif** via `systemctl` secara otomatis. Layanan sistem bawaan Linux difilter secara cerdas, sehingga hanya layanan aplikasi eksternal yang Anda instal (seperti **Nginx**, **Docker**, **MySQL**, **PM2**, dsb.) yang ditampilkan — tanpa konfigurasi manual.

---

### 📉 Performance Graph
Menghasilkan **grafik visual PNG** riwayat penggunaan CPU dan RAM selama **60 menit terakhir** menggunakan `matplotlib`. Kirim grafik langsung ke chat Telegram Anda untuk analisis tren beban server.

---

### 🚨 Proactive Alert System
Bot berjalan di latar belakang (**thread terpisah**) dan secara proaktif mengirim notifikasi ke Anda jika:

- 🔥 **CPU melebihi 90%** penggunaan
- 🧠 **RAM tersisa di bawah 10%** dari total kapasitas
- 🔐 **Login SSH berhasil** terdeteksi di `/var/log/auth.log` (dengan informasi user, IP, dan timestamp)

> Sistem ini berjalan setiap **60 detik** tanpa interaksi dari pengguna.

---

### 💻 Remote Terminal (`/cmd`)
Eksekusi perintah Linux secara langsung dari chat Telegram. Output disajikan dalam format Markdown code block yang rapi, dengan fitur keamanan bawaan:

- ✅ Hanya dapat diakses oleh `ADMIN_ID` yang terdaftar
- ⏱️ **Timeout 15 detik** — mencegah bot hang akibat perintah interaktif
- ✂️ Output otomatis dipotong jika melebihi 3.500 karakter
- 📤 `stdout` dan `stderr` ditampilkan secara terpisah

---

### 📦 Update Checker
Cek daftar paket sistem yang menunggu pembaruan via `apt list --upgradable` — langsung dari panel Tindakan Administratif tanpa perlu SSH manual ke server.

---

### ⚡ Tindakan Administratif
Panel aksi cepat via inline keyboard Telegram:

| Aksi | Fungsi |
|---|---|
| 🔄 Restart Nginx | `sudo systemctl restart nginx` |
| 🐳 Daftar Docker | Menampilkan semua kontainer via `docker ps -a` |
| 🧹 Bersihkan RAM | `sync && echo 3 > /proc/sys/vm/drop_caches` |

---

## 🔧 Prasyarat

Sebelum instalasi, pastikan VPS Anda memenuhi persyaratan berikut:

| Kebutuhan | Versi Minimum |
|---|---|
| Sistem Operasi | Ubuntu 20.04 LTS atau lebih baru |
| Python | 3.10+ |
| pip | Terbaru |
| venv | Bawaan Python 3 |
| Akses | User dengan hak `sudo` |
| Token | Telegram Bot Token dari [@BotFather](https://t.me/BotFather) |

---

## 🚀 Panduan Instalasi

### 1. Clone Repositori

```bash
git clone https://github.com/Alfareza-dev/AlfaOps.git
cd AlfaOps
```

### 2. Buat & Aktifkan Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instal Dependensi

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> Jika file `requirements.txt` belum tersedia, instal secara manual:
> ```bash
> pip install pyTelegramBotAPI psutil matplotlib
> ```

### 4. Konfigurasi Bot

Edit file `alfaops.py` dan sesuaikan dua variabel berikut:

```python
TOKEN    = 'ISI_DENGAN_BOT_TOKEN_ANDA'  # Dari @BotFather
ADMIN_ID = 123456789                    # Telegram User ID Anda
```

> Untuk mendapatkan Telegram User ID Anda, kirim pesan ke [@userinfobot](https://t.me/userinfobot).

### 5. Uji Coba Manual

```bash
python3 alfaops.py
```

Jika output menampilkan:
```
🚀 Sistem AlfaOps [Production — Linux] beroperasi di latar belakang...
```
maka bot berhasil berjalan. Hentikan dengan `Ctrl + C` dan lanjutkan ke konfigurasi Systemd.

---

## ⚙️ Konfigurasi Systemd

Agar bot berjalan **24/7 secara otomatis** di latar belakang — termasuk restart otomatis jika crash dan menyala kembali saat server reboot — konfigurasikan sebagai layanan Systemd.

### 1. Buat File Unit Layanan

```bash
sudo nano /etc/systemd/system/alfaops.service
```

### 2. Isi dengan Konfigurasi Berikut

```ini
[Unit]
Description=AlfaOps — Telegram VPS Management Bot
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/AlfaOps
Environment="PATH=/root/AlfaOps/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
ExecStart=/root/AlfaOps/venv/bin/python3 /root/AlfaOps/alfaops.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

> ⚠️ Sesuaikan `WorkingDirectory` dan path `ExecStart` dengan lokasi instalasi Anda jika berbeda dari `/root/AlfaOps`.

### 3. Aktifkan & Jalankan Layanan

```bash
# Muat ulang konfigurasi Systemd
sudo systemctl daemon-reload

# Aktifkan agar berjalan otomatis saat boot
sudo systemctl enable alfaops.service

# Jalankan layanan sekarang
sudo systemctl start alfaops.service
```

### 4. Verifikasi Status

```bash
# Cek status layanan
sudo systemctl status alfaops.service

# Pantau log secara real-time
sudo journalctl -u alfaops.service -f
```

Output yang diharapkan:
```
● alfaops.service - AlfaOps — Telegram VPS Management Bot
     Loaded: loaded (/etc/systemd/system/alfaops.service; enabled)
     Active: active (running) since ...
```

---

## 📡 Perintah Bot

Seluruh perintah hanya dapat digunakan oleh `ADMIN_ID` yang terdaftar. Pengguna lain akan diabaikan secara diam-diam.

| Perintah | Fungsi |
|---|---|
| `/start` | Membuka dashboard utama dengan inline keyboard |
| `/menu` | Sama dengan `/start` — membuka dashboard |
| `/cmd <perintah>` | Menjalankan perintah terminal Linux secara langsung |

### Contoh Penggunaan `/cmd`

```
/cmd df -h
/cmd free -m
/cmd systemctl status nginx
/cmd cat /etc/os-release
/cmd ls -la /var/log
/cmd tail -n 50 /var/log/syslog
/cmd ps aux --sort=-%mem | head -10
```

---

## 🗂️ Struktur Proyek

```
AlfaOps/
├── alfaops.py          # Script utama bot
├── requirements.txt    # Dependensi Python
├── venv/               # Virtual environment (tidak di-commit)
└── README.md           # Dokumentasi ini
```

---

## 🔒 Catatan Keamanan

> **⚠️ BACA SEBELUM MENGGUNAKAN**

Bot ini memiliki akses yang **sangat tinggi** ke sistem server Anda. Harap perhatikan batasan berikut:

### ❌ Perintah yang DILARANG via `/cmd`

| Kategori | Contoh | Alasan |
|---|---|---|
| Interaktif | `top`, `htop`, `nano`, `vim` | Bot akan hang dan timeout |
| Streaming | `ping`, `tail -f`, `watch` | Tidak pernah selesai sebelum timeout |
| Upgrade besar | `apt upgrade`, `apt dist-upgrade` | Akan dipotong paksa di 15 detik — berbahaya |
| Perintah berbahaya | `rm -rf /`, `dd if=/dev/zero` | Konsekuensi ireversibel pada server |

### ✅ Rekomendasi Keamanan

- 🔑 **Jangan pernah membagikan `TOKEN` atau `ADMIN_ID`** ke siapapun
- 🔄 **Rotasi token** secara berkala via [@BotFather](https://t.me/BotFather) jika dicurigai bocor
- 🔐 Pastikan file `alfaops.py` hanya dapat dibaca oleh `root`:
  ```bash
  chmod 600 /root/AlfaOps/alfaops.py
  ```
- 🛡️ Bot ini **tidak enkripsi** perintah yang dikirim — gunakan hanya di jaringan yang Anda percaya
- 📋 Aktifkan **Two-Factor Authentication (2FA)** pada akun Telegram Anda sebagai lapisan perlindungan tambahan

---

## 🤝 Kontribusi

Kontribusi, laporan bug, dan saran fitur sangat disambut.

1. Fork repositori ini
2. Buat branch fitur baru: `git checkout -b feat/nama-fitur`
3. Commit perubahan Anda: `git commit -m 'feat: tambah fitur X'`
4. Push ke branch: `git push origin feat/nama-fitur`
5. Buka **Pull Request** ke branch `main`

---

<div align="center">

**Dibuat dengan ❤️ oleh [Alfareza](https://www.alfareza.site/)**

*AlfaOps — Because your server deserves more than just uptime.*

</div>
