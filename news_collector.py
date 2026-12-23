import feedparser
from urllib.parse import urlencode, urlsplit, urlunsplit
from googlenewsdecoder import GoogleDecoder
from hashlib import sha256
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

def article_id(url: str) -> str:
    parts = urlsplit(url)
    
    scheme = parts.scheme.lower()
    netloc = parts.netloc.lower()
    path = parts.path.rstrip("/") or "/"
    query = parts.query

    if netloc.startswith("www."):
        netloc = netloc[:4]

    normalized_url = urlunsplit((
        scheme,
        netloc,
        path,
        query,
        "",
    ))

    return sha256(normalized_url.encode("utf-8")).hexdigest()

def deduplicate(articles: list[Article]):
    by_id = {}
    for article in articles:
        existing = by_id.get(article["id"])
        if existing is None:
            by_id[article["id"]] = article
        elif article["queries"][0] not in existing["queries"]:
            existing["queries"].extend(article["queries"])

    return list(by_id.values())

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
            source = entry.get("source", {}).get("title")
            title = entry.get("title")
            source_suffix = f" - {source}" if source else None
            if title and source_suffix and title.endswith(source_suffix):
                title = title[:-len(source_suffix)].rstrip()

            articles.append({
                "id": article_id(result["decoded_url"]),
                "title": title,
                "url": result["decoded_url"],
                "queries": [query],
                "published": entry.get("published"),
                "source": source,
                "content": "",
            })
    
    return articles
