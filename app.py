import streamlit as st
import yfinance as yf
import psycopg2
import pandas as pd
import numpy as np

def get_db():
    return psycopg2.connect(dbname='stock_vibe', user='stock_user', password='vibe_pass', host='localhost')

st.title('🚀 Stock Utility System')
ticker = st.text_input('Enter Ticker', value='NVDA').upper()

if ticker:
    data = yf.download(ticker, period='1mo')
    if not data.empty:
        st.subheader(f'Price Trend: {ticker}')
        st.line_chart(data['Close'])
        raw_val = data['Close'].values[-1]
        current_price = float(raw_val[0] if isinstance(raw_val, (np.ndarray, list, pd.Series)) else raw_val)
        if st.button(f'Save {ticker} @ '):
            try:
                conn = get_db()
                cur = conn.cursor()
                cur.execute('INSERT INTO stocks (ticker, price) VALUES (%s, %s)', (ticker, current_price))
                conn.commit()
                cur.close()
                conn.close()
                st.success('Saved to Postgres!')
            except Exception as e:
                st.error(f'DB Error: {e}')

if st.checkbox('Show Database Records'):
    try:
        conn = get_db()
        df = pd.read_sql('SELECT * FROM stocks ORDER BY timestamp DESC', conn)
        st.write(df)
        conn.close()
    except:
        st.info('No records found.')
