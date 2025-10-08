from flask import Flask, render_template_string
import sqlite3
import os

DB_PATH = os.getenv("DB_PATH", "/data/backup_monitor.db")

app = Flask(__name__)

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Backup Monitor Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f5f5f5; color: #333; margin: 20px; }
        h1 { text-align: center; }
        table { border-collapse: collapse; width: 100%; margin-top: 20px; background: white; box-shadow: 0 0 5px rgba(0,0,0,0.1); }
        th, td { padding: 10px 12px; border-bottom: 1px solid #ddd; text-align: left; }
        th { background-color: #007bff; color: white; position: sticky; top: 0; }
        tr:hover { background-color: #f1f1f1; }
        footer { text-align: center; margin-top: 20px; font-size: 13px; color: #777; }
    </style>
</head>
<body>
    <h1>📊 Backup Monitor Dashboard</h1>
    <table>
        <tr>
            <th>Date</th>
            <th>Hour</th>
            <th>File Count</th>
            <th>File Size (MB)</th>
            <th>Folder Path</th>
            <th>Created At</th>
        </tr>
        {% for r in reports %}
        <tr>
            <td>{{ r['date'] }}</td>
            <td>{{ r['hour'] }}</td>
            <td>{{ r['file_count'] }}</td>
            <td>{{ "%.2f"|format(r['total_size']/1024/1024) }}</td>
            <td>{{ r['folder_path'] }}</td>
            <td>{{ r['created_at'] }}</td>
        </tr>
        {% endfor %}
    </table>
    <footer>Backup Monitor © {{ year }}</footer>
</body>
</html>
"""

@app.route("/")
def index():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("""
        SELECT date, hour, file_count, total_size, folder_path, created_at
        FROM reports
        ORDER BY date DESC, hour DESC
        LIMIT 100
    """)
    reports = c.fetchall()
    conn.close()
    return render_template_string(TEMPLATE, reports=reports, year=2025)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
