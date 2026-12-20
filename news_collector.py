import feedparser
from urllib.parse import urlencode
from googlenewsdecoder import GoogleDecoder
from config import FEED_PARAMS, FEED_QUERIES

def create_feed(query):
    params = {
        "q": f"{query} when:{FEED_PARAMS['timeframe']}",
        "hl": FEED_PARAMS["language"],
        "gl": FEED_PARAMS["country"],
        "ceid": f"{FEED_PARAMS['country']}:{FEED_PARAMS['language'].split('-')[0]}"
    }

    url = "https://news.google.com/rss/search?" + urlencode(params)

    return url

def create_feeds():
    feeds = []

    for query in FEED_QUERIES:
        url = create_feed(query)
        feeds.append(url)

    return feeds

def collect_articles(feedUrl, articles):
    feed = feedparser.parse(feedUrl)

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

        for entry in feed.entries:
            result = decoder.decode_google_news_url(entry.get("link"))
            if not result.get("success"):
                continue
            articles.append({
                "title": entry.get("title"),
                "url": result["decoded_url"],
                "published": entry.get("published"),
                "source": entry.get("source", {}).get("title")
            })
