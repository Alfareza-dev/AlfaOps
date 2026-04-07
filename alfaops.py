import telebot
import psutil
import os
import time
import datetime
import threading
import urllib.request
import subprocess
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import deque
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

os.environ["PATH"] = ":".join([
    os.environ.get("PATH", ""),
    "/usr/local/sbin",
    "/usr/local/bin",
    "/usr/sbin",
    "/usr/bin",
    "/sbin",
    "/bin"
])

TOKEN = 'Your Bot Token'
ADMIN_ID = Your ID Telegram

bot = telebot.TeleBot(TOKEN)

cpu_history = deque([0]*60, maxlen=60)
ram_history = deque([0]*60, maxlen=60)
ssh_last_size = 0


def format_bytes(size):
    power = 1024
    n = 0
    power_labels = {0: 'B', 1: 'KB', 2: 'MB', 3: 'GB', 4: 'TB'}
    while size > power and n < 4:
        size /= power
        n += 1
    return f"{size:.2f} {power_labels[n]}"


def get_os_info():
    try:
        result = subprocess.run(
            ["lsb_release", "-ds"],
            capture_output=True, text=True, timeout=5
        )
        return result.stdout.strip().strip('"') or "Linux"
    except Exception:
        return "Linux"


def get_dashboard_text():
    cpu = psutil.cpu_percent(interval=0.5)
    ram = psutil.virtual_memory()
    wib = datetime.timezone(datetime.timedelta(hours=7))
    now = datetime.datetime.now(tz=wib).strftime("%Y-%m-%d %H:%M:%S") + " WIB"
    os_info = get_os_info()

    text = (
        "🖥️ System Monitor AlfaOps Terhubung.\n"
        "--------------------------------------\n"
        f"🌍 Region          : Singapore (SGP1)\n"
        f"💻 Sistem Operasi  : {os_info}\n"
        f"🔥 Penggunaan CPU  : {cpu}%\n"
        f"🧠 Penggunaan RAM  : {ram.percent}%\n"
        f"⏱️ Terakhir Diperbarui : {now}\n"
        "--------------------------------------\n"
        "👇 Pilih menu metrik atau tindakan di bawah ini:"
    )
    return text


def dashboard_markup():
    markup = InlineKeyboardMarkup()
    markup.row(
        InlineKeyboardButton("💾 Disk", callback_data="cb_disk"),
        InlineKeyboardButton("⏱️ Uptime", callback_data="cb_uptime")
    )
    markup.row(
        InlineKeyboardButton("🌐 Network", callback_data="cb_network"),
        InlineKeyboardButton("⚙️ Top 5", callback_data="cb_top")
    )
    markup.row(
        InlineKeyboardButton("🛠️ Layanan", callback_data="cb_services"),
        InlineKeyboardButton("📦 Pembaruan", callback_data="cb_updates")
    )
    markup.row(InlineKeyboardButton("📊 Grafik Performa", callback_data="cb_visual"))
    markup.row(InlineKeyboardButton("⚡ Tindakan Administratif", callback_data="cb_actions"))
    markup.row(InlineKeyboardButton("🔄 Segarkan Dashboard", callback_data="cb_refresh"))
    return markup


def back_markup():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🔙 Kembali ke Dashboard", callback_data="cb_refresh"))
    return markup


def action_markup():
    markup = InlineKeyboardMarkup()
    markup.row(InlineKeyboardButton("🔄 Restart Nginx", callback_data="act_nginx"))
    markup.row(InlineKeyboardButton("🐳 Daftar Docker", callback_data="act_docker"))
    markup.row(InlineKeyboardButton("🧹 Bersihkan RAM", callback_data="act_clearram"))
    markup.add(InlineKeyboardButton("🔙 Kembali ke Dashboard", callback_data="cb_refresh"))
    return markup


