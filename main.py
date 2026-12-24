import requests

from news_collector import create_feeds, collect_articles, deduplicate
from news_scraper import scrape_articles
from storage.articles import save_articles
from storage.extractions import save_extractions
from storage.article_entities import save_links, get_unanalyzed_pairs
from storage.entities import get_all_entities, get_all_entity_aliases
from storage.predictions import save_predictions, get_unfinished_predictions, ensure_predictions
from storage.orders import save_orders, ensure_orders
from entity_extraction import extract_entities
from entity_matching import match_extractions
from article_analyzer import analyze_article
from risk_manager import evaluate_trade
from execute_orders import get_current_price, get_trading_client, execute_order

if __name__ == "__main__":
    articles = []
    feeds = create_feeds()
    print("Collecting articles..")
    for feed in feeds:
        articles.extend(collect_articles(feed["url"], feed["query"]))

    collected_articles = len(articles)
    print(f"Collected {collected_articles} articles")
    print("Deduplicating articles...")
    articles = deduplicate(articles)
    print(f"Removed {collected_articles - len(articles)}")
    collected_articles = len(articles)

    with requests.Session() as session:
        articles = scrape_articles(articles, session)

    articles = [
        article for article in articles
        if article.get("content", "").strip()
    ]

    success_articles = len(articles)

    print(f"Succesfully extracted {success_articles} out of {collected_articles} articles")

    save_articles(articles)

    print("Extracting entities...")

    extractions = extract_entities(articles)
    save_extractions(extractions)

    entities = get_all_entities()
    aliases = get_all_entity_aliases()

    print("Matching entities...")
    extractions, links = match_extractions(extractions, entities, aliases)
    save_extractions(extractions)
    save_links(links)

    ensure_predictions()

    jobs = get_unanalyzed_pairs()
    print("Analyzing articles...")

    predictions = []
    for job in jobs:
        predictions.append(analyze_article(job[0], job[1]))

    save_predictions(predictions)
    ensure_orders()
    unfinished = get_unfinished_predictions()

    print("Managing and executing orders...")
    orders = []
    for prediction in unfinished:
        try:
            price = get_current_price(prediction["ticker"])
            decision = evaluate_trade(prediction, prediction["created_at"], get_trading_client(), price)
            order = {
                "prediction_id": prediction["prediction_id"],
                "entity_id": prediction["entity_id"],
                "ticker": prediction["ticker"],
                "action": prediction["signal"]["action"],
                "risk_status": decision["status"],
                "risk_reason": decision["reason"],
                "quantity": decision["quantity"],
                "price": price,
                "alpaca_order_id": None
            }

            if decision["status"] == "APPROVED":
                order["alpaca_order_id"] = execute_order(order)

            orders.append(order)
        except:
            print("INVALID ORDER")

    save_orders(orders)
