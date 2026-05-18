import streamlit as st
import plotly.graph_objects as go
from data.nse_data import get_nifty50, get_nifty200, get_stock_universe
from analysis.pattern_matching import find_similar_patterns, get_pattern_data_for_chart


COLORS = ["#FFFFFF", "#00CC96", "#AB63FA", "#FFA15A", "#19D3F3", "#FF6692"]


def create_overlay_chart(chart_data: dict, reference_symbol: str) -> go.Figure:
    fig = go.Figure()

    for i, (symbol, series) in enumerate(chart_data.items()):
        is_ref = symbol == reference_symbol
        fig.add_trace(go.Scatter(
            x=series.index,
            y=series.values,
            mode="lines",
            name=f"{symbol} (ref)" if is_ref else symbol,
            line=dict(
                color=COLORS[i % len(COLORS)],
                width=3 if is_ref else 1.5,
                dash="solid" if is_ref else "dot",
            ),
        ))

    fig.update_layout(
        template="plotly_dark",
        title="Normalized Price Pattern Comparison (0-1 Scale)",
        yaxis_title="Normalized Price",
        xaxis_title="Date",
        height=500,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    return fig


def render_pattern_page():
    st.header("Similar Pattern Matching")
    st.caption("Find stocks with similar price movement patterns on the daily chart")

    col1, col2, col3 = st.columns(3)

    all_stocks = get_nifty200()

    with col1:
        ref_stock = st.selectbox("Reference Stock", all_stocks, key="pattern_ref_stock")
    with col2:
        universe_name = st.selectbox("Compare Against", ["Nifty 50", "Nifty 200"], key="pattern_universe")
    with col3:
        window = st.slider("Window (Trading Days)", 20, 90, 60, key="pattern_window")

    with st.expander("Advanced Settings"):
        col_a, col_b = st.columns(2)
        with col_a:
            method_choice = st.selectbox(
                "Similarity Method",
                ["Pearson Correlation", "Cosine Similarity"],
                key="pattern_method",
            )
        with col_b:
            threshold = st.slider(
                "Min Similarity Score", 0.50, 0.99, 0.70, step=0.05, key="pattern_threshold"
            )

    method_map = {"Pearson Correlation": "correlation", "Cosine Similarity": "cosine"}

    if st.button("Find Similar Patterns", type="primary", key="run_pattern_scan"):
        symbols = get_stock_universe(universe_name)
        with st.spinner(f"Analyzing {len(symbols)} stocks..."):
            progress_bar = st.progress(0)

            def update_progress(current, total):
                progress_bar.progress(current / total)

            results = find_similar_patterns(
                reference_symbol=ref_stock,
                universe_symbols=symbols,
                period="3mo",
                window=window,
                method=method_map[method_choice],
                min_similarity=threshold,
                progress_callback=update_progress,
            )
            st.session_state["pattern_results"] = results
            st.session_state["pattern_ref_symbol"] = ref_stock
            st.session_state["pattern_window_used"] = window
            progress_bar.empty()

    results = st.session_state.get("pattern_results")
    ref_used = st.session_state.get("pattern_ref_symbol", ref_stock)
    window_used = st.session_state.get("pattern_window_used", window)

    if results is not None and not results.empty:
        st.success(f"Found {len(results)} stocks with similar patterns to {ref_used}")
        st.dataframe(results, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Pattern Overlay Chart")

        top_matches = results["Symbol"].head(10).tolist()
        selected = st.multiselect(
            "Select stocks to overlay (max 5)",
            top_matches,
            default=top_matches[:min(3, len(top_matches))],
            max_selections=5,
            key="pattern_overlay_select",
        )

        if selected:
            chart_data = get_pattern_data_for_chart(
                ref_used, selected, period="3mo", window=window_used
            )
            if chart_data:
                fig = create_overlay_chart(chart_data, ref_used)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.error("Could not load chart data.")

    elif results is not None and results.empty:
        st.warning("No similar patterns found. Try lowering the similarity threshold or increasing the window.")
