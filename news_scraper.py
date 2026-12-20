import requests
import trafilatura
from playwright.sync_api import sync_playwright
from config import FAILURE_MESSAGES

def valid_content(text):
    if text is None:
        return False

    text = text.lower()

    return not any(message in text for message in FAILURE_MESSAGES)

def scrape_playwright(urls, contents):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        for url in urls:
            page = browser.new_page(
                java_script_enabled=True
            )

            page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=20000
            )

            page.wait_for_timeout(5000)

            html = page.content()

            text = trafilatura.extract(html)
            
            if valid_content(text):
                contents.append(text)

        browser.close()

def scrape_article(session, url, contents, retry_links):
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
            retry_links.append(url)
            return

        contents.append(text)

    except requests.RequestException as error:
        print(f"Request error: {error}")
        return

def scrape_articles(articles, session):
    contents = []
    retry_links = []

    for article in articles:
        print(f"Scraping article {article["title"]}")
        scrape_article(session, article["url"], contents, retry_links)

    if retry_links is not None:
        print(f"Retrying {len(retry_links)} links...")
        scrape_playwright(retry_links, contents)

    return contents
