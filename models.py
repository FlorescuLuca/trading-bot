from typing import Optional, TypedDict


class Article(TypedDict):
    title: Optional[str]
    url: str
    queries: list[str]
    published: Optional[str]
    source: Optional[str]
    content: str
