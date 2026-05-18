import streamlit as st
from config.settings import KITE_API_KEY, KITE_API_SECRET, KITE_REDIRECT_URL


def is_kite_configured():
    return bool(KITE_API_KEY and KITE_API_SECRET and
                KITE_API_KEY != "your_kite_api_key")


def get_kite_login_url():
    if not is_kite_configured():
        return None
    try:
        from kiteconnect import KiteConnect
        kite = KiteConnect(api_key=KITE_API_KEY)
        return kite.login_url()
    except Exception as e:
        st.error(f"Kite login error: {e}")
        return None


def authenticate_kite(request_token):
    if not is_kite_configured():
        return None
    try:
        from kiteconnect import KiteConnect
        kite = KiteConnect(api_key=KITE_API_KEY)
        data = kite.generate_session(request_token, api_secret=KITE_API_SECRET)
        if data and "access_token" in data:
            st.session_state["kite_access_token"] = data["access_token"]
            return data["access_token"]
    except Exception as e:
        st.error(f"Kite auth error: {e}")
    return None


def get_kite_client():
    token = st.session_state.get("kite_access_token")
    if not token:
        return None
    try:
        from kiteconnect import KiteConnect
        kite = KiteConnect(api_key=KITE_API_KEY)
        kite.set_access_token(token)
        return kite
    except Exception:
        return None


def place_order(symbol, quantity, transaction_type, order_type="MARKET", price=None):
    kite = get_kite_client()
    if not kite:
        return {"status": "error", "message": "Not authenticated with Kite"}

    try:
        from kiteconnect import KiteConnect
        order_params = {
            "tradingsymbol": symbol,
            "exchange": "NSE",
            "transaction_type": transaction_type,
            "quantity": quantity,
            "order_type": order_type,
            "product": "MIS",
            "variety": "regular",
        }
        if order_type == "LIMIT" and price:
            order_params["price"] = price

        order_id = kite.place_order(**order_params)
        return {"status": "success", "order_id": order_id}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def get_positions():
    kite = get_kite_client()
    if not kite:
        return None
    try:
        return kite.positions()
    except Exception:
        return None


def get_holdings():
    kite = get_kite_client()
    if not kite:
        return None
    try:
        return kite.holdings()
    except Exception:
        return None


def get_orders():
    kite = get_kite_client()
    if not kite:
        return None
    try:
        return kite.orders()
    except Exception:
        return None