def get_dynamic_services():
    try:
        result = subprocess.run(
            ["systemctl", "list-units", "--type=service", "--state=running", "--no-pager", "--no-legend"],
            capture_output=True, text=True, timeout=10
        )
        lines = result.stdout.strip().split('\n')

        ignore_list = [
            'systemd', 'dbus', 'getty', 'cron', 'rsyslog', 'polkit', 'kmod',
            'apparmor', 'network', 'resolved', 'timesync', 'snapd', 'user@',
            'multipath', 'fwupd', 'accounts', 'irqbalance', 'modem', 'lvm',
            'plymouth', 'acpid', 'syslog', 'cloud', 'blk-availability',
            'console-setup', 'keyboard-setup', 'unattended', 'ufw', 'ssh',
            'fail2ban', 'grub', 'init', 'cryptsetup', 'dev-', 'sys-', 'mount',
            'apport', 'apt-daily', 'dpkg', 'e2scrub'
        ]

        detected = []
        for line in lines:
            parts = line.split()
            if not parts:
                continue
            svc_name = parts[0].replace('.service', '')
            if not any(ignore in svc_name.lower() for ignore in ignore_list):
                detected.append(f"✅ {svc_name.capitalize()}")

        detected.sort()

        if not detected:
            return (
                "ℹ️ Tidak ada layanan aplikasi eksternal yang terdeteksi.\n"
                "\n"
                "💡 Layanan seperti Nginx, Node.js, atau aplikasi kustom\n"
                "   akan muncul di sini secara otomatis setelah diinstal.\n"
                "\n"
                "🔧 Gunakan /cmd untuk memeriksa layanan secara manual:"
            )

        return "\n".join(detected)

    except Exception as e:
        return f"⚠️ Kesalahan pemindaian: {str(e)}"


def generate_performance_graph():
    plt.figure(figsize=(8, 4))
    plt.plot(range(60), list(cpu_history), label="CPU (%)", color="red")
    plt.plot(range(60), list(ram_history), label="RAM (%)", color="blue")
    plt.title("Riwayat Performa Sistem (60 Menit Terakhir)")
    plt.xlabel("Menit")
    plt.ylabel("Persentase (%)")
    plt.legend()
    plt.grid(True)

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    plt.close()
    return buf


@bot.message_handler(commands=['start', 'menu'])
def start_dashboard(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "⛔ Akses ditolak. Anda tidak memiliki otorisasi untuk mengakses sistem ini.")
        return

    bot.send_message(
        message.chat.id,
        get_dashboard_text(),
        reply_markup=dashboard_markup()
    )


