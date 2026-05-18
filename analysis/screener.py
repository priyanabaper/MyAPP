import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed
from data.market_data import get_stock_data, get_live_price
from analysis.pivot_points import get_pivot_levels, find_nearest_level
from config.settings import PIVOT_PROXIMITY_PCT


def screen_stock(symbol, pivot_type="Standard", proximity_pct=None):
    if proximity_pct is None:
        proximity_pct = PIVOT_PROXIMITY_PCT

    df = get_stock_data(symbol, period="5d", interval="1d")
    if df.empty or len(df) < 2:
        return None

    prev_day = df.iloc[-2]
    high = prev_day["High"]
    low = prev_day["Low"]
    close = prev_day["Close"]

    levels = get_pivot_levels(high, low, close, pivot_type)

    price_data = get_live_price(symbol)
    if not price_data or not price_data.get("ltp"):
        current_price = df.iloc[-1]["Close"]
    else:
        current_price = price_data["ltp"]

    nearest_name, nearest_price, distance_pct = find_nearest_level(current_price, levels)

    if distance_pct <= proximity_pct:
        level_type = "Support" if nearest_name.startswith("S") else ("Resistance" if nearest_name.startswith("R") else "Pivot")
        return {
            "Symbol": symbol,
            "CMP": round(current_price, 2),
            "Nearest Level": nearest_name,
            "Level Price": nearest_price,
            "Distance %": distance_pct,
            "Type": level_type,
            "Prev High": round(high, 2),
            "Prev Low": round(low, 2),
            "Prev Close": round(close, 2),
        }
    return None


def run_screener(symbols, pivot_type="Standard", proximity_pct=None):
    if proximity_pct is None:
        proximity_pct = PIVOT_PROXIMITY_PCT

    results = []

    def scan(symbol):
        return screen_stock(symbol, pivot_type, proximity_pct)

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = {executor.submit(scan, s): s for s in symbols}
        for future in as_completed(futures):
            try:
                result = future.result()
                if result:
                    results.append(result)
            except Exception:
                continue

    df = pd.DataFrame(results) if results else pd.DataFrame(
        columns=["Symbol", "CMP", "Nearest Level", "Level Price", "Distance %", "Type"]
    )
    if not df.empty:
        df = df.sort_values("Distance %")
    return df
