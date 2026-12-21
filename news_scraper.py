import requests
import re
import trafilatura
from playwright.sync_api import sync_playwright
from playwright.sync_api import Error as PlaywrightError
from config import FAILURE_MESSAGES

TIMESTAMP_LINE = re.compile(r"(?m)^\s*[-–—]?\s*\d{1,2}:\d{2}\s*$")

def valid_content(text):
    if text is None or not text.strip():
        return False

    text = text.lower()
    text = re.sub(TIMESTAMP_LINE, "", text)
    if len(text.split()) <= 80:
        return False

    return not any(message in text for message in FAILURE_MESSAGES)

def scrape_playwright(articles):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for article in articles:
            print(f"Retrying article {article['title']}")
            page = None
            try:
                page = browser.new_page(
                    java_script_enabled=True
                )

                response = page.goto(
                    article["url"],
                    wait_until="domcontentloaded",
                    timeout=20000
                )

                if response is None:
                    print(f"No navigation response: {article['url']}")
                    continue

                page.wait_for_timeout(5000)

                html = page.content()

                text = trafilatura.extract(html)
                
                if valid_content(text):
                    article["content"] = text
            except PlaywrightError as error:
                print(f"Playwright erorr: {error}")
                continue
            finally:
                if page is not None:
                    page.close()


        browser.close()

def scrape_article(session, url):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        )
    }
    try:
        response = session.get(url, headers=headers, timeout=10)
        text = trafilatura.extract(response.text)

        if text is None:
            print("Could not extract text")
            return

        if not valid_content(text):
            print("Extraction failed, retrying later with browser")
            return

        return text

    except requests.RequestException as error:
        print(f"Request error: {error}")
        return

def scrape_articles(articles, session):
    retry_articles = []

    for article in articles:
        print(f"Scraping article {article["title"]}")
        text = scrape_article(session, article["url"])
        if(valid_content(text)):
            article["content"] = text
        else:
            retry_articles.append(article)


    if retry_articles:
        print(f"Retrying {len(retry_articles)} articles...")
        scrape_playwright(retry_articles)
