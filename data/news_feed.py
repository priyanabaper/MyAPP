import feedparser
import re
import streamlit as st
from datetime import datetime
from config.settings import NEWS_FEEDS, NEWS_MAX_ARTICLES
from config.constants import NIFTY_50, NIFTY_200_EXTRA

ALL_STOCK_NAMES = {
    "RELIANCE": ["Reliance", "RIL"],
    "TCS": ["TCS", "Tata Consultancy"],
    "HDFCBANK": ["HDFC Bank"],
    "INFY": ["Infosys", "Infy"],
    "ICICIBANK": ["ICICI Bank", "ICICI"],
    "HINDUNILVR": ["HUL", "Hindustan Unilever"],
    "ITC": ["ITC"],
    "SBIN": ["SBI", "State Bank"],
    "BHARTIARTL": ["Bharti Airtel", "Airtel"],
    "KOTAKBANK": ["Kotak", "Kotak Mahindra"],
    "LT": ["L&T", "Larsen"],
    "AXISBANK": ["Axis Bank"],
    "MARUTI": ["Maruti", "Maruti Suzuki"],
    "TITAN": ["Titan"],
    "SUNPHARMA": ["Sun Pharma"],
    "BAJFINANCE": ["Bajaj Finance"],
    "TATAMOTORS": ["Tata Motors"],
    "HCLTECH": ["HCL Tech"],
    "WIPRO": ["Wipro"],
    "ADANIENT": ["Adani Enterprises", "Adani"],
    "TATASTEEL": ["Tata Steel"],
    "ONGC": ["ONGC"],
    "JSWSTEEL": ["JSW Steel", "JSW"],
    "COALINDIA": ["Coal India"],
    "ZOMATO": ["Zomato"],
    "HAL": ["HAL", "Hindustan Aeronautics"],
    "BEL": ["BEL", "Bharat Electronics"],
    "TATAPOWER": ["Tata Power"],
    "DLF": ["DLF"],
    "INDIGO": ["IndiGo"],
}


@st.cache_data(ttl=900)
def fetch_news():
    all_articles = []
    for feed_config in NEWS_FEEDS:
        try:
            feed = feedparser.parse(feed_config["url"])
            for entry in feed.entries[:NEWS_MAX_ARTICLES]:
                published = ""
                if hasattr(entry, "published"):
                    published = entry.published
                all_articles.append({
                    "title": entry.get("title", ""),
                    "link": entry.get("link", ""),
                    "published": published,
                    "source": feed_config["name"],
                })
        except Exception:
            continue
    return all_articles[:NEWS_MAX_ARTICLES]


def extract_stock_mentions(articles):
    stock_mentions = {}
    for article in articles:
        title = article["title"]
        for symbol, names in ALL_STOCK_NAMES.items():
            for name in names:
                if re.search(rf'\b{re.escape(name)}\b', title, re.IGNORECASE):
                    if symbol not in stock_mentions:
                        stock_mentions[symbol] = []
                    stock_mentions[symbol].append(article)
                    break
    return stock_mentions


def get_trending_stocks():
    articles = fetch_news()
    mentions = extract_stock_mentions(articles)
    trending = sorted(mentions.items(), key=lambda x: len(x[1]), reverse=True)
    return trending, articles
