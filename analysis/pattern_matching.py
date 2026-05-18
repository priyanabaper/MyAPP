import numpy as np
import pandas as pd
from data.market_data import get_stock_data, get_multiple_stocks_data


def normalize_series(series: pd.Series) -> np.ndarray | None:
    min_val = series.min()
    max_val = series.max()
    if max_val == min_val:
        return None
    return ((series - min_val) / (max_val - min_val)).values


def compute_similarity(reference: np.ndarray, candidate: np.ndarray, method: str = "correlation") -> float:
    if len(reference) != len(candidate) or len(reference) < 5:
        return 0.0

    if method == "cosine":
        norm_r = np.linalg.norm(reference)
        norm_c = np.linalg.norm(candidate)
        if norm_r == 0 or norm_c == 0:
            return 0.0
        return float(np.dot(reference, candidate) / (norm_r * norm_c))

    corr_matrix = np.corrcoef(reference, candidate)
    score = corr_matrix[0, 1]
    if np.isnan(score):
        return 0.0
    return float(score)


def find_similar_patterns(
    reference_symbol: str,
    universe_symbols: list[str],
    period: str = "3mo",
    window: int = 60,
    method: str = "correlation",
    min_similarity: float = 0.7,
    progress_callback=None,
) -> pd.DataFrame:
    ref_data = get_stock_data(reference_symbol, period=period)
    if ref_data is None or ref_data.empty:
        return pd.DataFrame()

    ref_close = ref_data["Close"].dropna().tail(window)
    if len(ref_close) < 20:
        return pd.DataFrame()

    ref_normalized = normalize_series(ref_close)
    if ref_normalized is None:
        return pd.DataFrame()

    candidates = [s for s in universe_symbols if s != reference_symbol]
    all_data = get_multiple_stocks_data(candidates, period=period)

    results = []
    total = len(candidates)

    for i, symbol in enumerate(candidates):
        if progress_callback:
            progress_callback(i + 1, total)

        if symbol not in all_data or all_data[symbol] is None or all_data[symbol].empty:
            continue

        cand_close = all_data[symbol]["Close"].dropna().tail(len(ref_close))
        if len(cand_close) < len(ref_close) * 0.8:
            continue

        min_len = min(len(ref_close), len(cand_close))
        ref_trimmed = ref_normalized[-min_len:]
        cand_trimmed_series = cand_close.tail(min_len)

        cand_normalized = normalize_series(cand_trimmed_series)
        if cand_normalized is None:
            continue

        score = compute_similarity(ref_trimmed, cand_normalized, method=method)

        if score >= min_similarity:
            last_close = float(cand_close.iloc[-1])
            first_close = float(cand_close.iloc[0])
            change_pct = ((last_close - first_close) / first_close) * 100 if first_close != 0 else 0

            results.append({
                "Symbol": symbol,
                "Similarity": round(score, 4),
                "Last Close": round(last_close, 2),
                "Period Return %": round(change_pct, 2),
            })

    df = pd.DataFrame(results)
    if not df.empty:
        df = df.sort_values("Similarity", ascending=False).reset_index(drop=True)
    return df


def get_pattern_data_for_chart(
    reference_symbol: str,
    match_symbols: list[str],
    period: str = "3mo",
    window: int = 60,
) -> dict[str, pd.Series]:
    all_symbols = [reference_symbol] + match_symbols
    all_data = get_multiple_stocks_data(all_symbols, period=period)

    result = {}
    for symbol in all_symbols:
        if symbol not in all_data or all_data[symbol] is None or all_data[symbol].empty:
            continue
        close = all_data[symbol]["Close"].dropna().tail(window)
        if len(close) < 10:
            continue
        normalized = normalize_series(close)
        if normalized is None:
            continue
        result[symbol] = pd.Series(normalized, index=close.index, name=symbol)

    return result
