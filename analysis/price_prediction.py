import numpy as np
import pandas as pd
import pytz
from data.market_data import get_intraday_data


def extract_daily_curves(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    ist = pytz.timezone("Asia/Kolkata")
    df = df.copy()
    if df.index.tz is None:
        df.index = df.index.tz_localize(ist)
    elif str(df.index.tz) != "Asia/Kolkata":
        df.index = df.index.tz_convert(ist)
    df["date"] = df.index.date
    df["time"] = df.index.strftime("%H:%M")

    daily_curves = {}
    for date, group in df.groupby("date"):
        if len(group) < 6:
            continue
        day_df = group[["Open", "High", "Low", "Close", "Volume", "time"]].copy()
        day_df = day_df.reset_index(drop=True)
        daily_curves[str(date)] = day_df

    return daily_curves


def normalize_curve(prices: pd.Series) -> np.ndarray | None:
    min_val = prices.min()
    max_val = prices.max()
    if max_val == min_val:
        return None
    return ((prices - min_val) / (max_val - min_val)).values


def match_today_pattern(
    today_curve: pd.DataFrame,
    historical_curves: dict[str, pd.DataFrame],
    tolerance: float = 0.85,
) -> list[dict]:
    today_close = today_curve["Close"]
    today_normalized = normalize_curve(today_close)
    if today_normalized is None or len(today_normalized) < 5:
        return []

    today_len = len(today_normalized)
    matches = []

    for date_str, hist_day in historical_curves.items():
        hist_close = hist_day["Close"]
        if len(hist_close) < today_len:
            continue

        hist_segment = hist_close.iloc[:today_len]
        hist_normalized = normalize_curve(hist_segment)
        if hist_normalized is None:
            continue

        corr_matrix = np.corrcoef(today_normalized, hist_normalized)
        score = corr_matrix[0, 1]
        if np.isnan(score):
            continue

        if score >= tolerance:
            day_open = float(hist_day["Close"].iloc[0])
            day_close = float(hist_day["Close"].iloc[-1])
            day_return = ((day_close - day_open) / day_open) * 100 if day_open != 0 else 0

            matches.append({
                "Date": date_str,
                "Similarity": round(float(score), 4),
                "Day Return %": round(day_return, 2),
                "Data Points": len(hist_day),
            })

    matches.sort(key=lambda x: x["Similarity"], reverse=True)
    return matches


def get_prediction_data(symbol: str, tolerance: float = 0.85) -> tuple[pd.DataFrame | None, list[dict], dict[str, pd.DataFrame]]:
    df = get_intraday_data(symbol, period="60d", interval="5m")
    if df is None or df.empty:
        return None, [], {}

    daily_curves = extract_daily_curves(df)
    if not daily_curves:
        return None, [], {}

    dates = sorted(daily_curves.keys())
    today_str = dates[-1]
    today_curve = daily_curves.pop(today_str)

    matches = match_today_pattern(today_curve, daily_curves, tolerance=tolerance)

    daily_curves[today_str] = today_curve
    return today_curve, matches, daily_curves
