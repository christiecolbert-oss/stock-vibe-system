import streamlit as st
import yfinance as yf
import psycopg2
import pandas as pd
import numpy as np

def get_db():
    return psycopg2.connect(dbname="stock_vibe", user="stock_user", password="vibe_pass", host="localhost")

st.set_page_config(page_title="Stock Vibe", layout="wide")
st.title("🚀 Stock Utility System")

# SIDEBAR
st.sidebar.header("Your Watchlist")
try:
    conn = get_db()
    watchlist = pd.read_sql("SELECT DISTINCT ticker FROM stocks", conn)['ticker'].tolist()
    conn.close()
except:
    watchlist = ["NVDA", "AAPL", "TSLA"]

selected_ticker = st.sidebar.selectbox("Quick Select", options=watchlist)
ticker = st.text_input("Search Ticker", value=selected_ticker).upper()

if ticker:
    data = yf.download(ticker, period="1mo")
    if not data.empty:
        st.subheader(f"Price Trend: {ticker}")
        st.line_chart(data['Close'])
        raw_val = data['Close'].values[-1]
        current_price = float(raw_val[0] if isinstance(raw_val, (np.ndarray, list, pd.Series)) else raw_val)
        
        if st.button(f"Save {ticker} @ ${current_price:.2f}"):
            conn = get_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO stocks (ticker, price) VALUES (%s, %s)", (ticker, current_price))
            conn.commit()
            st.success(f"Saved {ticker}!")
            st.rerun()

if st.checkbox("Show Database History"):
    conn = get_db()
    st.write(pd.read_sql("SELECT * FROM stocks ORDER BY timestamp DESC", conn))
    conn.close()
