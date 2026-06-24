from __future__ import annotations
from typing import Dict, List
from models import SourceItem
from agents.llm_client import HFRouterClient
from agents.prompts import AGENT_SPECS, agent_prompt, synthesis_prompt


def run_agents(product_name: str, items: List[SourceItem], client: HFRouterClient, model: str, selected_agents: List[str] | None = None) -> Dict[str, str]:
    selected = selected_agents or list(AGENT_SPECS.keys())
    outputs: Dict[str, str] = {}
    for key in selected:
        outputs[key] = client.chat(agent_prompt(key, product_name, items), model=model, temperature=0.2, max_tokens=1800)
    return outputs


def synthesize_report(product_name: str, items: List[SourceItem], agent_outputs: Dict[str, str], client: HFRouterClient, model: str) -> str:
    return client.chat(synthesis_prompt(product_name, agent_outputs, items), model=model, temperature=0.2, max_tokens=3500)
