import requests
from news_collector import create_feeds, collect_articles
from news_scraper import scrape_articles

if __name__ == "__main__":
    articles = []
    feeds = create_feeds()
    print("Collecting articles..")
    for feed in feeds:
        articles.extend(collect_articles(feed["url"], feed["query"]))

    collected_articles = len(articles)
    print(f"Collected {collected_articles} articles")

    with requests.Session() as session:
        articles = scrape_articles(articles, session)

    articles = [
        article for article in articles
        if article.get("content", "").strip()
    ]

    success_articles = len(articles)

    for article in articles:
        print(", ".join(article["queries"]))
        print(len(article["content"].split()))
        print('-' * 50)
        print(article["content"])
        print('-' * 50)

    print(f"Succesfully extracted {success_articles} out of {collected_articles} articles")