@bot.callback_query_handler(func=lambda call: True)
def handle_query(call):
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "⛔ Akses ditolak.")
        return

    action = call.data
    chat_id = call.message.chat.id
    message_id = call.message.message_id

    try:
        if action == "cb_refresh":
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=get_dashboard_text(),
                reply_markup=dashboard_markup()
            )

        elif action == "cb_disk":
            disk = psutil.disk_usage('/')
            text = (
                "💾 Laporan Kapasitas Penyimpanan (Disk)\n"
                "--------------------------------------\n"
                f"🗄️ Total Kapasitas    : {format_bytes(disk.total)}\n"
                f"📊 Kapasitas Terpakai : {format_bytes(disk.used)} ({disk.percent}%)\n"
                f"✅ Sisa Kapasitas     : {format_bytes(disk.free)}\n"
            )
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=back_markup())

        elif action == "cb_uptime":
            boot_time = psutil.boot_time()
            uptime_seconds = time.time() - boot_time
            uptime_string = str(datetime.timedelta(seconds=int(uptime_seconds)))
            load1, load5, load15 = os.getloadavg()
            load_text = f"{load1:.2f}, {load5:.2f}, {load15:.2f} (1m, 5m, 15m)"
            text = (
                "⏱️ Laporan Uptime & Load Average\n"
                "--------------------------------------\n"
                f"🚀 Waktu Aktif (Uptime)      : {uptime_string}\n"
                f"📈 Rata-rata Beban (Load Avg) : {load_text}\n"
            )
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=back_markup())

        elif action == "cb_network":
            net_io = psutil.net_io_counters()
            try:
                public_ip = urllib.request.urlopen("https://api.ipify.org", timeout=5).read().decode("utf8")
            except Exception:
                public_ip = "Gagal memuat IP."
            text = (
                "🌐 Laporan Jaringan (Network I/O)\n"
                "--------------------------------------\n"
                f"📍 Alamat IP Publik         : {public_ip}\n"
                f"⬇️ Total Data Diunduh (RX)  : {format_bytes(net_io.bytes_recv)}\n"
                f"⬆️ Total Data Diunggah (TX) : {format_bytes(net_io.bytes_sent)}\n"
            )
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=back_markup())

        elif action == "cb_top":
            text = "⚙️ Laporan 5 Proses Teratas (Berdasarkan CPU)\n--------------------------------------\n"
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
            top_processes = sorted(processes, key=lambda p: p['cpu_percent'] or 0, reverse=True)[:5]
            for p in top_processes:
                text += f"🔹 [{p['pid']}] {p['name']} | CPU: {p['cpu_percent']}% | RAM: {p['memory_percent']:.1f}%\n"
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=back_markup())

        elif action == "cb_services":
            dynamic_services = get_dynamic_services()
            text = (
                "🛠️ Laporan Layanan Inti (Services)\n"
                "--------------------------------------\n"
                f"{dynamic_services}\n"
                "--------------------------------------\n"
                "💡 Sistem memindai layanan ini secara otomatis."
            )
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=back_markup())

        elif action == "cb_updates":
            bot.answer_callback_query(call.id, "Mengecek repositori... Mohon tunggu.")
            try:
                result = subprocess.run(
                    ["apt", "list", "--upgradable"],
                    capture_output=True, text=True, timeout=30
                )
                lines = result.stdout.strip().split('\n')
                count = len(lines) - 1 if len(lines) > 1 else 0
                text = (
                    "📦 Laporan Pembaruan Sistem\n"
                    "--------------------------------------\n"
                    f"✅ Terdapat {count} paket yang siap diperbarui."
                )
            except Exception as e:
                text = (
                    "📦 Cek Pembaruan\n"
                    "--------------------------------------\n"
                    f"⚠️ Gagal memeriksa pembaruan: {str(e)}"
                )
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=back_markup())

        elif action == "cb_visual":
            bot.answer_callback_query(call.id, "Membangun grafik performa...")
            photo = generate_performance_graph()
            bot.send_photo(chat_id, photo, caption="📊 Grafik Riwayat Performa CPU dan RAM")

        elif action == "cb_actions":
            text = (
                "⚡ Panel Tindakan Administratif\n"
                "--------------------------------------\n"
                "Pilih tindakan yang ingin dieksekusi pada server:"
            )
            bot.edit_message_text(text, chat_id=chat_id, message_id=message_id, reply_markup=action_markup())

        elif action == "act_nginx":
            result = subprocess.run(
                ["sudo", "systemctl", "restart", "nginx"],
                capture_output=True, text=True, timeout=15
            )
            if result.returncode == 0:
                bot.answer_callback_query(call.id, "✅ Nginx berhasil di-restart.")
            else:
                bot.answer_callback_query(call.id, f"❌ Gagal restart Nginx: {result.stderr.strip()[:100]}")

        elif action == "act_docker":
            result = subprocess.run(
                ["docker", "ps", "-a", "--format", "{{.Names}} - {{.Status}}"],
                capture_output=True, text=True, timeout=10
            )
            out = result.stdout.strip()
            text = (
                "🐳 Daftar Kontainer Docker\n"
                "--------------------------------------\n"
                f"{out if out else 'Tidak ada kontainer yang ditemukan.'}"
            )
            bot.send_message(chat_id, text)

        elif action == "act_clearram":
            result = subprocess.run(
                ["sudo", "sh", "-c", "sync && echo 3 > /proc/sys/vm/drop_caches"],
                capture_output=True, text=True, timeout=15
            )
            if result.returncode == 0:
                bot.answer_callback_query(call.id, "✅ Page cache berhasil dibersihkan.")
            else:
                bot.answer_callback_query(call.id, f"❌ Gagal membersihkan RAM: {result.stderr.strip()[:100]}")

    except Exception as e:
        bot.answer_callback_query(call.id, f"⚠️ Terjadi kesalahan: {str(e)[:100]}")


