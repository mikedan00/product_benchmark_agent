from __future__ import annotations
from typing import List
from urllib.parse import quote_plus
import requests
from models import SourceItem
from utils.text import clean_text


def collect_reddit(product_name: str, limit: int = 10, user_agent: str = "product-benchmark-agent/1.0") -> List[SourceItem]:
    # No OAuth required for public JSON search. Heavy usage should use official API auth.
    subreddits = "technology+gadgets+apple+Android+Samsung+GooglePixel+iphone"
    url = f"https://www.reddit.com/r/{subreddits}/search.json"
    params = {"q": product_name, "restrict_sr": "0", "sort": "new", "limit": limit}
    headers = {"User-Agent": user_agent}
    try:
        r = requests.get(url, params=params, headers=headers, timeout=20)
        r.raise_for_status()
        data = r.json()
    except Exception:
        return []
    out: List[SourceItem] = []
    for child in data.get("data", {}).get("children", []):
        d = child.get("data", {})
        permalink = d.get("permalink", "")
        out.append(SourceItem(
            title=clean_text(d.get("title", "")),
            url=f"https://www.reddit.com{permalink}" if permalink else d.get("url", ""),
            source=f"r/{d.get('subreddit', '')}",
            channel="sns/reddit",
            published_at=str(d.get("created_utc", "")),
            summary=clean_text(d.get("selftext", ""))[:800],
            author=d.get("author", ""),
            score=float(d.get("score", 0) or 0),
            raw=d,
        ))
    return out
