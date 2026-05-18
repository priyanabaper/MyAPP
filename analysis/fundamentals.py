import pandas as pd
import streamlit as st
from data.market_data import get_stock_info
from config.settings import FUNDAMENTALS


@st.cache_data(ttl=3600)
def get_fundamental_data(symbol):
    info = get_stock_info(symbol)
    if not info:
        return None

    return {
        "Symbol": symbol,
        "Name": info.get("shortName", symbol),
        "PE Ratio": info.get("trailingPE"),
        "ROE %": round(info.get("returnOnEquity", 0) * 100, 2) if info.get("returnOnEquity") else None,
        "Debt/Equity": info.get("debtToEquity"),
        "Revenue Growth %": round(info.get("revenueGrowth", 0) * 100, 2) if info.get("revenueGrowth") else None,
        "Promoter Holding %": info.get("heldPercentInsiders", 0) * 100 if info.get("heldPercentInsiders") else None,
        "Market Cap": info.get("marketCap"),
        "Sector": info.get("sector", "N/A"),
    }


def score_stock(fundamental_data):
    if not fundamental_data:
        return 0

    score = 0
    max_score = 5

    pe = fundamental_data.get("PE Ratio")
    if pe and 0 < pe <= FUNDAMENTALS["max_pe_ratio"]:
        score += 1

    roe = fundamental_data.get("ROE %")
    if roe and roe >= FUNDAMENTALS["min_roe"]:
        score += 1

    de = fundamental_data.get("Debt/Equity")
    if de is not None and de <= FUNDAMENTALS["max_debt_equity"] * 100:
        score += 1

    rev_growth = fundamental_data.get("Revenue Growth %")
    if rev_growth and rev_growth >= FUNDAMENTALS["min_revenue_growth"]:
        score += 1

    promoter = fundamental_data.get("Promoter Holding %")
    if promoter and promoter >= FUNDAMENTALS["min_promoter_holding"]:
        score += 1

    return round((score / max_score) * 100)


def filter_strong_stocks(symbols, min_score=60):
    results = []
    for symbol in symbols:
        try:
            data = get_fundamental_data(symbol)
            if data:
                data["Score"] = score_stock(data)
                if data["Score"] >= min_score:
                    results.append(data)
        except Exception:
            continue

    df = pd.DataFrame(results) if results else pd.DataFrame()
    if not df.empty:
        df = df.sort_values("Score", ascending=False)
    return df
