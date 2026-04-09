<div align="center">

# 🖥️ AlfaOps

### *Your Infrastructure, Always Under Control.*

**AlfaOps** adalah Telegram Bot berbasis Python yang dirancang sebagai **asisten manajemen infrastruktur VPS multi-server**. Dibangun di atas `pyTelegramBotAPI` dan berjalan secara native via **Systemd**, bot ini memberi Anda akses penuh ke metrik sistem, manajemen layanan, sistem backup otomatis, serta eksekusi terminal — langsung dari genggaman Anda.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Ubuntu%20%7C%20Linux-orange?style=for-the-badge&logo=linux)](https://ubuntu.com/)
[![Telegram](https://img.shields.io/badge/Bot-Telegram-2CA5E0?style=for-the-badge&logo=telegram)](https://core.telegram.org/bots)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

</div>

---

## 📋 Daftar Isi

- [✨ Fitur Utama](#-fitur-utama)
- [🗺️ Alur Navigasi](#️-alur-navigasi)
- [🔧 Prasyarat](#-prasyarat)
- [🚀 Panduan Instalasi](#-panduan-instalasi)
- [⚙️ Konfigurasi Backup (Rclone)](#️-konfigurasi-backup-rclone)
- [🔩 Konfigurasi Systemd](#-konfigurasi-systemd)
- [📡 Perintah Bot](#-perintah-bot)
- [🗂️ Struktur Proyek](#️-struktur-proyek)
- [🔒 Catatan Keamanan](#-catatan-keamanan)
- [🤝 Kontribusi](#-kontribusi)

---

## ✨ Fitur Utama

### 🏢 Multi-Server Navigation
Halaman awal bot menampilkan **panel pemilihan server** yang menunjukkan status masing-masing server secara visual sebelum masuk ke dashboard:

```
🏢 Pusat Kontrol AlfaOps
--------------------------------------
Silakan pilih server yang ingin Anda kelola:

1. IP 68.183.230.90 | Status: 🛑 | Region: SGP-1
2. IP 168.144.45.81 | Status: 🟢 | Region: SGP-2
--------------------------------------
     [ 🛑 Server 1 ]  [ 🟢 Server 2 ]
```

- **Server Offline (🛑):** Menampilkan pop-up alert "Akses Ditolak: Server sedang Offline" — pesan utama tidak berubah.
- **Server Online (🟢):** Langsung masuk ke dashboard server dengan semua menu metrik.

---

### 📊 Live Dashboard
Pantau kondisi server secara real-time langsung dari Telegram:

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
Menghasilkan **grafik visual PNG** riwayat penggunaan CPU dan RAM selama **60 menit terakhir** menggunakan `matplotlib`. Grafik dikirim langsung ke chat Telegram Anda untuk analisis tren beban server.

---

### 🚨 Proactive Alert System
Bot berjalan di latar belakang (**thread terpisah**) dan secara proaktif mengirim notifikasi ke Anda jika:

- 🔥 **CPU melebihi 90%** penggunaan
- 🧠 **RAM tersisa di bawah 10%** dari total kapasitas
- 🔐 **Login SSH berhasil** terdeteksi di `/var/log/auth.log` (dilengkapi informasi user, IP, dan timestamp)

> Sistem ini berjalan setiap **60 detik** tanpa interaksi dari pengguna.

---

### 💻 Remote Terminal (`/cmd`)
Eksekusi perintah Linux secara langsung dari chat Telegram. Output disajikan dalam format code block yang rapi:

- ✅ Hanya dapat diakses oleh `ADMIN_ID` yang terdaftar
- ⏱️ **Timeout 15 detik** — mencegah bot hang akibat perintah interaktif
- ✂️ Output otomatis dipotong jika melebihi 3.500 karakter
- 📤 `stdout` dan `stderr` ditampilkan secara terpisah

---

### ⚡ Tindakan Administratif
Panel aksi cepat via inline keyboard Telegram:

| Aksi | Perintah Sistem |
|---|---|
| 🔄 Restart Nginx | `sudo systemctl restart nginx` |
| 🐳 Daftar Docker | `docker ps -a` |
| 🧹 Bersihkan RAM | `sync && echo 3 > /proc/sys/vm/drop_caches` |

#### 🔍 Diagnosis Nginx Otomatis (Dual-Command)
Jika restart Nginx **gagal**, bot tidak hanya berhenti — ia langsung menjalankan **dua perintah diagnosis sekaligus** dan mengirimkan laporannya:

```
❌ Nginx Gagal Di-restart!
--------------------------------------
🔍 [1] Syntax Check (nginx -t):
  nginx: [emerg] bind() to 0.0.0.0:80 failed...

--------------------------------------
📋 [2] Runtime Log (journalctl -u nginx -n 10):
  Apr 09 10:00:01 nginx[1234]: Address already in use
--------------------------------------
💡 Periksa konflik port atau syntax config di atas.
```

- **`nginx -t`** → mendeteksi kesalahan syntax di file konfigurasi
- **`journalctl -u nginx -n 10 --no-pager`** → menangkap error runtime asli seperti konflik port

---

### ☁️ Sistem Auto-Backup
Sistem backup lengkap yang berjalan di **thread terpisah**, menjamin backup tidak memblokir operasional bot:

#### 🕐 Jadwal Otomatis
Backup dijalankan secara otomatis dua kali sehari menggunakan library `schedule`:

| Waktu | Zona | Trigger |
|---|---|---|
| 12:00 | WIB (UTC+7) | Otomatis |
| 00:00 | WIB (UTC+7) | Otomatis |

#### 🔄 Proses Backup (5 Langkah)

```
A  Notifikasi mulai dikirim ke Telegram
│
B  Dump Database
│  └── docker compose exec -T db mysqldump ... > backup.sql
│      (Flag -T untuk kompatibilitas subprocess non-TTY)
│
C  Archiving ke Tarball
│  └── tar -czf BackupSGP1_YYYY-MM-DD_HH-MM_XXXXX.tar.gz backup.sql uploads/
│      (Tidak memerlukan package zip — built-in di semua Linux)
│
D  Upload ke Google Drive
│  ├── rclone copy → upload file
│  └── rclone link → dapatkan public link
│
E  Kirim Notifikasi ke Telegram
   ├── Jika ukuran ≤ 50 MB → kirim file + link GDrive
   └── Jika ukuran > 50 MB → kirim link GDrive saja
```

#### 🧹 Cleanup Otomatis
File sementara (`backup.sql` dan `.tar.gz`) dihapus otomatis di blok `finally` setelah semua proses selesai, bahkan jika terjadi error.

#### 📥 Menu Kelola Backup
Tersedia panel backup interaktif yang dapat diakses dari dashboard:

| Tombol | Fungsi |
|---|---|
| 🔄 Backup Sekarang | Jalankan backup manual secara instan |
| 📥 Ambil Backup Terakhir | Tampilkan info & link backup terakhir |
| ⚙️ Pengaturan Backup | Lihat konfigurasi jadwal dan destinasi |

---

## 🗺️ Alur Navigasi

```
/start atau /menu
       │
       ▼
🏢 Pusat Kontrol AlfaOps  (Server Selection)
       │
   ┌───┴───┐
   ▼       ▼
🛑 Server  🟢 Server 2
(Alert)    │
           ▼
     📊 Dashboard Server 2
           │
    ┌──────┼──────┐
    ▼      ▼      ▼
  Metrik  ⚡ Aksi  ☁️ Backup
  (Disk,  (Nginx,  (Backup
  RAM...) Docker)  Menu)
    │      │        │
    └──────┴────────┘
           │
           ▼ 🔙 Kembali ke Dashboard
     📊 Dashboard Server 2
           │
           ▼ 🔙 Kembali ke Daftar Server
     🏢 Pusat Kontrol AlfaOps
```

---

## 🔧 Prasyarat

Sebelum instalasi, pastikan VPS Anda memenuhi persyaratan berikut:

| Kebutuhan | Versi Minimum | Keterangan |
|---|---|---|
| Sistem Operasi | Ubuntu 20.04 LTS | atau distro Linux setara |
| Python | 3.10+ | Wajib untuk pyTelegramBotAPI terbaru |
| pip | Terbaru | `pip install --upgrade pip` |
| Docker + Compose | v2+ | Untuk dump database |
| Rclone | Terbaru | Untuk upload Google Drive |
| Akses | User dengan `sudo` | Untuk Nginx & RAM management |
| Token | Telegram Bot Token | Dari [@BotFather](https://t.me/BotFather) |

### 📦 Dependensi Python

```
pyTelegramBotAPI
psutil
matplotlib
schedule
```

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

### 4. Konfigurasi Bot

Edit file `alfaops.py` dan sesuaikan variabel-variabel berikut:

```python
TOKEN      = 'ISI_DENGAN_BOT_TOKEN_ANDA'   # Dari @BotFather
ADMIN_ID   = 123456789                      # Telegram User ID Anda
BACKUP_DIR = "/root/lapor_sekolah"          # Path absolut direktori project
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

## ⚙️ Konfigurasi Backup (Rclone)

Sistem backup membutuhkan **Rclone** yang sudah terkonfigurasi dengan remote Google Drive bernama `drive`.

### 1. Instalasi Rclone

```bash
curl https://rclone.org/install.sh | sudo bash
```

### 2. Konfigurasi Remote Google Drive

```bash
rclone config
```

Ikuti wizard interaktif:
- Pilih `n` (New remote)
- Nama remote: **`drive`** *(harus persis sama)*
- Pilih provider: `drive` (Google Drive)
- Autentikasi menggunakan browser

### 3. Buat Folder Destinasi

```bash
rclone mkdir drive:AutoBackup_SGP1
```

### 4. Verifikasi Koneksi

```bash
rclone lsd drive:
```

Output yang diharapkan akan menampilkan folder `AutoBackup_SGP1`.

> ⚠️ **Penting:** Nama remote **wajib** `drive` dan folder tujuan **wajib** `AutoBackup_SGP1` agar sesuai dengan konfigurasi di dalam `alfaops.py`.

---

## 🔩 Konfigurasi Systemd

Agar bot berjalan **24/7 secara otomatis** — termasuk restart otomatis jika crash dan menyala kembali saat server reboot.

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

### 5. Deploy Update ke VPS

Setiap kali ada perubahan kode, gunakan perintah berikut untuk update bot:

```bash
# Salin file terbaru ke VPS
scp alfaops.py root@IP_VPS_ANDA:/root/AlfaOps/alfaops.py

# Restart service untuk membaca perubahan
sudo systemctl restart alfaops.service

# Verifikasi berjalan normal
sudo systemctl status alfaops.service
```

---

## 📡 Perintah Bot

Seluruh perintah hanya dapat digunakan oleh `ADMIN_ID` yang terdaftar.

| Perintah | Fungsi |
|---|---|
| `/start` | Membuka halaman Pusat Kontrol (pemilihan server) |
| `/menu` | Sama dengan `/start` |
| `/cmd <perintah>` | Menjalankan perintah terminal Linux secara langsung |

### Contoh Penggunaan `/cmd`

```
/cmd df -h
/cmd free -m
/cmd systemctl status nginx
/cmd docker ps -a
/cmd cat /etc/os-release
/cmd ls -la /var/log
/cmd tail -n 50 /var/log/syslog
/cmd ps aux --sort=-%mem | head -10
/cmd rclone lsd drive:
```

---

## 🗂️ Struktur Proyek

```
AlfaOps/
├── alfaops.py              # Script utama bot
├── requirements.txt        # Dependensi Python
├── venv/                   # Virtual environment (tidak di-commit)
└── README.md               # Dokumentasi ini
```

### Arsitektur Thread

Bot menjalankan **3 thread** secara paralel:

| Thread | Fungsi | Interval |
|---|---|---|
| `main thread` | Polling pesan & callback Telegram | Realtime |
| `alert_thread` | Monitor CPU/RAM/SSH & kirim notifikasi | 60 detik |
| `backup_scheduler_thread` | Cek jadwal & eksekusi backup otomatis | 30 detik |

---

## 🔒 Catatan Keamanan

> **⚠️ BACA SEBELUM MENGGUNAKAN**

Bot ini memiliki akses yang **sangat tinggi** ke sistem server Anda.

### ❌ Perintah yang DILARANG via `/cmd`

| Kategori | Contoh | Alasan |
|---|---|---|
| Interaktif | `top`, `htop`, `nano`, `vim` | Bot akan hang dan timeout |
| Streaming | `ping`, `tail -f`, `watch` | Tidak pernah selesai sebelum timeout |
| Upgrade besar | `apt upgrade`, `apt dist-upgrade` | Akan dipotong paksa di 15 detik — berbahaya |
| Perintah destruktif | `rm -rf /`, `dd if=/dev/zero` | Konsekuensi ireversibel pada server |

### ✅ Rekomendasi Keamanan

- 🔑 **Jangan pernah membagikan `TOKEN` atau `ADMIN_ID`** ke siapapun
- 🔄 **Rotasi token** secara berkala via [@BotFather](https://t.me/BotFather) jika dicurigai bocor
- 🔐 Batasi izin baca file konfigurasi:
  ```bash
  chmod 600 /root/AlfaOps/alfaops.py
  ```
- 🛡️ Bot ini **tidak mengenkripsi** perintah yang dikirim — gunakan hanya di jaringan yang Anda percaya
- 📋 Aktifkan **Two-Factor Authentication (2FA)** pada akun Telegram Anda
- 🧱 Pastikan firewall VPS (`ufw`) hanya membuka port yang diperlukan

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
