from __future__ import annotations
from typing import List, Dict
import concurrent.futures as cf
from config import AppConfig
from models import SourceItem
from utils.text import dedupe_items
from collectors.rss_sources import collect_rss
from collectors.youtube import collect_youtube
from collectors.reddit import collect_reddit
from collectors.x_search import collect_x
from collectors.web_search import collect_tavily, collect_serpapi
from collectors.hn import collect_hn


def collect_all(product_name: str, cfg: AppConfig, include_x: bool = True, include_optional_search: bool = True) -> List[SourceItem]:
    limit = cfg.max_items_per_source
    tasks = [
        ("rss", lambda: collect_rss(product_name, limit)),
        ("youtube", lambda: collect_youtube(product_name, cfg.youtube_api_key, limit)),
        ("reddit", lambda: collect_reddit(product_name, limit, cfg.reddit_user_agent)),
        ("hn", lambda: collect_hn(product_name, limit)),
    ]
    if include_x:
        tasks.append(("x", lambda: collect_x(product_name, cfg.x_bearer_token, limit)))
    if include_optional_search:
        tasks += [
            ("tavily", lambda: collect_tavily(product_name, cfg.tavily_api_key, limit)),
            ("serpapi", lambda: collect_serpapi(product_name, cfg.serpapi_key, limit)),
        ]

    items: List[SourceItem] = []
    errors: Dict[str, str] = {}
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for fut in cf.as_completed(futs):
            name = futs[fut]
            try:
                items.extend(fut.result())
            except Exception as e:
                errors[name] = str(e)
    return dedupe_items(items)
