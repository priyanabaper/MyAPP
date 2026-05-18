import streamlit as st
from datetime import datetime
import pytz

st.set_page_config(
    page_title="TradeApp - Indian Stock Market",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

import streamlit.components.v1 as components

PWA_HTML = """
<link rel="manifest" href="/app/static/manifest.json">
<meta name="theme-color" content="#1a1a2e">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="TradeApp">
<link rel="apple-touch-icon" href="/app/static/icon-192.png">
<script>
if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/app/static/sw.js').catch(() => {});
}
</script>
"""
components.html(PWA_HTML, height=0)

from ui.intraday_page import render_intraday_page
from ui.longterm_page import render_longterm_page
from ui.charts_page import render_charts_page
from ui.orders_page import render_orders_page
from ui.pattern_page import render_pattern_page
from ui.prediction_page import render_prediction_page
from brokers.kite_broker import is_kite_configured, get_kite_client
from brokers.fyers_broker import is_fyers_configured, get_fyers_client
from config.constants import MARKET_OPEN_HOUR, MARKET_OPEN_MINUTE, MARKET_CLOSE_HOUR, MARKET_CLOSE_MINUTE


def get_market_status():
    ist = pytz.timezone("Asia/Kolkata")
    now = datetime.now(ist)
    market_open = now.replace(hour=MARKET_OPEN_HOUR, minute=MARKET_OPEN_MINUTE, second=0)
    market_close = now.replace(hour=MARKET_CLOSE_HOUR, minute=MARKET_CLOSE_MINUTE, second=0)
    if now.weekday() < 5 and market_open <= now <= market_close:
        return "OPEN", "🟢"
    return "CLOSED", "🔴"


def render_sidebar():
    with st.sidebar:
        st.title("📈 TradeApp")
        st.caption("Indian Stock Market Analysis")

        status, icon = get_market_status()
        ist = pytz.timezone("Asia/Kolkata")
        now = datetime.now(ist)
        st.markdown(f"**Market:** {icon} {status}")
        st.markdown(f"**Time:** {now.strftime('%H:%M IST')}")

        st.divider()

        page = st.radio(
            "Navigation",
            ["Intraday Screener", "Long Term Picks", "Charts & Analysis", "Pattern Matching", "Price Prediction", "Orders (Kite)"],
            key="nav_page",
        )

        st.divider()
        st.subheader("Broker Status")

        kite_status = "🟢 Connected" if get_kite_client() else (
            "🟡 Configured" if is_kite_configured() else "🔴 Not configured"
        )
        fyers_status = "🟢 Connected" if get_fyers_client() else (
            "🟡 Configured" if is_fyers_configured() else "🔴 Not configured"
        )
        st.markdown(f"**Kite:** {kite_status}")
        st.markdown(f"**Fyers:** {fyers_status}")

        st.divider()
        st.caption("Built with Streamlit + yfinance")

        return page


def main():
    page = render_sidebar()

    if page == "Intraday Screener":
        render_intraday_page()
    elif page == "Long Term Picks":
        render_longterm_page()
    elif page == "Charts & Analysis":
        render_charts_page()
    elif page == "Pattern Matching":
        render_pattern_page()
    elif page == "Price Prediction":
        render_prediction_page()
    elif page == "Orders (Kite)":
        render_orders_page()


if __name__ == "__main__":
    main()
