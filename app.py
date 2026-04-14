import streamlit as st
import yfinance as yf
import psycopg2
import pandas as pd
import plotly.express as px
import numpy as np

def get_db():
    return psycopg2.connect(dbname="stock_vibe", user="stock_user", password="vibe_pass", host="localhost")

st.set_page_config(page_title="Stock Vibe Portfolio", layout="wide")
st.title("💰 Stock Portfolio System")

# --- 1. PORTFOLIO CALCULATION & PIE CHART ---
try:
    conn = get_db()
    df_p = pd.read_sql("SELECT ticker, SUM(shares) as total_shares FROM stocks GROUP BY ticker", conn)
    conn.close()
    
    if not df_p.empty and df_p['total_shares'].sum() > 0:
        tickers = df_p['ticker'].tolist()
        live_data = yf.download(tickers, period="1d")['Close'].iloc[-1]
        
        if len(tickers) == 1:
            df_p['current_price'] = float(live_data)
        else:
            df_p['current_price'] = df_p['ticker'].map(live_data)
            
        df_p['total_value'] = df_p['total_shares'] * df_p['current_price']
        
        # Display Totals
        st.metric("Total Portfolio Value", f"${df_p['total_value'].sum():,.2f}")

        # Allocation Pie/Donut Chart
        fig = px.pie(df_p, values='total_value', names='ticker', 
                     title='Portfolio Allocation', hole=0.4,
                     color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Your portfolio is empty. Search for a stock in the sidebar to add shares!")
except Exception as e:
    st.error(f"Waiting for database connection... {e}")

# --- 2. SIDEBAR: SEARCH & ADD ---
st.sidebar.header("Navigation")
ticker_input = st.sidebar.text_input("Search Ticker (e.g., NVDA, TSLA)").upper()

if ticker_input:
    data = yf.download(ticker_input, period="1mo")
    if not data.empty:
        st.subheader(f"Market Performance: {ticker_input}")
        st.line_chart(data['Close'])
        
        cur_price = float(data['Close'].iloc[-1])
        st.sidebar.write(f"**Current Price:** ${cur_price:.2f}")

        shares = st.sidebar.number_input("How many shares do you own?", min_value=0.0, step=1.0)
        if st.sidebar.button(f"Save {ticker_input} to Portfolio"):
            conn = get_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO stocks (ticker, price, shares) VALUES (%s, %s, %s)", 
                       (ticker_input, cur_price, shares))
            conn.commit()
            conn.close()
            st.sidebar.success(f"Added {shares} shares!")
            st.rerun()
    else:
        st.sidebar.error("Ticker not found.")

# --- 3. TRANSACTION HISTORY ---
if st.checkbox("Show Trade History"):
    conn = get_db()
    st.write(pd.read_sql("SELECT ticker, price, shares, timestamp FROM stocks ORDER BY timestamp DESC", conn))
    conn.close()
