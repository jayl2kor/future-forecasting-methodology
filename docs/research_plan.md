# AI가 대한민국 고용에 미치는 영향 연구

## 미래학적 시나리오 분석: 공공, 제조업, IT 부문

---

## 1. 연구 배경

2024-2025년을 기점으로 AI Agent가 본격 도입되면서, 단순 자동화를 넘어 의사결정, 문서 작성, 코드 생성 등 지식노동 영역까지 AI의 영향이 확대되고 있다. 한국은 제조업 로봇 밀도 세계 1위, IT 인프라 선진국이라는 특수성이 있어, AI의 고용 영향이 다른 국가와 다른 양상으로 전개될 가능성이 높다.

그러나 AI Agent 도입이 최근에야 본격화되어 직접적인 정량 데이터가 부족하다. 이에 **미래학적 방법론(시나리오 분석)**과 **데이터 사이언스 기법(TF-IDF, Word Cloud, 모델링)**을 결합하여 AI의 고용 영향을 다각도로 분석한다.

## 2. 연구 목적

1. AI가 한국의 **공공, 제조업, IT** 부문 고용에 미치는 영향을 분석한다.
2. 부문별 AI 도입 현황과 고용 구조 변화를 정량적으로 파악한다.
3. 미래학적 시나리오를 구성하여 **가능한 미래(possible futures)**를 제시한다.
4. 정책적 시사점을 도출한다.

## 3. 연구 프레임워크

### 3.1 분석 매트릭스

|                      | 공공 부문 | 민간 - 제조업 | 민간 - IT |
|----------------------|-----------|---------------|-----------|
| AI 도입 현황          |           |               |           |
| 자동화 노출 직무       |           |               |           |
| 고용 영향 시나리오     |           |               |           |
| 정책/전략 대응         |           |               |           |

### 3.2 시나리오 매트릭스

두 축으로 4개 시나리오를 구성하고, 3개 부문에 각각 적용한다.

- **X축**: AI 기술 발전 속도 (점진적 / 급진적)
- **Y축**: 정책 대응 수준 (적극적 / 소극적)

| 시나리오 | 기술 | 정책 | 설명 |
|----------|------|------|------|
| S1 연착륙 | 점진적 | 적극적 | 재교육으로 대부분 흡수 |
| S2 전환 가속 | 급진적 | 적극적 | 빠른 전환, 일부 구조적 마찰 |
| S3 현상 유지 | 점진적 | 소극적 | 큰 변화 없음 |
| S4 충격 | 급진적 | 소극적 | 대량 실업 리스크 |

## 4. 연구 방법론

### 4.1 혼합 방법론 (Mixed Methods)

```
기존 정량 데이터  ──→  현황 기초선(baseline) 확보
       +
텍스트 마이닝     ──→  뉴스/보고서 기반 트렌드 분석 (TF-IDF, Word Cloud)
       +
직무 노출도 모델링 ──→  부문별 AI 대체 가능성 산출
       +
기업 사례 조사    ──→  실제 도입 사례로 내러티브 뒷받침
```

### 4.2 텍스트 분석 (NLP)

**목적**: AI 고용 관련 담론의 구조와 트렌드를 정량적으로 파악

**기법**:
- **TF-IDF (Term Frequency - Inverse Document Frequency)**
  - 부문별(공공/제조/IT) 핵심 키워드 추출
  - 시기별 키워드 변화 추적 (2020~2026)
  - 부문 간 키워드 차이 비교
- **Word Cloud**
  - 부문별 핵심 담론 시각화
  - 시기별 변화 시각화
- **추가 분석 (선택)**
  - 감성 분석(Sentiment Analysis): 긍정/부정 프레이밍
  - 토픽 모델링(LDA): 잠재 주제 구조 파악
  - 네트워크 분석: 키워드 공출현(co-occurrence) 네트워크

### 4.3 직무 노출도 모델링

**목적**: 부문별 직무가 AI에 의해 대체/보완될 가능성을 정량 산출

**방법**:
- 한국표준직업분류(KSCO) 기반 직무 목록 구성
- 각 직무의 과업(task)을 AI 능력과 매핑
- Eloundou et al.(2023)의 GPT 노출도 방법론 차용
- 부문별(공공/제조/IT) 가중 평균 노출도 산출

