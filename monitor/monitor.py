import os
import time
import sqlite3
from datetime import datetime, timedelta, date

DB_PATH = "/data/backup_monitor.db"
BASE_PATH = "/mnt/DC"   # mount point of your Windows share
INTERVAL = 3600         # run every hour
INTERVAL_HOURS = 1      # filter waktu: file 1 jam terakhir

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        hour INTEGER,
        file_count INTEGER,
        total_size INTEGER,
        folder_path TEXT,
        created_at TEXT
    )
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS file_changes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_id INTEGER,
        file_path TEXT,
        modified_time TEXT,
        file_size INTEGER,
        FOREIGN KEY(report_id) REFERENCES reports(id)
    )
    """)
    conn.commit()
    conn.close()

def get_backup_path(base=BASE_PATH):
    now = datetime.now()
    month_mod = now.month % 2           # month modulus 2
    day = f"{now.day:02d}"
    hour = f"{now.hour:02d}"
    return f"{base}/{month_mod}/{day}/{hour}"

# 🔹 Scan hanya file yang dimodifikasi dalam 1 jam terakhir
def scan_folder(folder):
    files = []
    cutoff = datetime.now() - timedelta(hours=INTERVAL_HOURS)

    if not os.path.isdir(folder):
        print(f"⚠️ Folder not found: {folder}")
        return files

    for root, _, filenames in os.walk(folder):
        for file in filenames:
            path = os.path.join(root, file)
            try:
                mtime = os.path.getmtime(path)
                dt = datetime.fromtimestamp(mtime)
                if dt >= cutoff:  # hanya file 1 jam terakhir
                    size = os.path.getsize(path)
                    files.append((path, dt.isoformat(), size))
            except FileNotFoundError:
                continue
            except PermissionError:
                print(f"🚫 Tidak bisa akses: {path}")
                continue
    return files

def save_report(files, folder):
    now = datetime.now()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # summary
    c.execute("""
        INSERT INTO reports (date, hour, file_count, total_size, folder_path, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        now.date().isoformat(),
        now.hour,
        len(files),
        sum(f[2] for f in files),
        folder,
        now.isoformat()
    ))
    report_id = c.lastrowid

    # details
    if files:
        c.executemany("""
            INSERT INTO file_changes (report_id, file_path, modified_time, file_size)
            VALUES (?, ?, ?, ?)
        """, [(report_id, f[0], f[1], f[2]) for f in files])

    conn.commit()
    conn.close()
    print(f"[{now}] {folder} → {len(files)} files, {sum(f[2] for f in files)/1024/1024:.2f} MB")

if __name__ == "__main__":
    init_db()
    while True:
        folder = get_backup_path(BASE_PATH)
        files = scan_folder(folder)
        save_report(files, folder)
        time.sleep(INTERVAL)  # wait 1 hour
