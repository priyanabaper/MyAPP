import pandas as pd
import pandas_ta as ta


def add_rsi(df, length=14):
    df["RSI"] = ta.rsi(df["Close"], length=length)
    return df


def add_macd(df, fast=12, slow=26, signal=9):
    macd = ta.macd(df["Close"], fast=fast, slow=slow, signal=signal)
    if macd is not None:
        df = pd.concat([df, macd], axis=1)
    return df


def add_bollinger_bands(df, length=20, std=2.0):
    bb = ta.bbands(df["Close"], length=length, std=std)
    if bb is not None:
        df = pd.concat([df, bb], axis=1)
    return df


def add_ema(df, length=20):
    df[f"EMA_{length}"] = ta.ema(df["Close"], length=length)
    return df


def add_vwap(df):
    if all(col in df.columns for col in ["High", "Low", "Close", "Volume"]):
        df["VWAP"] = ta.vwap(df["High"], df["Low"], df["Close"], df["Volume"])
    return df


def add_supertrend(df, length=10, multiplier=3.0):
    st = ta.supertrend(df["High"], df["Low"], df["Close"], length=length, multiplier=multiplier)
    if st is not None:
        df = pd.concat([df, st], axis=1)
    return df


def add_atr(df, length=14):
    df["ATR"] = ta.atr(df["High"], df["Low"], df["Close"], length=length)
    return df


def get_indicators(df, indicators):
    for ind in indicators:
        if ind == "RSI":
            df = add_rsi(df)
        elif ind == "MACD":
            df = add_macd(df)
        elif ind == "Bollinger Bands":
            df = add_bollinger_bands(df)
        elif ind.startswith("EMA"):
            length = int(ind.split("(")[1].rstrip(")")) if "(" in ind else 20
            df = add_ema(df, length=length)
        elif ind == "VWAP":
            df = add_vwap(df)
        elif ind == "Supertrend":
            df = add_supertrend(df)
        elif ind == "ATR":
            df = add_atr(df)
    return df
