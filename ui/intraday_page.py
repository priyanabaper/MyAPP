import streamlit as st
import pandas as pd
from data.nse_data import get_stock_universe
from analysis.screener import run_screener
from analysis.pivot_points import get_pivot_levels


def render_intraday_page():
    st.header("Intraday Screener - Pivot Points")
    st.caption("Find stocks trading near support, resistance, and pivot levels")

    col1, col2, col3 = st.columns(3)
    with col1:
        universe = st.selectbox("Stock Universe", ["Nifty 50", "Nifty 200"], key="intra_universe")
    with col2:
        pivot_type = st.selectbox("Pivot Type", ["Standard", "Fibonacci", "Camarilla"], key="intra_pivot")
    with col3:
        proximity = st.slider("Proximity %", 0.1, 2.0, 0.5, 0.1, key="intra_prox")

    symbols = get_stock_universe(universe)

    if st.button("Scan Now", type="primary", key="scan_intraday"):
        with st.spinner(f"Scanning {len(symbols)} stocks..."):
            results = run_screener(symbols, pivot_type=pivot_type, proximity_pct=proximity)
            st.session_state["screener_results"] = results

    results = st.session_state.get("screener_results")
    if results is not None and not results.empty:
        st.success(f"Found {len(results)} stocks near pivot levels")

        support_df = results[results["Type"] == "Support"]
        resistance_df = results[results["Type"] == "Resistance"]
        pivot_df = results[results["Type"] == "Pivot"]

        tab1, tab2, tab3 = st.tabs([
            f"At Support ({len(support_df)})",
            f"At Resistance ({len(resistance_df)})",
            f"At Pivot ({len(pivot_df)})"
        ])

        with tab1:
            if not support_df.empty:
                st.dataframe(
                    support_df[["Symbol", "CMP", "Nearest Level", "Level Price", "Distance %"]],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No stocks found at support levels")

        with tab2:
            if not resistance_df.empty:
                st.dataframe(
                    resistance_df[["Symbol", "CMP", "Nearest Level", "Level Price", "Distance %"]],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No stocks found at resistance levels")

        with tab3:
            if not pivot_df.empty:
                st.dataframe(
                    pivot_df[["Symbol", "CMP", "Nearest Level", "Level Price", "Distance %"]],
                    use_container_width=True,
                    hide_index=True,
                )
            else:
                st.info("No stocks found at pivot point")

        st.divider()
        st.subheader("Detailed View")
        selected = st.selectbox("Select a stock for pivot details",
                                results["Symbol"].tolist(), key="detail_stock")
        if selected:
            row = results[results["Symbol"] == selected].iloc[0]
            levels = get_pivot_levels(row["Prev High"], row["Prev Low"], row["Prev Close"], pivot_type)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Current Price", f"₹{row['CMP']}")
                st.metric("Nearest Level", f"{row['Nearest Level']} (₹{row['Level Price']})")
            with col2:
                st.metric("Distance", f"{row['Distance %']}%")
                st.metric("Signal", row["Type"])

            st.write("**All Pivot Levels:**")
            levels_df = pd.DataFrame([levels]).T
            levels_df.columns = ["Price"]
            st.dataframe(levels_df, use_container_width=True)

    elif results is not None and results.empty:
        st.warning("No stocks found within the proximity threshold. Try increasing the proximity %.")
