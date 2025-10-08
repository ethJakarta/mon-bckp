import sqlite3
import pandas as pd
import streamlit as st

DB_PATH = "/data/backup_monitor.db"

def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM reports ORDER BY created_at DESC", conn)
    conn.close()
    return df

st.set_page_config(page_title="Backup Monitor", layout="wide")
st.title("📂 Backup Monitoring Dashboard")

df = load_data()

if df.empty:
    st.warning("No data yet...")
else:
    st.subheader("Hourly Report")
    st.dataframe(df)

    st.subheader("📈 Files Modified Per Hour")
    chart = df.groupby("hour")["file_count"].sum().reset_index()
    st.bar_chart(chart.set_index("hour"))

    st.subheader("📦 Total Size Modified (KB)")
    chart_size = df.groupby("hour")["total_size"].sum().reset_index()
    chart_size["total_size_kb"] = chart_size["total_size"] / 1024
    st.line_chart(chart_size.set_index("hour")["total_size_kb"])

