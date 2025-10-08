import os
import sqlite3
from datetime import datetime

BASE_PATH = "/mnt/DC"
DB_PATH = "../data/backup_monitor2.db"

def get_backup_path(base=BASE_PATH):
    now = datetime.now()
    month_mod = now.month % 2
    day = f"{now.day:02d}"
    hour = f"{now.hour:02d}"
    return f"{base}/{month_mod}/{day}/{hour}"

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Tabel summary
    c.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        waktu_scan TEXT,
        folder TEXT,
        jumlah_file INTEGER,
        total_size_mb REAL
    )
    """)

    # Tabel detail file
    c.execute("""
    CREATE TABLE IF NOT EXISTS file_changes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_id INTEGER,
        path TEXT,
        modified_time TEXT,
        size_mb REAL,
        FOREIGN KEY(report_id) REFERENCES reports(id)
    )
    """)

    conn.commit()
    conn.close()

def scan_folder(folder):
    files = []
    now = datetime.now()
    cutoff = now.replace(minute=0, second=0, microsecond=0)

    if not os.path.isdir(folder):
        print(f"⚠️ Folder not found: {folder}")
        return files

    for root, _, filenames in os.walk(folder):
        for file in filenames:
            path = os.path.join(root, file)
            try:
                mtime = os.path.getmtime(path)
                dt = datetime.fromtimestamp(mtime)
                if cutoff <= dt <= now:
                    size = os.path.getsize(path)
                    files.append((path, dt, size))
            except (FileNotFoundError, PermissionError):
                continue
    return files

def save_to_db(folder, files):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    now = datetime.now()
    total_size_mb = sum(f[2] for f in files) / 1024 / 1024
    jumlah_file = len(files)

    # Simpan summary report
    c.execute("""
        INSERT INTO reports (waktu_scan, folder, jumlah_file, total_size_mb)
        VALUES (?, ?, ?, ?)
    """, (now.strftime("%Y-%m-%d %H:%M:%S"), folder, jumlah_file, total_size_mb))
    report_id = c.lastrowid

    # Simpan detail file
    for f in files:
        c.execute("""
            INSERT INTO file_changes (report_id, path, modified_time, size_mb)
            VALUES (?, ?, ?, ?)
        """, (report_id, f[0], f[1].strftime("%Y-%m-%d %H:%M:%S"), f[2] / 1024 / 1024))

    conn.commit()
    conn.close()

def print_report(files, folder):
    now = datetime.now()
    total_size_mb = sum(f[2] for f in files) / 1024 / 1024

    print("=" * 80)
    print(f"[{now.strftime('%Y-%m-%d %H:%M:%S')}] Folder: {folder}")
    print(f"🕒 Waktu cek : {now.strftime('%H:%M:%S')} (dari {now.replace(minute=0, second=0).strftime('%H:%M')})")
    print(f"📄 File ditemukan : {len(files)}")
    print(f"💾 Total ukuran   : {total_size_mb:.2f} MB\n")

    if files:
        print("🗂️ File yang diubah dalam jam ini:")
        for f in files:
            print(f"  • {f[0]} ({f[2]/1024/1024:.2f} MB, modified: {f[1].strftime('%Y-%m-%d %H:%M:%S')})")
    else:
        print("⚙️ Tidak ada file yang diubah sejak awal jam ini.")
    print("=" * 80)

if __name__ == "__main__":
    init_db()
    folder = get_backup_path(BASE_PATH)
    files = scan_folder(folder)
    print_report(files, folder)
    save_to_db(folder, files)
