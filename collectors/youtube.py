from __future__ import annotations
from typing import List
from urllib.parse import quote_plus
import requests
import feedparser
from models import SourceItem
from utils.text import clean_text


def collect_youtube(product_name: str, api_key: str = "", limit: int = 10) -> List[SourceItem]:
    if api_key:
        return _collect_youtube_api(product_name, api_key, limit)
    return _collect_youtube_rss(product_name, limit)


def _collect_youtube_rss(product_name: str, limit: int) -> List[SourceItem]:
    url = f"https://www.youtube.com/feeds/videos.xml?search_query={quote_plus(product_name)}"
    parsed = feedparser.parse(url)
    out: List[SourceItem] = []
    for e in parsed.entries[:limit]:
        out.append(SourceItem(
            title=clean_text(getattr(e, "title", "")),
            url=getattr(e, "link", ""),
            source="YouTube RSS",
            channel="video/youtube",
            published_at=getattr(e, "published", ""),
            summary=clean_text(getattr(e, "summary", ""))[:500],
            author=getattr(e, "author", ""),
        ))
    return out


def _collect_youtube_api(product_name: str, api_key: str, limit: int) -> List[SourceItem]:
    endpoint = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": product_name,
        "type": "video",
        "order": "date",
        "maxResults": min(limit, 25),
        "key": api_key,
    }
    r = requests.get(endpoint, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    out: List[SourceItem] = []
    for row in data.get("items", []):
        sn = row.get("snippet", {})
        vid = row.get("id", {}).get("videoId", "")
        if not vid:
            continue
        out.append(SourceItem(
            title=clean_text(sn.get("title", "")),
            url=f"https://www.youtube.com/watch?v={vid}",
            source="YouTube API",
            channel="video/youtube",
            published_at=sn.get("publishedAt", ""),
            summary=clean_text(sn.get("description", ""))[:700],
            author=sn.get("channelTitle", ""),
            raw=row,
        ))
    return out
