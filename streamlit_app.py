import streamlit as st

import streamlit as st
import yfinance as yf
import pandas as pd
import requests
import matplotlib.pyplot as plt

# --- SETTINGS ---
NEWS_API_KEY = "5ea2d6d490e04751a92309179cb02b14"

# --- APP INTERFACE ---
st.title("🚀 Smart Stock Advisor")
st.write("Professional Technical & News Analysis")

# Sidebar for inputs
ticker = st.sidebar.text_input("Enter Stock Ticker", "AAPL").upper()
days_to_analyze = st.sidebar.slider("Analysis Period (Days)", 30, 365, 180)

# --- FUNCTIONS ---
def get_data(symbol):
    df = yf.download(symbol, period=f"{days_to_analyze}d", interval="1d", multi_level_download=False)
    df["SMA_10"] = df["Close"].rolling(10).mean()
    df["SMA_50"] = df["Close"].rolling(50).mean()
    return df

def get_news(symbol):
    url = f"https://newsapi.org{symbol}&language=en&apiKey={NEWS_API_KEY}"
    try:
        r = requests.get(url).json()
        return r.get("articles", [])[:5] # Top 5 stories
    except:
        return []

# --- EXECUTION ---
if st.button("Run Analysis"):
    data = get_data(ticker)
    
    if not data.empty:
        # 1. Price Header
        current_price = data['Close'].iloc[-1]
        st.metric(label=f"Current {ticker} Price", value=f"${current_price:.2f}")

        # 2. Reasoning & Signal
        st.subheader("💡 Analysis & Signal")
        latest = data.iloc[-1]
        
        if latest["SMA_10"] > latest["SMA_50"]:
            st.success("SIGNAL: BUY")
            st.write("- 📈 Trend is UP (Short-term avg is above long-term).")
        else:
            st.error("SIGNAL: SELL / HOLD")
            st.write("- 📉 Trend is DOWN (Short-term avg is below long-term).")

        # 3. Chart
        st.subheader("📊 Price Chart")
        st.line_chart(data[['Close', 'SMA_10', 'SMA_50']])

        # 4. News
        st.subheader("📰 Latest Headlines")
        articles = get_news(ticker)
        for art in articles:
            st.write(f"**{art['title']}**")
            st.caption(f"Source: {art['source']['name']}")
    else:
        st.error("No data found. Please check the ticker symbol.")
