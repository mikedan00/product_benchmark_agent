from __future__ import annotations
import os
from dataclasses import dataclass
from typing import Dict, List

try:
    import streamlit as st
except Exception:  # pragma: no cover
    st = None


def get_secret(name: str, default: str = "") -> str:
    env_val = os.getenv(name)
    if env_val is not None and env_val != "":
        return env_val
    if st is not None:
        try:
            val = st.secrets.get(name, default)
            return str(val) if val is not None else default
        except Exception:
            return default
    return default


HF_ROUTER_URL = get_secret("HF_ROUTER_URL", "https://router.huggingface.co/v1")
HF_TOKEN = get_secret("HF_TOKEN", "")

HF_MODEL_GLM52 = "zai-org/GLM-5.2"
HF_MODEL_GEMMA_12B = "google/gemma-4-12B-it:deepinfra"
HF_MODEL_GEMMA_26B = "google/gemma-4-26B-A4B-it:deepinfra"
HF_MODEL_GEMMA_3B = "google/gemma-4-3B-it:deepinfra"
HF_MODEL_31B = "google/gemma-4-31B-it:deepinfra"

MODEL_OPTIONS: Dict[str, str] = {
    "GLM-5.2": HF_MODEL_GLM52,
    "Gemma 4 31B DeepInfra": HF_MODEL_31B,
    "Gemma 4 26B A4B DeepInfra": HF_MODEL_GEMMA_26B,
    "Gemma 4 12B DeepInfra": HF_MODEL_GEMMA_12B,
    "Gemma 4 3B DeepInfra": HF_MODEL_GEMMA_3B,
}

DEFAULT_MODEL_LABEL = "Gemma 4 26B A4B DeepInfra"

@dataclass
class AppConfig:
    hf_token: str = HF_TOKEN
    hf_router_url: str = HF_ROUTER_URL
    youtube_api_key: str = get_secret("YOUTUBE_API_KEY", "")
    x_bearer_token: str = get_secret("X_BEARER_TOKEN", "")
    reddit_client_id: str = get_secret("REDDIT_CLIENT_ID", "")
    reddit_client_secret: str = get_secret("REDDIT_CLIENT_SECRET", "")
    reddit_user_agent: str = get_secret("REDDIT_USER_AGENT", "product-benchmark-agent/1.0")
    serpapi_key: str = get_secret("SERPAPI_KEY", "")
    tavily_api_key: str = get_secret("TAVILY_API_KEY", "")
    max_items_per_source: int = int(get_secret("MAX_ITEMS_PER_SOURCE", "10") or 10)


def canonical_queries(product_name: str, company_name: str = "") -> List[str]:
    base = product_name.strip()
    company = company_name.strip()
    terms = [base]
    if company:
        terms.append(f"{company} {base}")
    terms += [
        f"{base} announcement",
        f"{base} launch event",
        f"{base} keynote",
        f"{base} review",
        f"{base} benchmark",
        f"{base} consumer reports",
        f"{base} reddit",
        f"{base} X Twitter",
    ]
    return list(dict.fromkeys([t for t in terms if t]))
