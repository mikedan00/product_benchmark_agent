from __future__ import annotations
from typing import List, Dict, Any, Optional
import requests


class HFRouterClient:
    def __init__(self, token: str, base_url: str = "https://router.huggingface.co/v1", model: str = ""):
        self.token = token
        self.base_url = base_url.rstrip("/")
        self.model = model

    def chat(self, messages: List[Dict[str, str]], model: Optional[str] = None, temperature: float = 0.2, max_tokens: int = 1800) -> str:
        if not self.token:
            raise RuntimeError("HF_TOKEN이 없습니다. .env 또는 Streamlit secrets.toml에 HF_TOKEN을 설정하세요.")
        payload: Dict[str, Any] = {
            "model": model or self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        headers = {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}
        r = requests.post(f"{self.base_url}/chat/completions", headers=headers, json=payload, timeout=180)
        if r.status_code >= 400:
            raise RuntimeError(f"HF Router 오류 {r.status_code}: {r.text[:800]}")
        data = r.json()
        return data["choices"][0]["message"]["content"]
