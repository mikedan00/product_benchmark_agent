from __future__ import annotations
from typing import List
from models import SourceItem
from utils.text import truncate


def evidence_table(items: List[SourceItem], max_items: int = 60) -> str:
    lines = []
    for i, it in enumerate(items[:max_items], start=1):
        lines.append(
            f"[{i}] title={it.title}\nsource={it.source} | channel={it.channel} | date={it.published_at}\nurl={it.url}\nsummary={truncate(it.summary, 500)}\nscore={it.score}\n"
        )
    return "\n".join(lines)

SYSTEM_BASE = """
당신은 글로벌 제품/서비스 벤치마킹 리서치 팀의 전문 분석 에이전트입니다.
주어진 evidence만 근거로 분석하세요. 근거가 부족하면 부족하다고 명시하세요.
과장, 투자조언, 확정적 예측은 피하고, 출처 번호를 문장 끝에 [1][3]처럼 표시하세요.
한국어로 답하세요.
""".strip()

AGENT_SPECS = {
    "launch_event": "발표회/키노트/개발자행사/언팩 관점: 발표 내용, 메시지, 출시 일정, 가격, 시장 포지셔닝을 정리하세요.",
    "product_strategy": "제품전략 관점: 타깃 고객, 차별화 포인트, 생태계 전략, 경쟁사 대비 전략을 분석하세요.",
    "consumer_review": "소비자/리뷰 관점: 리뷰, 컨슈머리포트류 평가, 장단점, 구매 저항 요인, 사용자 반응을 분석하세요.",
    "tech_spec": "기술/스펙 관점: 하드웨어, 소프트웨어, AI 기능, 성능, 배터리, 보안, 호환성, 기술 리스크를 분석하세요.",
    "sns_signal": "SNS/커뮤니티 관점: Reddit, X, HN 등 실시간 반응의 주요 이슈, 긍정/부정/밈/불만/기대 포인트를 분석하세요.",
    "competitive_benchmark": "경쟁 벤치마킹 관점: Apple, Google, Samsung, 주요 경쟁 제품과 비교하고 벤치마킹 포인트를 도출하세요.",
    "business_impact": "사업/마케팅 관점: 수요, 가격전략, 유통, 브랜드, 광고 메시지, 리스크와 기회를 분석하세요.",
}


def agent_prompt(agent_key: str, product_name: str, items: List[SourceItem]) -> List[dict]:
    role = AGENT_SPECS[agent_key]
    return [
        {"role": "system", "content": SYSTEM_BASE},
        {"role": "user", "content": f"제품명: {product_name}\n역할: {role}\n\nEvidence:\n{evidence_table(items)}\n\n출력 형식:\n## 핵심 요약\n- ...\n## 주요 근거\n- ... [출처번호]\n## 벤치마킹 인사이트\n- ...\n## 리스크/확인 필요\n- ..."},
    ]


def synthesis_prompt(product_name: str, agent_outputs: dict, items: List[SourceItem]) -> List[dict]:
    joined = "\n\n".join([f"# {k}\n{v}" for k, v in agent_outputs.items()])
    return [
        {"role": "system", "content": SYSTEM_BASE + "\n여러 에이전트 분석을 통합해 임원 보고서 수준으로 작성하세요."},
        {"role": "user", "content": f"제품명: {product_name}\n\n에이전트별 분석:\n{joined}\n\nEvidence 목록:\n{evidence_table(items, 80)}\n\n최종 보고서 형식:\n# {product_name} 벤치마킹 보고서\n## 1. Executive Summary\n## 2. 최신 발표/행사/출시 정보\n## 3. 제품·기술 핵심 변화\n## 4. 소비자/리뷰/커뮤니티 반응\n## 5. 경쟁사 벤치마킹 비교표\n## 6. 사업·마케팅 시사점\n## 7. 우리 제품/서비스에 적용할 액션 아이템\n## 8. 리스크와 추가 조사 필요 항목\n## 9. 참고 출처 목록\n\n표와 bullet을 적절히 사용하세요. 출처 번호를 유지하세요."},
    ]
