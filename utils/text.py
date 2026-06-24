from __future__ import annotations
import re
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from typing import Iterable, List
from models import SourceItem


def clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s


def normalize_url(url: str) -> str:
    try:
        parts = urlparse(url)
        query = parse_qs(parts.query)
        drop = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid"}
        query = {k: v for k, v in query.items() if k not in drop}
        return urlunparse((parts.scheme, parts.netloc.lower(), parts.path.rstrip('/'), '', urlencode(query, doseq=True), ''))
    except Exception:
        return url


def dedupe_items(items: Iterable[SourceItem]) -> List[SourceItem]:
    seen = set()
    out: List[SourceItem] = []
    for item in items:
        key = normalize_url(item.url) or clean_text(item.title).lower()
        if not key or key in seen:
            continue
        seen.add(key)
        item.title = clean_text(item.title)
        item.summary = clean_text(item.summary)
        out.append(item)
    return out


def truncate(text: str, max_chars: int = 4000) -> str:
    text = clean_text(text)
    return text if len(text) <= max_chars else text[:max_chars] + "..."
