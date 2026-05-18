import streamlit as st
import pandas as pd
from brokers.kite_broker import (
    is_kite_configured, get_kite_login_url, authenticate_kite,
    get_kite_client, place_order, get_positions, get_holdings, get_orders
)
from data.nse_data import get_nifty200


def render_orders_page():
    st.header("Order Placement - Kite Zerodha")

    if not is_kite_configured():
        st.warning("Kite Zerodha API is not configured.")
        st.info("""
        **Setup Instructions:**
        1. Get API credentials from [Kite Developer](https://developers.kite.trade/)
        2. Create a `.env` file in the project root with:
        ```
        KITE_API_KEY=your_api_key
        KITE_API_SECRET=your_api_secret
        ```
        3. Restart the app
        """)
        return

    kite = get_kite_client()
    if not kite:
        st.subheader("Login to Kite")
        login_url = get_kite_login_url()
        if login_url:
            st.markdown(f"[Click here to login to Kite]({login_url})")

        request_token = st.text_input("Enter Request Token (from redirect URL)", key="kite_token")
        if request_token and st.button("Authenticate", key="kite_auth"):
            token = authenticate_kite(request_token)
            if token:
                st.success("Successfully authenticated with Kite!")
                st.rerun()
            else:
                st.error("Authentication failed. Please try again.")
        return

    st.success("Connected to Kite Zerodha")

    tab1, tab2, tab3 = st.tabs(["Place Order", "Positions", "Order Book"])

    with tab1:
        _render_order_form()

    with tab2:
        _render_positions()

    with tab3:
        _render_orders()


def _render_order_form():
    st.subheader("Place New Order")

    all_stocks = get_nifty200()
    col1, col2 = st.columns(2)

    with col1:
        symbol = st.selectbox("Symbol", all_stocks, key="order_symbol")
        quantity = st.number_input("Quantity", min_value=1, value=1, key="order_qty")
        transaction = st.radio("Transaction", ["BUY", "SELL"], horizontal=True, key="order_txn")

    with col2:
        order_type = st.selectbox("Order Type", ["MARKET", "LIMIT"], key="order_type")
        price = None
        if order_type == "LIMIT":
            price = st.number_input("Price", min_value=0.01, value=100.0, key="order_price")

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Symbol:** {symbol}")
        st.write(f"**Qty:** {quantity} | **Type:** {transaction} | **Order:** {order_type}")
        if price:
            st.write(f"**Price:** ₹{price}")

    with col2:
        if st.button("Place Order", type="primary", key="submit_order"):
            result = place_order(symbol, quantity, transaction, order_type, price)
            if result["status"] == "success":
                st.success(f"Order placed! ID: {result['order_id']}")
            else:
                st.error(f"Order failed: {result['message']}")


def _render_positions():
    st.subheader("Current Positions")
    positions = get_positions()
    if positions and positions.get("net"):
        df = pd.DataFrame(positions["net"])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No open positions")

    st.subheader("Holdings")
    holdings = get_holdings()
    if holdings:
        df = pd.DataFrame(holdings)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No holdings found")


def _render_orders():
    st.subheader("Order Book")
    orders = get_orders()
    if orders:
        df = pd.DataFrame(orders)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No orders today")