def monitor_ssh_auth():
    global ssh_last_size
    log_path = "/var/log/auth.log"
    if not os.path.exists(log_path):
        return
    try:
        current_size = os.path.getsize(log_path)
        if ssh_last_size == 0:
            ssh_last_size = current_size
            return
        if current_size > ssh_last_size:
            with open(log_path, "r") as f:
                f.seek(ssh_last_size)
                new_lines = f.readlines()
            ssh_last_size = current_size
            for line in new_lines:
                if "Accepted password" in line or "Accepted publickey" in line:
                    parts = line.split()
                    try:
                        user = parts[8]
                        ip = parts[10]
                        timestamp = f"{parts[0]} {parts[1]} {parts[2]}"
                        bot.send_message(
                            ADMIN_ID,
                            f"🚨 *PERINGATAN KEAMANAN*\n"
                            f"Login SSH berhasil terdeteksi!\n\n"
                            f"👤 User     : `{user}`\n"
                            f"🌐 IP        : `{ip}`\n"
                            f"🕐 Waktu     : `{timestamp}`",
                            parse_mode="Markdown"
                        )
                    except IndexError:
                        pass
    except Exception:
        pass


def proactive_alert_system():
    while True:
        try:
            cpu = psutil.cpu_percent(interval=1)
            ram = psutil.virtual_memory()

            cpu_history.append(cpu)
            ram_history.append(ram.percent)

            monitor_ssh_auth()

            if cpu > 90.0 or ram.available < (0.10 * ram.total):
                alert_msg = (
                    "⚠️ PERINGATAN SISTEM KRITIS ⚠️\n"
                    "--------------------------------------\n"
                    f"🔥 Penggunaan CPU saat ini : {cpu}%\n"
                    f"🧠 Sisa RAM Tersedia       : {format_bytes(ram.available)} ({100 - ram.percent:.1f}%)\n"
                    "--------------------------------------\n"
                    "🚨 Tindakan administratif segera disarankan."
                )
                bot.send_message(ADMIN_ID, alert_msg)
        except Exception:
            pass
        time.sleep(60)


@bot.message_handler(commands=['cmd'])
def execute_terminal_command(message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        bot.reply_to(
            message,
            "⚠️ *Format salah!*\n\n"
            "Gunakan: `/cmd <perintah_terminal>`\n"
            "Contoh : `/cmd df -h`",
            parse_mode="Markdown"
        )
        return

    command = parts[1].strip()

    wait_msg = bot.reply_to(message, f"⚙️ Mengeksekusi: `{command}`...", parse_mode="Markdown")

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=15
        )

        stdout = result.stdout.strip()
        stderr = result.stderr.strip()

        output_parts = []
        if stdout:
            output_parts.append(f"📤 *stdout:*\n```\n{stdout}\n```")
        if stderr:
            output_parts.append(f"⚠️ *stderr:*\n```\n{stderr}\n```")
        if not stdout and not stderr:
            output_parts.append("✅ Perintah selesai dieksekusi tanpa output.")

        exit_code_icon = "✅" if result.returncode == 0 else "❌"
        header = (
            f"🖥️ *Hasil Eksekusi Terminal*\n"
            f"┌─ Perintah    : `{command}`\n"
            f"└─ Kode Keluar : {exit_code_icon} `{result.returncode}`"
        )

        full_output = header + "\n\n" + "\n\n".join(output_parts)

        MAX_LENGTH = 3500
        if len(full_output) > MAX_LENGTH:
            full_output = full_output[:MAX_LENGTH] + "\n\n`... [output dipotong karena terlalu panjang]`"

        bot.delete_message(message.chat.id, wait_msg.message_id)
        bot.reply_to(message, full_output, parse_mode="Markdown")

    except subprocess.TimeoutExpired:
        bot.delete_message(message.chat.id, wait_msg.message_id)
        bot.reply_to(
            message,
            f"⏰ *Batas Waktu Terlampaui!*\n\n"
            f"Perintah `{command}` tidak selesai dalam 15 detik dan dihentikan paksa.\n\n"
            f"💡 _Hindari perintah interaktif seperti `top`, `ping`, atau `tail -f`._",
            parse_mode="Markdown"
        )

    except Exception as e:
        try:
            bot.delete_message(message.chat.id, wait_msg.message_id)
        except Exception:
            pass
        bot.reply_to(
            message,
            f"🔥 *Terjadi Kesalahan Sistem!*\n\n"
            f"```\n{str(e)}\n```",
            parse_mode="Markdown"
        )


alert_thread = threading.Thread(target=proactive_alert_system, daemon=True)
alert_thread.start()

print("🚀 Sistem AlfaOps [Production — Linux] beroperasi di latar belakang...")
bot.infinity_polling()