import re
import sqlite3

from config import ARTICLES_DB
from models import Extraction, Entity, Alias, Link


def normalize_name(value: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", value.casefold()).split())

def match_extractions(extractions: list[Extraction], entities: list[Entity], aliases: list[Alias]) -> tuple[list[Extraction], list[Link]]:
    links = []
    updated_extractions = []

    entities_by_name = {
        normalize_name(entity["name"]): entity["id"]
        for entity in entities
    }
    aliases_by_name = {
        normalize_name(alias["alias"]): alias["entity_id"]
        for alias in aliases
    }

    for extraction in extractions:
        if extraction["status"] != "COMPLETED":
            updated_extractions.append(extraction)
            continue
        
        mentions = extraction["result"].get("mentions", [])
        needs_review = False

        for mention in mentions:
            name = normalize_name(mention["name"])
            candidates = set()

            if name in entities_by_name:
                candidates.add(entities_by_name[name])
            if name in aliases_by_name:
                candidates.add(aliases_by_name[name])

            if len(candidates) == 1:
                links.append({
                    "article_id": extraction["article_id"],
                    "entity_id": candidates.pop(),
                    "role": mention["role"]
                })
            else:
                needs_review = True
        if needs_review:
            extraction["status"] = "REVIEW_REQUIRED"

        updated_extractions.append(extraction)
    
    return updated_extractions, links
