import requests
import re
import trafilatura
from playwright.sync_api import sync_playwright
from playwright.sync_api import Error as PlaywrightError
from config import (
    FAILURE_MESSAGES,
    MIN_CONTENT_WORDS,
    MAX_CONTENT_WORDS,
    PLAYWRIGHT_HEADLESS,
    PLAYWRIGHT_JAVASCRIPT_ENABLED,
    PLAYWRIGHT_NAVIGATION_TIMEOUT_MS,
    PLAYWRIGHT_POST_NAVIGATION_WAIT_MS,
    PLAYWRIGHT_WAIT_UNTIL,
    REQUEST_TIMEOUT_SECONDS,
    REQUEST_USER_AGENT,
    TIMESTAMP_LINE_PATTERN,
)
from models import Article

TIMESTAMP_LINE = re.compile(TIMESTAMP_LINE_PATTERN)

def valid_content(text):
    if text is None or not text.strip():
        return False

    text = text.lower()
    text = re.sub(TIMESTAMP_LINE, "", text)
    if len(text.split()) <= MIN_CONTENT_WORDS or len(text.split()) >= MAX_CONTENT_WORDS:
        return False

    return not any(message in text for message in FAILURE_MESSAGES)

def scrape_playwright(articles: list[Article]) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=PLAYWRIGHT_HEADLESS)

        for article in articles:
            print(f"Retrying article {article['title']}")
            page = None
            try:
                page = browser.new_page(
                    java_script_enabled=PLAYWRIGHT_JAVASCRIPT_ENABLED
                )

                response = page.goto(
                    article["url"],
                    wait_until=PLAYWRIGHT_WAIT_UNTIL,
                    timeout=PLAYWRIGHT_NAVIGATION_TIMEOUT_MS
                )

                if response is None:
                    print(f"No navigation response: {article['url']}")
                    continue
                if response.status >= 400:
                    print(f"HTTP {response.status} for {article['url']}")
                    continue

                page.wait_for_timeout(PLAYWRIGHT_POST_NAVIGATION_WAIT_MS)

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
    headers = {"User-Agent": REQUEST_USER_AGENT}
    try:
        response = session.get(
            url,
            headers=headers,
            timeout=REQUEST_TIMEOUT_SECONDS
        )
        response.raise_for_status()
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

def scrape_articles(articles: list[Article], session) -> list[Article]:
    retry_articles = []

    for article in articles:
        print(f"Scraping article {article['title']}")
        text = scrape_article(session, article["url"])
        if(valid_content(text)):
            article["content"] = text
        else:
            retry_articles.append(article)

    if retry_articles:
        print(f"Retrying {len(retry_articles)} articles...")
        scrape_playwright(retry_articles)

    return articles
