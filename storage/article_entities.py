import sqlite3
import json

from config import DATA_DIR, ARTICLES_DB
from models import Link, Article, Entity

def save_links(links: list[Link]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ARTICLES_DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS article_entities (
                article_id TEXT NOT NULL,
                entity_id INTEGER NOT NULL,
                role TEXT NOT NULL,

                PRIMARY KEY (article_id, entity_id, role),
                
                FOREIGN KEY (article_id) REFERENCES articles(id),
                FOREIGN KEY (entity_id) REFERENCES  entities(id)
            )
            """
        )
        con.executemany(
            """
            INSERT OR IGNORE INTO article_entities (
                article_id, entity_id, role
            )
            VALUES(:article_id, :entity_id, :role)
            """,
            links
        )

def get_unanalyzed_pairs():
    with sqlite3.connect(ARTICLES_DB) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            """
            SELECT
                a.id AS article_id,
                a.title,
                a.url,
                a.queries,
                a.published,
                a.source,
                a.content,
                e.id AS entity_id,
                e.name AS entity_name,
                e.ticker AS entity_ticker,
                e.exchange AS entity_exchange,
                e.country AS entity_country,
                e.cik AS entity_cik
            FROM article_entities AS ae
            JOIN articles AS a
                ON a.id = ae.article_id
            JOIN entities AS e
                ON e.id = ae.entity_id
            JOIN extractions AS x
                ON x.article_id = a.id
            LEFT JOIN predictions AS p
                ON p.article_id = a.id
               AND p.entity_id = e.id
            WHERE p.article_id IS NULL
              AND x.status = 'COMPLETED'
            ORDER BY a.published DESC
            """
        ).fetchall()
    jobs = []
    for row in rows:
        article: Article = {
            "id": row["article_id"],
            "title": row["title"],
            "url": row["url"],
            "queries": json.loads(row["queries"]),
            "published": row["published"],
            "source": row["source"],
            "content": row["content"],
        }
        entity: Entity = {
            "id": row["entity_id"],
            "name": row["entity_name"],
            "ticker": row["entity_ticker"],
            "exchange": row["entity_exchange"],
            "country": row["entity_country"],
            "cik": row["entity_cik"],
        }
        
        jobs.append([article, entity])

    return jobs
