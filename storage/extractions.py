import sqlite3
import json

from config import DATA_DIR, ARTICLES_DB

def save_extractions(extractions):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ARTICLES_DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS extractions (
                article_id TEXT PRIMARY KEY,
                status TEXT NOT NULL DEFAULT 'PENDING',
                result_json TEXT,
                model TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (article_id) REFERENCES articles(id),

                CHECK (status IN (
                    'PENDING',
                    'COMPLETED',
                    'FAILED',
                    'REVIEW_REQUIRED'
                ))
            )
            """
        )
        con.executemany(
            """
            INSERT INTO extractions (
                article_id, status, result_json, model
            )
            VALUES(?, ?, ?, ?)
            ON CONFLICT(article_id) DO UPDATE SET
            status = excluded.status,
            result_json = excluded.result_json,
            model = excluded.model
            """,
            [
                (
                    extraction["article_id"],
                    extraction["status"],
                    json.dumps(extraction["result"]),
                    extraction["model"],
                )
                for extraction in extractions
            ]
        )
