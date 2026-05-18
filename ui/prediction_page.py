import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from data.nse_data import get_nifty200
from analysis.price_prediction import get_prediction_data


def create_side_by_side_chart(
    today_curve: pd.DataFrame,
    matched_curve: pd.DataFrame,
    today_label: str,
    match_label: str,
    today_len: int,
) -> go.Figure:
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(f"Today ({today_label})", f"Matched Day ({match_label})"),
        horizontal_spacing=0.08,
    )

    today_times = today_curve["time"].tolist()
    today_prices = today_curve["Close"].tolist()

    fig.add_trace(go.Scatter(
        x=today_times,
        y=today_prices,
        mode="lines",
        name="Today",
        line=dict(color="#00CC96", width=2),
    ), row=1, col=1)

    matched_times = matched_curve["time"].tolist()
    matched_prices = matched_curve["Close"].tolist()

    fig.add_trace(go.Scatter(
        x=matched_times[:today_len],
        y=matched_prices[:today_len],
        mode="lines",
        name="Matched (known)",
        line=dict(color="#636EFA", width=2),
    ), row=1, col=2)

    if len(matched_curve) > today_len:
        fig.add_trace(go.Scatter(
            x=matched_times[today_len - 1:],
            y=matched_prices[today_len - 1:],
            mode="lines",
            name="Prediction zone",
            line=dict(color="#FFA15A", width=2.5),
        ), row=1, col=2)

        boundary_time = matched_times[today_len - 1]
        y_min = min(matched_prices)
        y_max = max(matched_prices)
        fig.add_trace(go.Scatter(
            x=[boundary_time, boundary_time],
            y=[y_min, y_max],
            mode="lines",
            name="Now",
            line=dict(color="white", width=1, dash="dash"),
            showlegend=False,
        ), row=1, col=2)

    fig.update_layout(
        template="plotly_dark",
        height=450,
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.08, xanchor="center", x=0.5),
    )
    fig.update_yaxes(title_text="Price (₹)", row=1, col=1)
    fig.update_yaxes(title_text="Price (₹)", row=1, col=2)
    fig.update_xaxes(title_text="Time", row=1, col=1)
    fig.update_xaxes(title_text="Time", row=1, col=2)

    return fig


def render_prediction_page():
    st.header("Price Prediction")
    st.caption("Predict today's price movement by matching against historical intraday patterns (5-min)")

    all_stocks = get_nifty200()

    col1, col2 = st.columns(2)
    with col1:
        symbol = st.selectbox("Stock Symbol", all_stocks, key="pred_symbol")
    with col2:
        tolerance = st.slider(
            "Min Similarity", 0.50, 0.99, 0.80, step=0.05, key="pred_tolerance"
        )

    if st.button("Find Matches", type="primary", key="run_prediction"):
        with st.spinner(f"Analyzing {symbol} intraday patterns (last 60 days)..."):
            today_curve, matches, all_curves = get_prediction_data(symbol, tolerance=tolerance)

            if today_curve is None:
                st.error(f"No intraday data available for {symbol}")
                return

            st.session_state["pred_today_curve"] = today_curve
            st.session_state["pred_matches"] = matches
            st.session_state["pred_all_curves"] = all_curves
            st.session_state["pred_symbol_used"] = symbol

    today_curve = st.session_state.get("pred_today_curve")
    matches = st.session_state.get("pred_matches")
    all_curves = st.session_state.get("pred_all_curves")
    symbol_used = st.session_state.get("pred_symbol_used", symbol)

    if matches is None:
        return

    if not matches:
        st.warning("No matching patterns found. Try lowering the similarity threshold.")
        return

    st.success(f"Found {len(matches)} matching day(s) for {symbol_used}")
    st.dataframe(pd.DataFrame(matches), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Side-by-Side Comparison")

    match_options = [f"{m['Date']} (Similarity: {m['Similarity']}, Return: {m['Day Return %']}%)" for m in matches]
    selected_match = st.selectbox("Select a matched day", match_options, key="pred_match_select")

    if selected_match and today_curve is not None:
        match_idx = match_options.index(selected_match)
        match_date = matches[match_idx]["Date"]
        matched_curve = all_curves.get(match_date)

        if matched_curve is not None:
            today_len = len(today_curve)

            fig = create_side_by_side_chart(
                today_curve=today_curve,
                matched_curve=matched_curve,
                today_label=symbol_used,
                match_label=match_date,
                today_len=today_len,
            )
            st.plotly_chart(fig, use_container_width=True)

            matched_day_return = matches[match_idx]["Day Return %"]
            col1, col2, col3 = st.columns(3)
            col1.metric("Matched Date", match_date)
            col2.metric("Similarity Score", f"{matches[match_idx]['Similarity']:.4f}")
            col3.metric("Matched Day Return", f"{matched_day_return:+.2f}%",
                        delta=f"{matched_day_return:+.2f}%")

            if len(matched_curve) > today_len:
                remaining_prices = matched_curve["Close"].iloc[today_len:]
                current_equiv = float(matched_curve["Close"].iloc[today_len - 1])
                end_price = float(remaining_prices.iloc[-1])
                predicted_move = ((end_price - current_equiv) / current_equiv) * 100

                st.info(
                    f"On {match_date}, after this point the stock moved "
                    f"**{predicted_move:+.2f}%** for the rest of the day. "
                    f"This is not a guarantee — use as one signal among many."
                )
        else:
            st.error("Could not load matched day data.")
