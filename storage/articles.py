import sqlite3
import json

from config import DATA_DIR, ARTICLES_DB
from models import Article

def save_articles(articles: list[Article]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ARTICLES_DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS articles (
                id TEXT PRIMARY KEY,
                title TEXT,
                url TEXT NOT NULL,
                queries TEXT NOT NULL,
                published TEXT,
                source TEXT,
                content TEXT NOT NULL DEFAULT '',
                saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        con.executemany(
            """
            INSERT INTO articles (
                id, title, url, queries, published, source, content
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                title = excluded.title,
                url = excluded.url,
                queries = excluded.queries,
                published = excluded.published,
                source = excluded.source,
                content = CASE
                    WHEN excluded.content <> '' THEN excluded.content
                    ELSE articles.content
                END,
                saved_at = CURRENT_TIMESTAMP
            """,
            [
                (
                    article["id"],
                    article["title"],
                    article["url"],
                    json.dumps(article["queries"]),
                    article["published"],
                    article["source"],
                    article["content"]
                )
                for article in articles
            ]
        )

