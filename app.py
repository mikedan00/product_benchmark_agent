from __future__ import annotations
import os
from datetime import datetime
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

from config import AppConfig, MODEL_OPTIONS, DEFAULT_MODEL_LABEL
from collectors.pipeline import collect_all
from agents.llm_client import HFRouterClient
from agents.runner import run_agents, synthesize_report
from agents.prompts import AGENT_SPECS
from reports.export import items_to_dataframe, build_markdown_report, build_excel
from utils.text import dedupe_items

st.set_page_config(page_title="Product Benchmark Agent", page_icon="📊", layout="wide")

st.title("📊 제품 발표·리뷰·SNS 벤치마킹 에이전트")
st.caption("제품명을 입력하면 뉴스/RSS/YouTube/Reddit/HN/X/검색 API를 수집하고, 여러 관점의 LLM 에이전트가 벤치마킹 보고서를 생성합니다.")

cfg = AppConfig()

with st.sidebar:
    st.header("LLM 설정")
    model_label = st.selectbox("HF Router 모델", list(MODEL_OPTIONS.keys()), index=list(MODEL_OPTIONS.keys()).index(DEFAULT_MODEL_LABEL))
    model_id = MODEL_OPTIONS[model_label]
    custom_model = st.text_input("직접 모델 ID 입력", value=model_id, help="예: zai-org/GLM-5.2 또는 google/gemma-4-26B-A4B-it:deepinfra")
    hf_token_input = st.text_input("HF_TOKEN", value=cfg.hf_token, type="password")
    router_url = st.text_input("HF_ROUTER_URL", value=cfg.hf_router_url)

    st.header("수집 옵션")
    max_items = st.slider("소스별 최대 수집 개수", 3, 30, cfg.max_items_per_source)
    include_x = st.checkbox("X 최근 검색 사용", value=bool(cfg.x_bearer_token), help="X_BEARER_TOKEN 필요")
    include_optional_search = st.checkbox("Tavily/SerpAPI 웹검색 사용", value=bool(cfg.tavily_api_key or cfg.serpapi_key))
    selected_agents = st.multiselect("분석 에이전트", list(AGENT_SPECS.keys()), default=list(AGENT_SPECS.keys()))

    st.header("선택 API 키 상태")
    st.write({
        "YouTube API": bool(cfg.youtube_api_key),
        "X API": bool(cfg.x_bearer_token),
        "Tavily": bool(cfg.tavily_api_key),
        "SerpAPI": bool(cfg.serpapi_key),
    })

col1, col2 = st.columns([2, 1])
with col1:
    product_name = st.text_input("제품명", placeholder="예: iPhone 17, Galaxy S26, Pixel 11, Vision Pro, Gemini, Apple Intelligence")
with col2:
    company_name = st.text_input("회사명/브랜드 선택 입력", placeholder="예: Apple, Samsung, Google")

manual_urls = st.text_area(
    "추가 참고 URL 선택 입력",
    placeholder="한 줄에 하나씩 입력. 예: 공식 발표 페이지, TechCrunch 기사, YouTube URL 등",
    height=90,
)

run_btn = st.button("수집 및 벤치마킹 보고서 생성", type="primary", disabled=not product_name.strip())

if run_btn:
    cfg.max_items_per_source = max_items
    effective_product = f"{company_name} {product_name}".strip() if company_name else product_name.strip()
    model = custom_model.strip() or model_id

    with st.status("자료 수집 중...", expanded=True) as status:
        st.write("뉴스/RSS, YouTube, Reddit, Hacker News, 선택 검색 API를 병렬 수집합니다.")
        items = collect_all(effective_product, cfg, include_x=include_x, include_optional_search=include_optional_search)
        for url in [u.strip() for u in manual_urls.splitlines() if u.strip()]:
            from models import SourceItem
            items.append(SourceItem(title=f"Manual source: {url}", url=url, source="Manual URL", channel="manual"))
        items = dedupe_items(items)
        status.update(label=f"수집 완료: {len(items)}개 출처", state="complete")

    if not items:
        st.error("수집된 자료가 없습니다. 제품명을 영어로 바꾸거나 Tavily/SerpAPI/YouTube/X API 키를 추가해 보세요.")
        st.stop()

    df = items_to_dataframe(items)
    st.subheader("수집 결과")
    st.dataframe(df[["title", "source", "channel", "published_at", "url", "score"]], use_container_width=True, height=320)

    st.download_button(
        "수집 원천 CSV 다운로드",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{product_name}_sources.csv",
        mime="text/csv",
    )

    client = HFRouterClient(token=hf_token_input, base_url=router_url, model=model)

    with st.status("다중 에이전트 분석 중...", expanded=True) as status:
        st.write(f"사용 모델: {model}")
        try:
            agent_outputs = run_agents(effective_product, items, client, model, selected_agents)
            status.update(label="에이전트 분석 완료", state="complete")
        except Exception as e:
            st.error(str(e))
            st.stop()

    tabs = st.tabs(["최종 보고서", "에이전트별 분석", "출처", "다운로드"])

    with tabs[0]:
        with st.spinner("최종 보고서 통합 생성 중..."):
            try:
                final_report = synthesize_report(effective_product, items, agent_outputs, client, model)
            except Exception as e:
                st.error(str(e))
                st.stop()
        st.markdown(final_report)

    with tabs[1]:
        for k, v in agent_outputs.items():
            with st.expander(k, expanded=False):
                st.markdown(v)

    with tabs[2]:
        for i, it in enumerate(items, start=1):
            st.markdown(f"**[{i}] {it.title}**  \n{it.source} · {it.channel} · {it.published_at or ''}  \n{it.url}  \n{it.summary[:500]}")
            st.divider()

    with tabs[3]:
        md = build_markdown_report(effective_product, model, final_report, agent_outputs, items)
        xlsx = build_excel(items, agent_outputs)
        st.download_button("Markdown 보고서 다운로드", md.encode("utf-8-sig"), file_name=f"{product_name}_benchmark_report.md", mime="text/markdown")
        st.download_button("Excel 근거/에이전트 분석 다운로드", xlsx, file_name=f"{product_name}_benchmark_evidence.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
else:
    st.info("예: `iPhone 17`, `Galaxy S26`, `Pixel 11`, `Apple Intelligence`, `Gemini`, `Vision Pro`처럼 입력하세요.")
    st.markdown(
        """
        ### 기본 수집 채널
        - Google News RSS, TechCrunch, The Verge, Engadget, ZDNet, Apple Newsroom, Google Blog, Samsung Newsroom
        - YouTube RSS 또는 YouTube Data API
        - Reddit 공개 검색, Hacker News Algolia
        - X Recent Search API, Tavily, SerpAPI는 키가 있을 때 사용
        """
    )
