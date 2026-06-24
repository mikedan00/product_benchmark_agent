# Product Benchmark Agent

제품명을 입력하면 최신 발표/행사/뉴스/YouTube/Reddit/X/테크 미디어 정보를 수집하고, 여러 관점의 LLM 에이전트가 벤치마킹 보고서를 생성하는 VS Code + Streamlit 프로젝트입니다.

## 1. 주요 기능

- 제품명 기반 최신 자료 수집
  - Google News RSS
  - TechCrunch, The Verge, Engadget, ZDNet
  - Apple Newsroom, Google Blog, Samsung Newsroom
  - YouTube RSS 또는 YouTube Data API
  - Reddit 공개 검색
  - Hacker News Algolia
  - X Recent Search API, Tavily, SerpAPI는 선택 API 키 사용
- 다중 에이전트 분석
  - 발표회/키노트/언팩 분석
  - 제품전략 분석
  - 소비자/리뷰 분석
  - 기술/스펙 분석
  - SNS/커뮤니티 반응 분석
  - 경쟁 벤치마킹 분석
  - 사업/마케팅 영향 분석
- HF Router 기반 LLM 선택
  - GLM-5.2
  - Gemma 4 31B
  - Gemma 4 26B A4B
  - Gemma 4 12B
  - Gemma 4 3B
- 보고서 다운로드
  - Markdown
  - Excel: 수집 근거 + 에이전트 분석
  - CSV: 원천 수집 데이터

## 2. 폴더 구조

```text
product_benchmark_agent/
  app.py
  config.py
  models.py
  requirements.txt
  .env.example
  .streamlit/secrets.toml.example
  collectors/
    pipeline.py
    rss_sources.py
    youtube.py
    reddit.py
    x_search.py
    web_search.py
    hn.py
  agents/
    llm_client.py
    prompts.py
    runner.py
  reports/
    export.py
  utils/
    text.py
```

## 3. VS Code 로컬 실행

### 3-1. 압축 해제 후 폴더 열기

```bash
cd product_benchmark_agent
code .
```

### 3-2. 가상환경 생성

Windows PowerShell 기준:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

PowerShell 실행 정책 오류가 나면:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3-3. 환경변수 설정

`.env.example`을 복사해서 `.env`로 만듭니다.

```powershell
copy .env.example .env
```

`.env`에 Hugging Face 토큰을 입력합니다.

```env
HF_TOKEN=hf_본인토큰
HF_ROUTER_URL=https://router.huggingface.co/v1
```

선택 API 키:

```env
YOUTUBE_API_KEY=
X_BEARER_TOKEN=
TAVILY_API_KEY=
SERPAPI_KEY=
```

API 키가 없어도 일부 RSS/Reddit/Hacker News/YouTube RSS는 동작합니다. 단, X 실시간 검색, 고품질 웹검색, YouTube 상세 검색은 각 API 키가 필요합니다.

### 3-4. 실행

```powershell
streamlit run app.py
```

브라우저가 열리면 제품명을 입력합니다.

예시:

```text
iPhone 17
Galaxy S26
Pixel 11
Apple Intelligence
Gemini
Vision Pro
```

## 4. Streamlit Cloud 배포

### 4-1. GitHub 업로드

```bash
git init
git add .
git commit -m "initial product benchmark agent"
git branch -M main
git remote add origin https://github.com/본인계정/product-benchmark-agent.git
git push -u origin main
```

### 4-2. Streamlit secrets 설정

Streamlit Cloud > App > Settings > Secrets에 아래 내용을 입력합니다.

```toml
HF_TOKEN="hf_본인토큰"
HF_ROUTER_URL="https://router.huggingface.co/v1"

YOUTUBE_API_KEY=""
X_BEARER_TOKEN=""
TAVILY_API_KEY=""
SERPAPI_KEY=""
REDDIT_USER_AGENT="product-benchmark-agent/1.0"
```

## 5. 모델 설정

`config.py`에 기본 모델이 정의되어 있습니다.

```python
HF_MODEL_GLM52 = "zai-org/GLM-5.2"
HF_MODEL_GEMMA_12B = "google/gemma-4-12B-it:deepinfra"
HF_MODEL_GEMMA_26B = "google/gemma-4-26B-A4B-it:deepinfra"
HF_MODEL_GEMMA_3B = "google/gemma-4-3B-it:deepinfra"
HF_MODEL_31B = "google/gemma-4-31B-it:deepinfra"
```

HF Router에서 특정 모델/provider 조합이 열려 있지 않으면 UI의 “직접 모델 ID 입력”에 사용 가능한 모델 ID를 넣으면 됩니다.

## 6. Consumer Reports, X, Reddit 관련 주의

- Consumer Reports는 유료/제한 콘텐츠가 많아 무단 크롤링하지 않도록 설계했습니다. Tavily/SerpAPI 또는 수동 URL 입력을 통해 공개적으로 접근 가능한 요약/검색결과만 근거로 사용하세요.
- X는 공식 Recent Search API Bearer Token이 있어야 동작합니다.
- Reddit은 공개 JSON 검색을 기본 사용합니다. 대량 수집이나 상업 배포 시 공식 API 인증과 이용 약관 확인이 필요합니다.
- YouTube는 API 키가 없으면 RSS fallback을 사용합니다. 정확도와 최신성은 YouTube Data API 키 사용 시 더 좋습니다.

## 7. 권장 개선 방향

- 기사 본문 추출: `trafilatura`를 이용해 URL 본문을 직접 요약하는 `article_fetcher.py` 추가
- 제품별 경쟁군 자동 생성: LLM이 Apple/Google/Samsung/Xiaomi 등 경쟁 모델 후보를 자동 생성
- 정량 스코어링: 가격, 스펙, 리뷰 sentiment, SNS buzz score 계산
- 보고서 DOCX/PPTX 생성: 임원 보고용 형식 자동 변환
- 스케줄링: 매일 특정 제품명에 대해 최신 변경사항 알림

## 8. 문제 해결

### HF Router 400/404 오류

- 모델 ID/provider 조합이 현재 지원되는지 확인하세요.
- GLM-5.2는 provider별 가용성이 바뀔 수 있습니다. UI에서 다른 모델을 선택하거나 직접 모델 ID를 수정하세요.

### 수집 결과가 너무 적음

- 제품명을 영어로 입력하세요.
- 회사명도 함께 넣으세요. 예: `Apple iPhone 17`, `Samsung Galaxy S26`.
- Tavily 또는 SerpAPI 키를 추가하세요.
- 수동 URL 입력란에 공식 발표 페이지나 기사 URL을 넣으세요.

### X 결과가 없음

- `X_BEARER_TOKEN`을 설정해야 합니다.
- 무료/유료 API 플랜 제한에 따라 검색이 실패할 수 있습니다.
