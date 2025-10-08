import os
import time
import sqlite3
from datetime import datetime, date

DB_PATH = "/data/backup_monitor.db"
FOLDER_PATH = "/mnt/DC/0/01"  # change to your backup folder
INTERVAL = 3600  # every hour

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
        created_at TEXT
    )
    """)
    conn.commit()
    conn.close()

def scan_today():
    today = date.today()
    count, total_size = 0, 0

    for root, _, files in os.walk(FOLDER_PATH):
        for file in files:
            path = os.path.join(root, file)
            try:
                mtime = os.path.getmtime(path)
                dt = datetime.fromtimestamp(mtime)
                if dt.date() == today:
                    count += 1
                    total_size += os.path.getsize(path)
            except FileNotFoundError:
                continue
    return count, total_size

def save_report(count, total_size):
    now = datetime.now()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO reports (date, hour, file_count, total_size, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (now.date().isoformat(), now.hour, count, total_size, now.isoformat()))
    conn.commit()
    conn.close()
    print(f"[{now}] Saved report → {count} files, {total_size/1024:.2f} KB")

if __name__ == "__main__":
    init_db()
    while True:
        count, size = scan_today()
        save_report(count, size)
        time.sleep(INTERVAL)  # wait 1 hour

