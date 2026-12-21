import feedparser
from urllib.parse import urlencode
from googlenewsdecoder import GoogleDecoder
from config import FEED_PARAMS, FEED_QUERIES
from models import Article

def create_feed(query):
    params = {
        "q": f"{query} when:{FEED_PARAMS['timeframe']}",
        "hl": FEED_PARAMS["language"],
        "gl": FEED_PARAMS["country"],
        "ceid": f"{FEED_PARAMS['country']}:{FEED_PARAMS['language'].split('-')[0]}"
    }

    feed = {
        "url": "https://news.google.com/rss/search?" + urlencode(params),
        "query": query    
    }
    return feed

def create_feeds():
    feeds = []

    for query in FEED_QUERIES:
        feed = create_feed(query)
        feeds.append(feed)

    return feeds

def collect_articles(feed_url, query):
    print(f"Parsing feed {query}...")
    feed = feedparser.parse(feed_url)
    articles: list[Article] = []

    with GoogleDecoder() as decoder:

        decoder.client.cookies.set(
            "CONSENT",
            "YES+cb",
            domain=".google.com"
        )

        decoder.client.cookies.set(
            "SOCS",
            "CAI",
            domain=".google.com"
        )

        if not feed.entries:
            print(f"No entries found in feed {query}")

        for entry in feed.entries:
            print(f"Decoding url for {entry.get('title')}")
            result = decoder.decode_google_news_url(entry.get("link"))
            if not result.get("success"):
                continue
            articles.append({
                "title": entry.get("title"),
                "url": result["decoded_url"],
                "queries": [query],
                "published": entry.get("published"),
                "source": entry.get("source", {}).get("title"),
                "content": ""
            })

    return articles
