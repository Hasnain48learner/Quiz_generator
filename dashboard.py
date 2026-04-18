import streamlit as st
import sqlite3
import pandas as pd
from config import config
import os

st.title("Smart City ANPR - Operations Dashboard")

if os.path.exists(config.DB_PATH):
    conn = sqlite3.connect(config.DB_PATH)
    try:
        df = pd.read_sql("SELECT * FROM anpr_logs ORDER BY timestamp DESC LIMIT 100", conn)
        
        st.write("### Recent Detections")
        st.dataframe(df)

        if not df.empty:
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Counted Today", len(df))
            with col2:
                success_rate = len(df[df.status == "ACCEPTED"]) / len(df) * 100 if len(df)>0 else 0
                st.metric("OCR Accept Rate", f"{success_rate:.2f}%")
    except Exception as e:
        st.error("Database schema not initialized fully yet.")
else:
    st.warning("Database not found. Await system execution.")
