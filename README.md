# AI가 대한민국 고용에 미치는 영향 연구

미래학적 시나리오 분석: 공공, 제조업, IT 부문

## 개요

AI Agent 시대의 한국 고용 영향을 공공/제조업/IT 세 부문으로 나누어 분석하는 연구 프로젝트. 텍스트 마이닝(TF-IDF, Word Cloud), 직무 AI 노출도 모델링, 기업 사례 조사를 결합한 혼합 방법론을 사용한다.

## 빠른 시작

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # API 키 설정
jupyter notebook notebooks/
```

상세 설정은 [docs/setup.md](docs/setup.md) 참조.

## 프로젝트 구조

```
kaist/
├── docs/
│   ├── research_plan.md      # 연구 계획서
│   ├── methodology.md        # 분석 방법론 상세
│   ├── sources.md            # 데이터 출처 문서
│   └── setup.md              # 환경 설정 가이드
├── data/
│   ├── raw/                  # 원본 데이터 (git 제외)
│   └── processed/            # 전처리된 코퍼스
├── notebooks/
│   ├── 01_data_collection    # 데이터 수집
│   ├── 02_text_preprocessing # 한국어 전처리
│   ├── 03_tfidf_analysis     # TF-IDF 분석
│   └── 04_wordcloud          # Word Cloud 시각화
├── src/
│   ├── collectors/           # 데이터 수집 모듈
│   ├── analysis/             # NLP 분석 모듈
│   └── processors/           # 데이터 처리 파이프라인
├── outputs/
│   ├── figures/              # 시각화 결과
│   └── tables/               # 분석 테이블
└── requirements.txt
```

## 데이터 소스

| 소스 | 용도 | 접근 |
|------|------|------|
| 빅카인즈 | 뉴스 텍스트 (NLP 분석) | 수동 다운로드 |
| 네이버 뉴스 API | 보조 텍스트 | REST API |
| KOSIS | 고용 통계 | REST API |
| ECOS | GDP, 노동생산성 | REST API |
| OpenDART | 기업 AI 공시 | REST API |

## 분석 방법

1. **TF-IDF** — 부문별/시기별 핵심 키워드 추출
2. **Word Cloud** — TF-IDF 가중치 기반 시각화
3. **직무 노출도 모델링** — 부문별 AI 대체 가능성 산출
4. **시나리오 분석** — 4개 미래 시나리오 구성
