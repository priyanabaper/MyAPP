import pandas as pd
from data.market_data import get_stock_data


def detect_upper_circuit(symbol, lookback_days=20):
    df = get_stock_data(symbol, period=f"{lookback_days}d", interval="1d")
    if df.empty or len(df) < 2:
        return 0, []

    circuit_days = []
    for i in range(1, len(df)):
        daily_return = (df["Close"].iloc[i] - df["Close"].iloc[i - 1]) / df["Close"].iloc[i - 1] * 100
        high_eq_close = abs(df["High"].iloc[i] - df["Close"].iloc[i]) < 0.01
        significant_move = daily_return >= 4.5

        if high_eq_close and significant_move:
            circuit_days.append({
                "date": df.index[i],
                "close": df["Close"].iloc[i],
                "return_pct": round(daily_return, 2),
            })

    consecutive = 0
    if circuit_days:
        consecutive = 1
        for i in range(len(circuit_days) - 1, 0, -1):
            date_diff = (circuit_days[i]["date"] - circuit_days[i - 1]["date"]).days
            if date_diff <= 3:
                consecutive += 1
            else:
                break

    return consecutive, circuit_days


def scan_upper_circuits(symbols, min_days=2, lookback_days=20):
    results = []
    for symbol in symbols:
        try:
            consecutive, history = detect_upper_circuit(symbol, lookback_days)
            if consecutive >= min_days:
                last_return = history[-1]["return_pct"] if history else 0
                results.append({
                    "Symbol": symbol,
                    "Circuit Days": consecutive,
                    "Last Return %": last_return,
                    "Last Circuit Date": history[-1]["date"].strftime("%Y-%m-%d") if history else "",
                })
        except Exception:
            continue

    return pd.DataFrame(results) if results else pd.DataFrame(
        columns=["Symbol", "Circuit Days", "Last Return %", "Last Circuit Date"]
    )
