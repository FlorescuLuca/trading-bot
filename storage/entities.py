import sqlite3
import json
from pathlib import Path

from config import DATA_DIR, ARTICLES_DB, ENTITY_JSON, ALIAS_JSON
from models import Entity, Alias

def ensure_entities():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ARTICLES_DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS entities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                ticker TEXT,
                exchange TEXT,
                country TEXT,
                cik TEXT UNIQUE
            )
            """
        )

def ensure_aliases():
    with sqlite3.connect(ARTICLES_DB) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS aliases (
                entity_id INTEGER NOT NULL,
                alias TEXT NOT NULL,

                PRIMARY KEY (entity_id, alias),

                FOREIGN KEY (entity_id) REFERENCES entities(id)
            )
            """
        )

def save_entities(entities: list[dict]) -> None:
    ensure_entities()
    with sqlite3.connect(ARTICLES_DB) as con:
        con.executemany(
            """
            INSERT or IGNORE INTO entities (
                cik, name, ticker, exchange, country
            )
            VALUES (:cik, :name, :ticker, :exchange, :country)
            """,
            entities
        )

def save_entity_aliases(aliases: list[Alias]) -> None:
    ensure_aliases()
    with sqlite3.connect(ARTICLES_DB) as con:
        con.executemany(
            """
            INSERT OR IGNORE INTO aliases (
                entity_id, alias
            )
            VALUES (:entity_id, :alias)
            """,
            aliases
        )

def populate_entities_from_json(path) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    entities = []
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    for entity in data["data"]:
        entities.append({
            "cik": entity[0],
            "name": entity[1],
            "ticker": entity[2],
            "exchange": entity[3],
            "country": "US"
        })

    save_entities(entities)

def populate_aliases_from_json(path) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    entities_by_cik = {
        str(entity["cik"]).zfill(10): entity["id"]
        for entity in get_all_entities()
        if entity["cik"]
    }
    aliases = []
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    for alias in data:
        cik = str(alias["cik"]).strip().zfill(10)
        entity_id = entities_by_cik.get(cik)
        if entity_id is not None:
            aliases.append({
                "entity_id": entity_id,
                "alias": alias["name"].strip()
            })

    save_entity_aliases(aliases)


def get_all_entities() -> list[Entity]:
    ensure_entities()
    entities = []
    with sqlite3.connect(ARTICLES_DB) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            """
            SELECT id, name, ticker, exchange, country, cik
            FROM entities
            ORDER BY id
            """
        ).fetchall()

    return [Entity(row) for row in rows]

def get_all_entity_aliases() -> list[Alias]:
    ensure_aliases()
    aliases = []
    with sqlite3.connect(ARTICLES_DB) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(
            """
            SELECT entity_id, alias
            FROM aliases
            ORDER by entity_id
            """
        ).fetchall()

    return [Alias(row) for row in rows]

if __name__ == "__main__":
    populate_entities_from_json(ENTITY_JSON)
    populate_aliases_from_json(ALIAS_JSON)
