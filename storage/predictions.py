import sqlite3
import json
from datetime import datetime, timezone

from config import DATA_DIR, ARTICLES_DB

def ensure_predictions():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ARTICLES_DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id TEXT NOT NULL,
                entity_id INT NOT NULL,
                model TEXT,
                prompt_version REAL,
                result TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                UNIQUE (article_id, entity_id),

                FOREIGN KEY (article_id) REFERENCES articles(id),
                FOREIGN KEY (entity_id) REFERENCES entities(id)
            )
            """
        )


def save_predictions(predictions):
    ensure_predictions()
    with sqlite3.connect(ARTICLES_DB) as con:
        con.executemany(
            """
            INSERT OR IGNORE INTO predictions (
                article_id, entity_id, model, prompt_version, result
            )
            VALUES(?, ?, ?, ?, ?)
            """,
            [
                (
                    prediction["article_id"],
                    prediction["entity_id"],
                    prediction["model"],
                    prediction["prompt_version"],
                    json.dumps(prediction["result"])
                )
                for prediction in predictions
            ]
        )

def get_unfinished_predictions():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ARTICLES_DB) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            """
            SELECT
                p.id AS prediction_id,
                p.entity_id,
                p.result,
                p.created_at,
                e.ticker
                FROM predictions AS p
                JOIN entities AS e
                    ON e.id = p.entity_id
                WHERE NOT EXISTS(
                    SELECT 1
                    FROM orders AS o
                    WHERE o.prediction_id = p.id
                )
                ORDER BY p.created_at
            """
        ).fetchall()

        unfinished = []
        
        for row in rows:
            prediction = json.loads(row["result"] or "{}")
            created_at = datetime.fromisoformat(row["created_at"])
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            prediction.update({
                "prediction_id": row["prediction_id"],
                "entity_id": row["entity_id"],
                "ticker": row["ticker"],
                "created_at": created_at,
            })
            unfinished.append(prediction)

        return unfinished
