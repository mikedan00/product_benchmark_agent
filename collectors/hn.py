from __future__ import annotations
from typing import List
import requests
from models import SourceItem
from utils.text import clean_text


def collect_hn(product_name: str, limit: int = 10) -> List[SourceItem]:
    try:
        r = requests.get(
            "https://hn.algolia.com/api/v1/search_by_date",
            params={"query": product_name, "tags": "story", "hitsPerPage": limit},
            timeout=20,
        )
        r.raise_for_status()
        data = r.json()
    except Exception:
        return []
    out: List[SourceItem] = []
    for h in data.get("hits", [])[:limit]:
        url = h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}"
        out.append(SourceItem(
            title=clean_text(h.get("title") or h.get("story_title") or ""),
            url=url,
            source="Hacker News",
            channel="community/hn",
            published_at=h.get("created_at", ""),
            summary=clean_text(h.get("story_text") or "")[:700],
            author=h.get("author", ""),
            score=float(h.get("points", 0) or 0),
            raw=h,
        ))
    return out
