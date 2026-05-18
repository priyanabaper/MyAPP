import pandas as pd


def calculate_standard_pivots(high, low, close):
    pp = (high + low + close) / 3
    r1 = 2 * pp - low
    s1 = 2 * pp - high
    r2 = pp + (high - low)
    s2 = pp - (high - low)
    r3 = high + 2 * (pp - low)
    s3 = low - 2 * (high - pp)
    return {
        "PP": round(pp, 2),
        "R1": round(r1, 2), "R2": round(r2, 2), "R3": round(r3, 2),
        "S1": round(s1, 2), "S2": round(s2, 2), "S3": round(s3, 2),
    }


def calculate_fibonacci_pivots(high, low, close):
    pp = (high + low + close) / 3
    diff = high - low
    r1 = pp + 0.382 * diff
    r2 = pp + 0.618 * diff
    r3 = pp + diff
    s1 = pp - 0.382 * diff
    s2 = pp - 0.618 * diff
    s3 = pp - diff
    return {
        "PP": round(pp, 2),
        "R1": round(r1, 2), "R2": round(r2, 2), "R3": round(r3, 2),
        "S1": round(s1, 2), "S2": round(s2, 2), "S3": round(s3, 2),
    }


def calculate_camarilla_pivots(high, low, close):
    diff = high - low
    r4 = close + diff * 1.1 / 2
    r3 = close + diff * 1.1 / 4
    r2 = close + diff * 1.1 / 6
    r1 = close + diff * 1.1 / 12
    s1 = close - diff * 1.1 / 12
    s2 = close - diff * 1.1 / 6
    s3 = close - diff * 1.1 / 4
    s4 = close - diff * 1.1 / 2
    pp = (high + low + close) / 3
    return {
        "PP": round(pp, 2),
        "R1": round(r1, 2), "R2": round(r2, 2), "R3": round(r3, 2), "R4": round(r4, 2),
        "S1": round(s1, 2), "S2": round(s2, 2), "S3": round(s3, 2), "S4": round(s4, 2),
    }


def get_pivot_levels(high, low, close, pivot_type="Standard"):
    if pivot_type == "Standard":
        return calculate_standard_pivots(high, low, close)
    elif pivot_type == "Fibonacci":
        return calculate_fibonacci_pivots(high, low, close)
    elif pivot_type == "Camarilla":
        return calculate_camarilla_pivots(high, low, close)
    return calculate_standard_pivots(high, low, close)


def find_nearest_level(current_price, levels):
    nearest_name = None
    min_distance = float("inf")
    for name, price in levels.items():
        distance = abs(current_price - price)
        if distance < min_distance:
            min_distance = distance
            nearest_name = name
    pct_distance = (min_distance / current_price) * 100 if current_price > 0 else 0
    return nearest_name, levels[nearest_name], round(pct_distance, 3)
