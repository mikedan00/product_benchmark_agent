from __future__ import annotations
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from typing import Optional, Dict, Any


@dataclass
class SourceItem:
    title: str
    url: str
    source: str
    channel: str
    published_at: Optional[str] = None
    summary: str = ""
    author: str = ""
    score: float = 0.0
    raw: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
