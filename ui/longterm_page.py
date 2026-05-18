import streamlit as st
import pandas as pd
from data.nse_data import get_stock_universe
from data.news_feed import get_trending_stocks, fetch_news
from analysis.upper_circuit import scan_upper_circuits
from analysis.fundamentals import filter_strong_stocks
from utils.formatters import format_inr


def render_longterm_page():
    st.header("Long Term Stock Picks")
    st.caption("Upper circuits, fundamentally strong stocks, and news-trending picks")

    tab1, tab2, tab3 = st.tabs([
        "Upper Circuit Stocks",
        "Fundamentally Strong",
        "News Trending"
    ])

    with tab1:
        _render_upper_circuit_tab()

    with tab2:
        _render_fundamentals_tab()

    with tab3:
        _render_news_tab()


def _render_upper_circuit_tab():
    st.subheader("Consecutive Upper Circuit Stocks")
    st.caption("Stocks hitting upper circuit for 2+ consecutive days")

    col1, col2 = st.columns(2)
    with col1:
        universe = st.selectbox("Universe", ["Nifty 50", "Nifty 200"], key="uc_universe")
    with col2:
        min_days = st.slider("Min Circuit Days", 2, 10, 2, key="uc_days")

    if st.button("Scan Upper Circuits", type="primary", key="scan_uc"):
        symbols = get_stock_universe(universe)
        with st.spinner(f"Scanning {len(symbols)} stocks for upper circuits..."):
            results = scan_upper_circuits(symbols, min_days=min_days)
            st.session_state["uc_results"] = results

    results = st.session_state.get("uc_results")
    if results is not None and not results.empty:
        st.success(f"Found {len(results)} stocks with {min_days}+ consecutive upper circuits")
        st.dataframe(results, use_container_width=True, hide_index=True)
    elif results is not None:
        st.info("No stocks found with consecutive upper circuits in this universe.")


def _render_fundamentals_tab():
    st.subheader("Fundamentally Strong Stocks")
    st.caption("Filtered by PE, ROE, Debt/Equity, Revenue Growth, Promoter Holding")

    col1, col2 = st.columns(2)
    with col1:
        universe = st.selectbox("Universe", ["Nifty 50", "Nifty 200"], key="fund_universe")
    with col2:
        min_score = st.slider("Min Score (%)", 20, 100, 60, 10, key="fund_score")

    if st.button("Find Strong Stocks", type="primary", key="scan_fund"):
        symbols = get_stock_universe(universe)
        with st.spinner(f"Analyzing fundamentals for {len(symbols)} stocks..."):
            results = filter_strong_stocks(symbols, min_score=min_score)
            st.session_state["fund_results"] = results

    results = st.session_state.get("fund_results")
    if results is not None and not results.empty:
        st.success(f"Found {len(results)} fundamentally strong stocks")

        display_cols = ["Symbol", "Name", "Score", "PE Ratio", "ROE %",
                        "Debt/Equity", "Revenue Growth %", "Sector"]
        available_cols = [c for c in display_cols if c in results.columns]
        st.dataframe(results[available_cols], use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Score Breakdown")
        selected = st.selectbox("Select stock", results["Symbol"].tolist(), key="fund_detail")
        if selected:
            row = results[results["Symbol"] == selected].iloc[0]
            cols = st.columns(5)
            metrics = [
                ("PE Ratio", row.get("PE Ratio", "N/A"), "≤40"),
                ("ROE %", row.get("ROE %", "N/A"), "≥15%"),
                ("D/E Ratio", row.get("Debt/Equity", "N/A"), "≤100"),
                ("Rev Growth", row.get("Revenue Growth %", "N/A"), "≥10%"),
                ("Promoter %", row.get("Promoter Holding %", "N/A"), "≥50%"),
            ]
            for col, (label, value, threshold) in zip(cols, metrics):
                with col:
                    display_val = f"{value}" if value != "N/A" else "N/A"
                    st.metric(label, display_val, help=f"Threshold: {threshold}")
    elif results is not None:
        st.info("No stocks met the minimum score criteria.")


def _render_news_tab():
    st.subheader("News-Based Trending Stocks")
    st.caption("Stocks mentioned in market news from Google News, MoneyControl, ET")

    if st.button("Refresh News", type="primary", key="refresh_news"):
        st.cache_data.clear()

    with st.spinner("Fetching latest news..."):
        trending, articles = get_trending_stocks()

    if trending:
        st.success(f"Found {len(trending)} stocks mentioned in recent news")

        trending_data = []
        for symbol, mentions in trending[:20]:
            trending_data.append({
                "Symbol": symbol,
                "Mentions": len(mentions),
                "Latest Headline": mentions[0]["title"] if mentions else "",
                "Source": mentions[0]["source"] if mentions else "",
            })

        df = pd.DataFrame(trending_data)
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Latest Market Headlines")
        for article in articles[:15]:
            with st.expander(f"📰 {article['title']}"):
                st.write(f"**Source:** {article['source']}")
                st.write(f"**Published:** {article['published']}")
                if article.get("link"):
                    st.markdown(f"[Read Full Article]({article['link']})")
    else:
        st.info("No trending stocks detected in recent news. Try refreshing.")
