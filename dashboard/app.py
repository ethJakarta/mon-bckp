import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "/data/backup_monitor.db"

def load_reports():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM reports ORDER BY created_at DESC", conn)
    conn.close()
    return df

def load_file_changes(report_id):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM file_changes WHERE report_id = ?", conn, params=(report_id,))
    conn.close()
    return df

st.set_page_config(page_title="Backup Monitor", layout="wide")
st.title("📂 Backup Monitoring Dashboard")

reports = load_reports()

if reports.empty:
    st.warning("No data yet...")
else:
    st.subheader("Hourly Summary")
    st.dataframe(reports)   # 👈 now includes folder_path column

    # st.subheader("📈 Files Modified Per Hour")
    # chart = reports.groupby("hour")["file_count"].sum().reset_index()
    # st.bar_chart(chart.set_index("hour"))

    # st.subheader("📦 Total Size Modified (KB)")
    # chart_size = reports.groupby("hour")["total_size"].sum().reset_index()
    # chart_size["total_size_kb"] = chart_size["total_size"] / 1024
    # st.line_chart(chart_size.set_index("hour")["total_size_kb"])

    st.subheader("🔍 File Details")
    report_id = st.selectbox("Select a report:", reports["id"])
    details = load_file_changes(report_id)
    if details.empty:
        st.info("No file details for this report.")
    else:
        st.dataframe(details)

