def format_inr(value):
    if value is None:
        return "N/A"
    if abs(value) >= 1e7:
        return f"₹{value/1e7:.2f} Cr"
    elif abs(value) >= 1e5:
        return f"₹{value/1e5:.2f} L"
    else:
        return f"₹{value:,.2f}"


def format_pct(value, decimals=2):
    if value is None:
        return "N/A"
    sign = "+" if value > 0 else ""
    return f"{sign}{value:.{decimals}f}%"


def format_volume(value):
    if value is None:
        return "N/A"
    if value >= 1e7:
        return f"{value/1e7:.1f} Cr"
    elif value >= 1e5:
        return f"{value/1e5:.1f} L"
    elif value >= 1e3:
        return f"{value/1e3:.1f} K"
    return str(int(value))
