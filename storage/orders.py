from uuid import UUID
import sqlite3

from config import DATA_DIR, ARTICLES_DB

def ensure_orders():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ARTICLES_DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                prediction_id INT PRIMARY KEY,
                entity_id INT NOT NULL,
                ticker TEXT NOT NULL,
                action TEXT NOT NULL,
                risk_status TEXT NOT NULL,
                risk_reason TEXT NOT NULL,
                quantity REAL,
                price REAL,
                alpaca_order_id TEXT UNIQUE,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (prediction_id) REFERENCES predictions(id),
                FOREIGN KEY (entity_id) REFERENCES entities(id)
            )
            """
        )


def save_orders(orders):
    ensure_orders()
    orders = [
        {
            key: str(value) if isinstance(value, UUID) else value
            for  key, value in order.items()
        }
        for order in orders
    ]
    with sqlite3.connect(ARTICLES_DB) as con:
        con.executemany(
            """
            INSERT OR IGNORE INTO orders (
                prediction_id, entity_id, ticker, action, risk_status, risk_reason, quantity, price, alpaca_order_id
            )
            VALUES(:prediction_id, :entity_id, :ticker, :action, :risk_status, :risk_reason, :quantity, :price, :alpaca_order_id)
            """,
            orders
        )
