from __future__ import annotations
from typing import List
import requests
from models import SourceItem
from utils.text import clean_text


def collect_x(product_name: str, bearer_token: str = "", limit: int = 10) -> List[SourceItem]:
    if not bearer_token:
        return []
    endpoint = "https://api.twitter.com/2/tweets/search/recent"
    params = {
        "query": f'"{product_name}" lang:en -is:retweet',
        "max_results": max(10, min(limit, 100)),
        "tweet.fields": "created_at,author_id,public_metrics,lang",
    }
    headers = {"Authorization": f"Bearer {bearer_token}"}
    try:
        r = requests.get(endpoint, headers=headers, params=params, timeout=20)
        r.raise_for_status()
        data = r.json()
    except Exception:
        return []
    out: List[SourceItem] = []
    for t in data.get("data", [])[:limit]:
        metrics = t.get("public_metrics", {})
        score = sum(float(metrics.get(k, 0) or 0) for k in ["retweet_count", "reply_count", "like_count", "quote_count"])
        tid = t.get("id", "")
        out.append(SourceItem(
            title=clean_text(t.get("text", ""))[:120],
            url=f"https://x.com/i/web/status/{tid}",
            source="X Recent Search",
            channel="sns/x",
            published_at=t.get("created_at", ""),
            summary=clean_text(t.get("text", ""))[:500],
            author=t.get("author_id", ""),
            score=score,
            raw=t,
        ))
    return out
