from __future__ import annotations
from datetime import datetime
from io import BytesIO
import pandas as pd
from models import SourceItem


def items_to_dataframe(items: list[SourceItem]) -> pd.DataFrame:
    return pd.DataFrame([x.to_dict() for x in items])


def build_markdown_report(product_name: str, model: str, final_report: str, agent_outputs: dict, items: list[SourceItem]) -> str:
    sources = "\n".join([f"{i+1}. [{it.title}]({it.url}) — {it.source}, {it.published_at}" for i, it in enumerate(items)])
    agents = "\n\n".join([f"## Agent: {k}\n{v}" for k, v in agent_outputs.items()])
    return f"""---
title: "{product_name} Benchmark Report"
model: "{model}"
generated_at: "{datetime.now().isoformat(timespec='seconds')}"
---

{final_report}

# 부록 A. 에이전트별 원문 분석

{agents}

# 부록 B. 수집 출처

{sources}
"""


def build_excel(items: list[SourceItem], agent_outputs: dict) -> bytes:
    bio = BytesIO()
    with pd.ExcelWriter(bio, engine="openpyxl") as writer:
        items_to_dataframe(items).to_excel(writer, index=False, sheet_name="sources")
        pd.DataFrame([{"agent": k, "analysis": v} for k, v in agent_outputs.items()]).to_excel(writer, index=False, sheet_name="agents")
    bio.seek(0)
    return bio.getvalue()
