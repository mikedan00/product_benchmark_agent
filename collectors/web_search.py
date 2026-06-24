from __future__ import annotations
from typing import List
import requests
from models import SourceItem
from utils.text import clean_text


def collect_tavily(product_name: str, api_key: str = "", limit: int = 10) -> List[SourceItem]:
    if not api_key:
        return []
    try:
        r = requests.post(
            "https://api.tavily.com/search",
            json={"api_key": api_key, "query": product_name, "search_depth": "advanced", "max_results": limit},
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
    except Exception:
        return []
    return [SourceItem(
        title=clean_text(x.get("title", "")),
        url=x.get("url", ""),
        source="Tavily Web Search",
        channel="web/search",
        summary=clean_text(x.get("content", ""))[:1000],
        score=float(x.get("score", 0) or 0),
        raw=x,
    ) for x in data.get("results", [])]


def collect_serpapi(product_name: str, api_key: str = "", limit: int = 10) -> List[SourceItem]:
    if not api_key:
        return []
    try:
        r = requests.get(
            "https://serpapi.com/search.json",
            params={"engine": "google", "q": product_name, "api_key": api_key, "num": limit},
            timeout=30,
        )
        r.raise_for_status()
        data = r.json()
    except Exception:
        return []
    out: List[SourceItem] = []
    for x in data.get("organic_results", [])[:limit]:
        out.append(SourceItem(
            title=clean_text(x.get("title", "")),
            url=x.get("link", ""),
            source="SerpAPI Google",
            channel="web/search",
            summary=clean_text(x.get("snippet", ""))[:1000],
            raw=x,
        ))
    return out
