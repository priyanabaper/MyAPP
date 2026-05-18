from config.constants import NIFTY_50, NIFTY_200_EXTRA


def get_nifty50():
    return NIFTY_50.copy()


def get_nifty200():
    return NIFTY_50 + NIFTY_200_EXTRA


def get_all_stocks():
    return get_nifty200()


def get_stock_universe(universe_name):
    if universe_name == "Nifty 50":
        return get_nifty50()
    elif universe_name == "Nifty 200":
        return get_nifty200()
    return get_nifty50()
