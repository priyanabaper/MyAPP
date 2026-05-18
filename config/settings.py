import os
import yaml
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.yaml"


def load_config():
    with open(CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)


_config = load_config()

# Broker settings
KITE_API_KEY = os.getenv("KITE_API_KEY", "")
KITE_API_SECRET = os.getenv("KITE_API_SECRET", "")
KITE_REDIRECT_URL = _config["brokers"]["kite"]["redirect_url"]

FYERS_APP_ID = os.getenv("FYERS_APP_ID", "")
FYERS_SECRET_KEY = os.getenv("FYERS_SECRET_KEY", "")
FYERS_REDIRECT_URL = _config["brokers"]["fyers"]["redirect_url"]

# Screener settings
PIVOT_PROXIMITY_PCT = _config["screener"]["pivot_proximity_pct"]
MIN_CIRCUIT_DAYS = _config["screener"]["min_circuit_days"]
LOOKBACK_DAYS = _config["screener"]["lookback_days"]

# Fundamental thresholds
FUNDAMENTALS = _config["fundamentals"]

# News feeds
NEWS_FEEDS = _config["news"]["feeds"]
NEWS_MAX_ARTICLES = _config["news"]["max_articles"]