### 4.4 기업 사례 조사

**목적**: 실제 AI 도입 사례를 통한 정성적 분석

**대상 기업 (후보)**:

| 부문 | 기업/기관 | AI 도입 사례 |
|------|-----------|-------------|
| 공공 | 국세청 | AI 세무 상담, 탈세 탐지 |
| 공공 | 건강보험공단 | AI 심사, 이상 탐지 |
| 공공 | 특허청 | AI 특허 심사 보조 |
| 제조 | 삼성전자 | 스마트팩토리, AI 품질검사 |
| 제조 | 현대자동차 | 자율주행, AI 생산 최적화 |
| 제조 | 포스코 | AI 공정 제어 |
| IT | 네이버 | HyperCLOVA, AI 서비스 |
| IT | 카카오 | AI 기반 서비스 자동화 |
| IT | AI 스타트업 | 코딩 자동화, AI Agent |

**데이터 수집 방법**: 공개 자료 기반 (IR 보고서, 뉴스, 컨퍼런스 발표, DART 사업보고서)

## 5. 데이터 소스

### 5.1 텍스트 데이터 (NLP 분석용)

| 소스 | URL | 설명 | 접근 방식 |
|------|-----|------|-----------|
| 빅카인즈 (BIGKinds) | https://bigkinds.or.kr | 54개 주요 언론사 뉴스 전문 검색 | 무료 가입, Excel 다운로드 (최대 2만건) |
| 네이버 뉴스 | https://news.naver.com | 뉴스 집합체 | Naver Open API |
| KCI | https://kci.go.kr | 한국 학술지 논문 | 초록 다운로드 |
| RISS | https://riss.kr | 학위 논문 | 초록 다운로드 |
| 정책브리핑 | https://korea.kr | 정부 정책 보도자료 | 직접 수집 |

**검색 키워드**:
- `"인공지능" AND ("고용" OR "일자리" OR "채용" OR "실업" OR "자동화")`
- `"AI" AND ("공공부문" OR "제조업" OR "IT산업")`
- `"챗GPT" AND ("업무" OR "대체" OR "활용")`
- `"스마트팩토리" AND ("고용" OR "인력")`

### 5.2 정량 데이터 (통계/모델링용)

| 소스 | URL | 데이터 | 접근 방식 |
|------|-----|--------|-----------|
| KOSIS (통계청) | https://kosis.kr | 산업별/직종별 고용 통계 | REST API (무료) |
| ECOS (한국은행) | https://ecos.bok.or.kr | 산업별 GDP, 노동생산성 | REST API (무료) |
| OpenDART | https://opendart.fss.or.kr | 기업 사업보고서 | REST API (무료) |
| ALIO | https://alio.go.kr | 공공기관 인력/디지털화 현황 | 직접 다운로드 |
| 과기정통부 | https://msit.go.kr | AI 실태조사 | PDF 보고서 |
| SPRi | https://spri.kr | AI 산업 실태조사 | PDF/Excel |
| KEIS (고용정보원) | https://keis.or.kr | 직업별 AI 대체 확률 | Excel (KNOW 포털) |

### 5.3 국제 비교 데이터

| 소스 | URL | 데이터 | 접근 방식 |
|------|-----|--------|-----------|
| OECD.Stat | https://stats.oecd.org | 국가별 고용/자동화 비교 | SDMX API (무료) |
| WEF Future of Jobs | https://weforum.org | 글로벌 기업 설문 기반 전망 | PDF + CSV |
| IFR | https://ifr.org | 로봇 밀도 | 요약 무료, 전체 유료 |
| Stanford HAI AI Index | https://aiindex.stanford.edu | AI 지표 (논문, 투자, 특허) | PDF + 데이터셋 |

## 6. 프로젝트 구조

