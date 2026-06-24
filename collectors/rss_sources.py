from __future__ import annotations
from typing import List
from urllib.parse import quote_plus
import feedparser
from models import SourceItem
from utils.text import clean_text

STATIC_FEEDS = {
    "TechCrunch": "https://techcrunch.com/feed/",
    "The Verge": "https://www.theverge.com/rss/index.xml",
    "Engadget": "https://www.engadget.com/rss.xml",
    "ZDNet": "https://www.zdnet.com/news/rss.xml",
    "Google Blog": "https://blog.google/rss/",
    "Apple Newsroom": "https://www.apple.com/newsroom/rss-feed.rss",
    "Samsung Newsroom Global": "https://news.samsung.com/global/feed",
}


def _parse_feed(url: str, source_name: str, product_name: str, limit: int) -> List[SourceItem]:
    parsed = feedparser.parse(url)
    out: List[SourceItem] = []
    p = product_name.lower()
    for e in parsed.entries[: max(limit * 5, limit)]:
        title = clean_text(getattr(e, "title", ""))
        summary = clean_text(getattr(e, "summary", ""))
        link = getattr(e, "link", "")
        hay = f"{title} {summary}".lower()
        if p not in hay and source_name != "Google News":
            continue
        out.append(SourceItem(
            title=title,
            url=link,
            source=source_name,
            channel="rss/news",
            published_at=getattr(e, "published", ""),
            summary=summary[:800],
            author=getattr(e, "author", ""),
        ))
        if len(out) >= limit:
            break
    return out


def collect_rss(product_name: str, limit: int = 10) -> List[SourceItem]:
    items: List[SourceItem] = []
    google_news = f"https://news.google.com/rss/search?q={quote_plus(product_name)}&hl=en-US&gl=US&ceid=US:en"
    items += _parse_feed(google_news, "Google News", product_name, limit)
    for name, url in STATIC_FEEDS.items():
        try:
            items += _parse_feed(url, name, product_name, limit)
        except Exception:
            continue
    return items
