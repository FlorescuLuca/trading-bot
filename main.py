import requests
from news_collector import create_feeds, collect_articles
from news_scraper import scrape_articles

if __name__ == "__main__":
    articles = []
    feedUrls = create_feeds()
    print("Collecting articles..")
    for url in feedUrls:
        collect_articles(url, articles)
    print(f"Collected {len(articles)} articles")

    with requests.Session() as session:
        contents = scrape_articles(articles, session)

    for content in contents:
        print(content)
        print('-' * 50)