```
kaist/
├── docs/
│   ├── research_plan.md          # 본 문서
│   └── sources.md                # 데이터 출처 상세 문서
├── data/
│   ├── raw/                      # 수집된 원본 데이터
│   │   ├── bigkinds/             # 빅카인즈 뉴스 데이터
│   │   ├── kosis/                # KOSIS 고용 통계
│   │   ├── ecos/                 # ECOS 경제 통계
│   │   ├── dart/                 # DART 기업 공시
│   │   └── reports/              # PDF 보고서
│   └── processed/                # 전처리된 분석용 데이터
│       ├── corpus_public.csv     # 공공 부문 텍스트 코퍼스
│       ├── corpus_manufacturing.csv  # 제조업 텍스트 코퍼스
│       ├── corpus_it.csv         # IT 부문 텍스트 코퍼스
│       └── employment_stats.csv  # 통합 고용 통계
├── notebooks/
│   ├── 01_data_collection.ipynb      # 데이터 수집
│   ├── 02_text_preprocessing.ipynb   # 텍스트 전처리
│   ├── 03_tfidf_analysis.ipynb       # TF-IDF 분석
│   ├── 04_wordcloud.ipynb            # Word Cloud 시각화
│   ├── 05_job_exposure_model.ipynb   # 직무 AI 노출도 모델링
│   └── 06_scenario_analysis.ipynb    # 시나리오 종합 분석
├── src/
│   ├── collectors/
│   │   ├── bigkinds.py           # 빅카인즈 데이터 수집
│   │   ├── kosis_api.py          # KOSIS API 수집
│   │   ├── ecos_api.py           # ECOS API 수집
│   │   └── dart_api.py           # DART API 수집
│   └── analysis/
│       ├── preprocessor.py       # 한국어 텍스트 전처리
│       ├── tfidf.py              # TF-IDF 분석 모듈
│       ├── wordcloud_gen.py      # Word Cloud 생성
│       └── exposure_model.py     # 직무 노출도 모델
├── outputs/
│   ├── figures/                  # 시각화 결과물
│   └── tables/                   # 분석 결과 테이블
└── requirements.txt
```

## 7. 기술 스택

| 용도 | 라이브러리 |
|------|-----------|
| 데이터 수집 | `requests`, `BeautifulSoup4`, `selenium` |
| 데이터 처리 | `pandas`, `numpy` |
| 한국어 NLP | `konlpy` (Okt/Mecab), `soynlp` |
| TF-IDF | `scikit-learn` (`TfidfVectorizer`) |
| Word Cloud | `wordcloud`, `matplotlib` |
| 시각화 | `matplotlib`, `seaborn`, `plotly` |
| 토픽 모델링 | `gensim` (LDA) |
| 네트워크 분석 | `networkx` |

## 8. 연구 일정 (안)

| 단계 | 내용 | 기간 |
|------|------|------|
| Phase 1 | 데이터 수집 및 전처리 | 2주 |
| Phase 2 | 텍스트 분석 (TF-IDF, Word Cloud) | 1주 |
| Phase 3 | 직무 노출도 모델링 | 1주 |
| Phase 4 | 기업 사례 조사 | 1주 |
| Phase 5 | 시나리오 구성 및 종합 분석 | 1주 |
| Phase 6 | 보고서 작성 | 1주 |

## 9. 기대 산출물

1. **부문별 TF-IDF 분석 결과** — 공공/제조/IT 각 부문의 AI-고용 담론 핵심 키워드
2. **Word Cloud 시각화** — 부문별, 시기별 담론 변화 시각화
3. **직무 AI 노출도 지표** — 부문별 직무 대체/보완 가능성 점수
4. **4개 시나리오 내러티브** — 부문별 미래 고용 전망
5. **정책 제언** — 시나리오별 대응 전략

## 10. 참고 문헌

- Eloundou, T. et al. (2023). "GPTs are GPTs: An Early Look at the Labor Market Impact Potential of Large Language Models." arXiv:2303.10130.
- Frey, C. B. & Osborne, M. A. (2017). "The Future of Employment." Technological Forecasting and Social Change.
- OECD (2023). "OECD Employment Outlook 2023: Artificial Intelligence and the Labour Market."
- 한국고용정보원 (2023). "AI 시대의 직업 변화와 대응."
- 국회미래연구원 (2024). "AI가 일자리에 미치는 영향 분석."
- World Economic Forum (2025). "The Future of Jobs Report 2025."
