import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from data.market_data import get_stock_data
from data.nse_data import get_nifty200
from analysis.technical_indicators import get_indicators
from analysis.pivot_points import get_pivot_levels
from brokers.fyers_broker import get_fyers_historical, get_fyers_client


def render_charts_page():
    st.header("Charts & Technical Analysis")

    all_stocks = get_nifty200()
    col1, col2, col3 = st.columns(3)

    with col1:
        symbol = st.selectbox("Stock Symbol", all_stocks, key="chart_symbol")
    with col2:
        period = st.selectbox("Period", ["5d", "1mo", "3mo", "6mo", "1y", "2y", "5y"], index=2, key="chart_period")
    with col3:
        interval = st.selectbox("Interval", ["1d", "1wk", "1mo"], key="chart_interval")

    indicators = st.multiselect(
        "Indicators",
        ["EMA(9)", "EMA(20)", "EMA(50)", "EMA(200)", "Bollinger Bands", "VWAP", "RSI", "MACD"],
        default=["EMA(20)"],
        key="chart_indicators"
    )

    show_pivots = st.checkbox("Show Pivot Levels", value=True, key="chart_pivots")

    if st.button("Load Chart", type="primary", key="load_chart") or st.session_state.get("chart_loaded"):
        st.session_state["chart_loaded"] = True

        fyers_client = get_fyers_client()
        if fyers_client and interval == "1d":
            df = get_fyers_historical(symbol)
        else:
            df = None

        if df is None or df.empty:
            df = get_stock_data(symbol, period=period, interval=interval)

        if df.empty:
            st.error(f"No data found for {symbol}")
            return

        df = get_indicators(df, indicators)

        has_secondary = "RSI" in indicators or "MACD" in indicators
        rows = 2 if has_secondary else 1
        row_heights = [0.7, 0.3] if has_secondary else [1.0]

        fig = make_subplots(
            rows=rows, cols=1, shared_xaxes=True,
            vertical_spacing=0.05,
            row_heights=row_heights,
            subplot_titles=([symbol] + (["Indicators"] if has_secondary else []))
        )

        fig.add_trace(go.Candlestick(
            x=df.index,
            open=df["Open"], high=df["High"],
            low=df["Low"], close=df["Close"],
            name="OHLC",
        ), row=1, col=1)

        colors = {"EMA(9)": "orange", "EMA(20)": "blue", "EMA(50)": "purple", "EMA(200)": "red"}
        for ind in indicators:
            if ind.startswith("EMA"):
                length = int(ind.split("(")[1].rstrip(")"))
                col_name = f"EMA_{length}"
                if col_name in df.columns:
                    fig.add_trace(go.Scatter(
                        x=df.index, y=df[col_name],
                        name=ind, line=dict(color=colors.get(ind, "gray"), width=1),
                    ), row=1, col=1)

            elif ind == "Bollinger Bands":
                bb_cols = [c for c in df.columns if c.startswith("BBU") or c.startswith("BBL") or c.startswith("BBM")]
                for col in bb_cols:
                    fig.add_trace(go.Scatter(
                        x=df.index, y=df[col],
                        name=col, line=dict(width=1, dash="dot"),
                    ), row=1, col=1)

            elif ind == "VWAP" and "VWAP" in df.columns:
                fig.add_trace(go.Scatter(
                    x=df.index, y=df["VWAP"],
                    name="VWAP", line=dict(color="cyan", width=1, dash="dash"),
                ), row=1, col=1)

            elif ind == "RSI" and "RSI" in df.columns and has_secondary:
                fig.add_trace(go.Scatter(
                    x=df.index, y=df["RSI"],
                    name="RSI", line=dict(color="purple"),
                ), row=2, col=1)
                fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
                fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

            elif ind == "MACD" and has_secondary:
                macd_col = [c for c in df.columns if "MACD" in c and "h" not in c.lower() and "s" not in c.lower()]
                signal_col = [c for c in df.columns if "MACDs" in c]
                hist_col = [c for c in df.columns if "MACDh" in c]
                if macd_col:
                    fig.add_trace(go.Scatter(
                        x=df.index, y=df[macd_col[0]],
                        name="MACD", line=dict(color="blue"),
                    ), row=2, col=1)
                if signal_col:
                    fig.add_trace(go.Scatter(
                        x=df.index, y=df[signal_col[0]],
                        name="Signal", line=dict(color="orange"),
                    ), row=2, col=1)
                if hist_col:
                    fig.add_trace(go.Bar(
                        x=df.index, y=df[hist_col[0]],
                        name="Histogram",
                    ), row=2, col=1)

        if show_pivots and len(df) >= 2:
            prev = df.iloc[-2]
            levels = get_pivot_levels(prev["High"], prev["Low"], prev["Close"], "Standard")
            level_colors = {"PP": "gray", "R1": "red", "R2": "darkred", "R3": "maroon",
                            "S1": "green", "S2": "darkgreen", "S3": "olive"}
            for name, price in levels.items():
                fig.add_hline(
                    y=price, line_dash="dot",
                    line_color=level_colors.get(name, "gray"),
                    annotation_text=f"{name}: {price}",
                    row=1, col=1
                )

        fig.update_layout(
            height=600 if not has_secondary else 800,
            xaxis_rangeslider_visible=False,
            template="plotly_dark",
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
        )
        st.plotly_chart(fig, use_container_width=True)

        st.divider()
        col1, col2, col3, col4 = st.columns(4)
        last = df.iloc[-1]
        prev_close = df.iloc[-2]["Close"] if len(df) >= 2 else last["Close"]
        change = last["Close"] - prev_close
        change_pct = (change / prev_close) * 100

        col1.metric("Close", f"₹{last['Close']:.2f}", f"{change_pct:.2f}%")
        col2.metric("High", f"₹{last['High']:.2f}")
        col3.metric("Low", f"₹{last['Low']:.2f}")
        col4.metric("Volume", f"{last['Volume']:,.0f}")
