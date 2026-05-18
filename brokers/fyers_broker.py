import streamlit as st
from config.settings import FYERS_APP_ID, FYERS_SECRET_KEY, FYERS_REDIRECT_URL


def is_fyers_configured():
    return bool(FYERS_APP_ID and FYERS_SECRET_KEY and
                FYERS_APP_ID != "your_fyers_app_id")


def get_fyers_login_url():
    if not is_fyers_configured():
        return None
    try:
        from fyers_apiv3 import fyersModel
        session = fyersModel.SessionModel(
            client_id=FYERS_APP_ID,
            secret_key=FYERS_SECRET_KEY,
            redirect_uri=FYERS_REDIRECT_URL,
            response_type="code",
            grant_type="authorization_code",
        )
        return session.generate_authcode()
    except Exception as e:
        st.error(f"Fyers login URL error: {e}")
        return None


def authenticate_fyers(auth_code):
    if not is_fyers_configured():
        return None
    try:
        from fyers_apiv3 import fyersModel
        session = fyersModel.SessionModel(
            client_id=FYERS_APP_ID,
            secret_key=FYERS_SECRET_KEY,
            redirect_uri=FYERS_REDIRECT_URL,
            response_type="code",
            grant_type="authorization_code",
        )
        session.set_token(auth_code)
        response = session.generate_token()
        if "access_token" in response:
            st.session_state["fyers_access_token"] = response["access_token"]
            return response["access_token"]
    except Exception as e:
        st.error(f"Fyers auth error: {e}")
    return None


def get_fyers_client():
    token = st.session_state.get("fyers_access_token")
    if not token:
        return None
    try:
        from fyers_apiv3 import fyersModel
        fyers = fyersModel.FyersModel(
            client_id=FYERS_APP_ID,
            is_async=False,
            token=token,
            log_path="",
        )
        return fyers
    except Exception:
        return None


def get_fyers_historical(symbol, resolution="D", from_date=None, to_date=None):
    fyers = get_fyers_client()
    if not fyers:
        return None
    try:
        import datetime
        if not to_date:
            to_date = datetime.date.today().strftime("%Y-%m-%d")
        if not from_date:
            from_date = (datetime.date.today() - datetime.timedelta(days=30)).strftime("%Y-%m-%d")

        data = {
            "symbol": f"NSE:{symbol}-EQ",
            "resolution": resolution,
            "date_format": "1",
            "range_from": from_date,
            "range_to": to_date,
            "cont_flag": "1",
        }
        response = fyers.history(data=data)
        if response and response.get("candles"):
            import pandas as pd
            df = pd.DataFrame(response["candles"],
                              columns=["timestamp", "Open", "High", "Low", "Close", "Volume"])
            df["Date"] = pd.to_datetime(df["timestamp"], unit="s")
            df.set_index("Date", inplace=True)
            return df
    except Exception:
        pass
    return None
