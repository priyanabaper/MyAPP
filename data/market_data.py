import yfinance as yf
import pandas as pd
import streamlit as st
from concurrent.futures import ThreadPoolExecutor, as_completed


@st.cache_data(ttl=300)
def get_stock_data(symbol, period="1mo", interval="1d"):
    ticker = yf.Ticker(f"{symbol}.NS")
    df = ticker.history(period=period, interval=interval)
    if df.empty:
        ticker = yf.Ticker(f"{symbol}.BO")
        df = ticker.history(period=period, interval=interval)
    return df


@st.cache_data(ttl=60)
def get_live_price(symbol):
    ticker = yf.Ticker(f"{symbol}.NS")
    info = ticker.fast_info
    try:
        return {
            "ltp": info.last_price,
            "prev_close": info.previous_close,
            "open": info.open,
            "day_high": info.day_high,
            "day_low": info.day_low,
            "volume": info.last_volume,
        }
    except Exception:
        return None


def get_multiple_stocks_data(symbols, period="5d", interval="1d"):
    results = {}

    def fetch(symbol):
        try:
            df = get_stock_data(symbol, period=period, interval=interval)
            if not df.empty:
                return symbol, df
        except Exception:
            pass
        return symbol, None

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(fetch, s): s for s in symbols}
        for future in as_completed(futures):
            symbol, df = future.result()
            if df is not None:
                results[symbol] = df
    return results


@st.cache_data(ttl=60)
def get_intraday_data(symbol, period="60d", interval="5m"):
    ticker = yf.Ticker(f"{symbol}.NS")
    df = ticker.history(period=period, interval=interval)
    if df.empty:
        ticker = yf.Ticker(f"{symbol}.BO")
        df = ticker.history(period=period, interval=interval)
    return df


@st.cache_data(ttl=3600)
def get_stock_info(symbol):
    ticker = yf.Ticker(f"{symbol}.NS")
    try:
        return ticker.info
    except Exception:
        return {}
