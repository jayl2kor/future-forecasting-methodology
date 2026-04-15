"""Generate the full 6-year research report as PDF via HTML rendering (v2)."""

import base64
from pathlib import Path


def img_to_base64(filepath: Path) -> str:
    data = filepath.read_bytes()
    b64 = base64.b64encode(data).decode()
    return f"data:image/png;base64,{b64}"


def generate_report_html(figures_dir: Path, tables_dir: Path) -> str:
    def img(name: str, width: str = "100%") -> str:
        p = figures_dir / name
        if p.exists():
            return f'<img src="{img_to_base64(p)}" style="width:{width}; max-width:100%;">'
        return f'<p style="color:red;">[이미지 없음: {name}]</p>'

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<style>
@page {{ size: A4; margin: 2cm 2.5cm;
    @bottom-center {{ content: counter(page); font-size: 9pt; color: #888; }}
}}
body {{ font-family: 'AppleGothic','Nanum Gothic',sans-serif; font-size: 10.5pt; line-height: 1.7; color: #222; }}
h1 {{ font-size: 22pt; color: #1a1a2e; border-bottom: 3px solid #1a1a2e; padding-bottom: 8px; margin-top: 40px; page-break-before: always; }}
h1:first-of-type {{ page-break-before: avoid; }}
h2 {{ font-size: 15pt; color: #16213e; border-left: 4px solid #e94560; padding-left: 10px; margin-top: 30px; }}
h3 {{ font-size: 12pt; color: #0f3460; margin-top: 20px; }}
.cover {{ text-align: center; padding-top: 100px; page-break-after: always; }}
.cover h1 {{ font-size: 28pt; border: none; color: #1a1a2e; margin-bottom: 10px; page-break-before: avoid; }}
.cover .subtitle {{ font-size: 16pt; color: #555; margin-bottom: 60px; }}
.cover .meta {{ font-size: 11pt; color: #777; line-height: 2; }}
table {{ border-collapse: collapse; width: 100%; margin: 15px 0; font-size: 9.5pt; }}
th, td {{ border: 1px solid #ddd; padding: 8px 10px; text-align: left; }}
th {{ background: #1a1a2e; color: white; font-weight: bold; }}
tr:nth-child(even) {{ background: #f8f8f8; }}
.figure {{ text-align: center; margin: 20px 0; page-break-inside: avoid; }}
.figure img {{ border: 1px solid #eee; border-radius: 4px; }}
.figure .caption {{ font-size: 9pt; color: #666; margin-top: 6px; font-style: italic; }}
.highlight {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px 15px; margin: 15px 0; font-size: 10pt; }}
.toc {{ page-break-after: always; }}
.toc h2 {{ border: none; text-align: center; font-size: 18pt; }}
.toc ul {{ list-style: none; padding: 0; font-size: 12pt; line-height: 2.2; }}
.toc li {{ border-bottom: 1px dotted #ccc; }}
.scenario-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 15px 0; }}
.scenario-box {{ border: 2px solid #ddd; border-radius: 8px; padding: 12px; font-size: 9.5pt; }}
.scenario-box.s1 {{ border-color: #28a745; background: #f0fff0; }}
.scenario-box.s2 {{ border-color: #ffc107; background: #fffff0; }}
.scenario-box.s3 {{ border-color: #6c757d; background: #f8f8f8; }}
.scenario-box.s4 {{ border-color: #dc3545; background: #fff5f5; }}
.scenario-box h4 {{ margin: 0 0 6px 0; font-size: 11pt; }}
</style>
</head>
<body>

<!-- 표지 -->
<div class="cover">
    <h1>AI가 대한민국 고용에 미치는 영향</h1>
    <div class="subtitle">미래학적 시나리오 분석: 공공, 제조업, IT 부문</div>
    <br><br>
    <div class="meta">
        연구 방법론: 텍스트 마이닝 (TF-IDF) + 미래학 기법 (6종)<br>
        분석 데이터: 빅카인즈 뉴스 85,661건 (2020.01 ~ 2026.04, 6년)<br>
        분석 부문: 공공 (25,033건) · 제조업 (27,118건) · IT (33,510건)<br>
        분석 시기: 4개 Phase (AI 이전 → 생성형 AI → AI 도입 → AI Agent)<br>
        <br>2026년 4월
    </div>
</div>

<!-- 목차 -->
<div class="toc">
    <h2>목차</h2>
    <ul>
        <li>1. 연구 개요</li>
        <li>2. 연구 방법론</li>
        <li>3. Phase별 텍스트 분석</li>
        <li>&nbsp;&nbsp;&nbsp;3.1 Phase별 TF-IDF 키워드 변화</li>
        <li>&nbsp;&nbsp;&nbsp;3.2 Phase × 부문 Word Cloud</li>
        <li>&nbsp;&nbsp;&nbsp;3.3 키워드 생애주기 (6년 시계열)</li>
        <li>&nbsp;&nbsp;&nbsp;3.4 Phase 전환 변곡점 분석</li>
        <li>&nbsp;&nbsp;&nbsp;3.5 감성 분석</li>
        <li>4. 미래학 분석</li>
        <li>&nbsp;&nbsp;&nbsp;4.1 Emerging Issues / 약한 신호</li>
        <li>&nbsp;&nbsp;&nbsp;4.2 Futures Wheel</li>
        <li>&nbsp;&nbsp;&nbsp;4.3 Cross-Impact Matrix</li>
        <li>&nbsp;&nbsp;&nbsp;4.4 Causal Layered Analysis</li>
        <li>5. 시나리오 분석</li>
        <li>6. 결론 및 정책 제언</li>
        <li>참고 문헌</li>
    </ul>
</div>

<!-- 1. 연구 개요 -->
<h1>1. 연구 개요</h1>
<h2>1.1 연구 배경</h2>
<p>2024-2025년을 기점으로 AI Agent가 본격 도입되면서, 단순 자동화를 넘어 의사결정, 문서 작성, 코드 생성 등 지식노동 영역까지 AI의 영향이 확대되고 있다. 한국은 제조업 로봇 밀도 세계 1위, IT 인프라 선진국이라는 특수성이 있어, AI의 고용 영향이 다른 국가와 다른 양상으로 전개될 가능성이 높다.</p>
<p>본 연구는 <b>6년간(2020~2026)</b>의 뉴스 담론을 4개 Phase로 구분하여, AI 기술의 변곡점마다 고용 담론이 어떻게 전환되었는지를 추적하고, 미래학적 기법을 통해 향후 전망을 제시한다.</p>

<h2>1.2 분석 대상</h2>
<table>
    <tr><th>부문</th><th>기사 수</th><th>특성</th></tr>
    <tr><td>공공</td><td>25,033건</td><td>정책 중심, 제도적 관성, 공무원 신분보장</td></tr>
    <tr><td>제조업</td><td>27,118건</td><td>자동화 선도, 로봇 밀도 세계 1위, 스마트팩토리</td></tr>
    <tr><td>IT</td><td>33,510건</td><td>AI 생산·소비 동시 부문, 채용 시장 가장 민감</td></tr>
    <tr><td><b>합계</b></td><td><b>85,661건</b></td><td></td></tr>
</table>

<h2>1.3 시기 구분 (4 Phases)</h2>
<table>
    <tr><th>Phase</th><th>기간</th><th>변곡점</th><th>기사 수</th></tr>
    <tr><td><b>Phase 1: AI 이전</b></td><td>2020.01 ~ 2022.10</td><td>코로나 팬데믹, 디지털 뉴딜</td><td>27,216</td></tr>
    <tr><td><b>Phase 2: 생성형 AI 등장</b></td><td>2022.11 ~ 2023.12</td><td>ChatGPT 출시(2022.11), GPT-4(2023.03)</td><td>11,801</td></tr>
    <tr><td><b>Phase 3: AI 도입 초기</b></td><td>2024.01 ~ 2025.06</td><td>Copilot, Gemini 등 실무 도구 확산</td><td>22,147</td></tr>
    <tr><td><b>Phase 4: AI Agent 시대</b></td><td>2025.07 ~ 2026.04</td><td>AI Agent 본격 도입, 자율 업무 수행</td><td>24,497</td></tr>
</table>

<!-- 2. 연구 방법론 -->
<h1>2. 연구 방법론</h1>
<h2>2.1 분석 기법</h2>
<table>
    <tr><th>분류</th><th>기법</th><th>목적</th></tr>
    <tr><td rowspan="4">데이터 사이언스</td><td>TF-IDF</td><td>Phase별/부문별 핵심 키워드 추출</td></tr>
    <tr><td>Word Cloud</td><td>담론 구조 시각화</td></tr>
    <tr><td>키워드 생애주기</td><td>6년 시계열 키워드 추이 추적</td></tr>
    <tr><td>감성 분석</td><td>긍정/부정 프레이밍 변화 추적</td></tr>
    <tr><td rowspan="4">미래학</td><td>Emerging Issues Analysis</td><td>약한 신호(weak signal) 탐지</td></tr>
    <tr><td>Futures Wheel</td><td>AI 도입의 파급 효과 매핑</td></tr>
    <tr><td>Cross-Impact Matrix</td><td>주요 동인 간 상호 영향 분석</td></tr>
    <tr><td>Causal Layered Analysis</td><td>표면~심층 4계층 구조 분석</td></tr>
</table>

<h2>2.2 데이터 및 전처리</h2>
<table>
    <tr><th>항목</th><th>수치</th></tr>
    <tr><td>데이터 소스</td><td>빅카인즈(BIGKinds) — 54개 주요 언론사</td></tr>
    <tr><td>전체 문서 수</td><td>85,661건</td></tr>
    <tr><td>추출된 토큰 수</td><td>2,430,646개</td></tr>
    <tr><td>고유 어휘 수</td><td>39,055개</td></tr>
    <tr><td>형태소 분석기</td><td>KoNLPy Okt</td></tr>
    <tr><td>TF-IDF 파라미터</td><td>max_features=800, min_df=10, max_df=0.85, ngram=(1,2)</td></tr>
</table>

<!-- 3. Phase별 텍스트 분석 -->
<h1>3. Phase별 텍스트 분석</h1>

<h2>3.1 Phase별 TF-IDF 키워드 변화</h2>
<p>4개 Phase에 걸친 핵심 키워드의 변화를 추적하였다.</p>

<table>
    <tr><th>순위</th><th>Phase 1: AI 이전</th><th>Phase 2: 생성형 AI</th><th>Phase 3: AI 도입</th><th>Phase 4: AI Agent</th></tr>
    <tr><td>1</td><td><b>코로나</b></td><td>투자</td><td><b>반도체</b></td><td><b>전환</b></td></tr>
    <tr><td>2</td><td>디지털</td><td>디지털</td><td>투자</td><td>정부</td></tr>
    <tr><td>3</td><td>채용</td><td>미래</td><td>혁신</td><td>혁신</td></tr>
    <tr><td>4</td><td>정부</td><td><b>반도체</b></td><td>미래</td><td>투자</td></tr>
    <tr><td>5</td><td>일자리</td><td><b>인재</b></td><td>정부</td><td>미래</td></tr>
</table>

<div class="highlight">
<b>핵심 발견 — 키워드 전환 흐름:</b><br>
• Phase 1: <b>"코로나"</b>와 <b>"디지털 뉴딜"</b>이 지배 — 팬데믹이 디지털 전환의 촉매<br>
• Phase 2: <b>"반도체"</b>와 <b>"인재"</b> 급부상 — ChatGPT 충격 후 AI 인프라와 인력 확보 경쟁<br>
• Phase 3: <b>"반도체"</b> 정점, <b>"혁신"</b> 부상 — 실제 기업 도입과 투자 본격화<br>
• Phase 4: <b>"전환"</b> 1위 등극 — AI가 산업 구조 자체를 바꾸는 단계로 진입
</div>

<div class="figure">
    {img("tfidf_phase_comparison.png", "95%")}
    <div class="caption">그림 1. Phase별 TF-IDF 키워드 변화 히트맵 (2020~2026, 상위 30개 특징어)</div>
</div>

<div class="figure">
    {img("tfidf_phase_sector_heatmap.png", "95%")}
    <div class="caption">그림 2. Phase × 부문별 TF-IDF 히트맵 (12개 조합, 상위 25개 특징어)</div>
</div>

<h2>3.2 Phase × 부문 Word Cloud</h2>
<p>4개 Phase × 3개 부문 = 12개 조합의 Word Cloud를 통해 담론의 시각적 변화를 추적하였다. 가로축은 부문(공공/제조/IT), 세로축은 Phase(시간순)이다.</p>

<div class="figure">
    {img("wordcloud_phase_sector_grid.png", "95%")}
    <div class="caption">그림 3. Phase × 부문별 Word Cloud 그리드 (2020~2026). 시간의 흐름에 따른 각 부문의 담론 변화를 한눈에 파악.</div>
</div>

<div class="highlight">
<b>Word Cloud 핵심 관찰:</b><br>
• 공공 Phase 1: "코로나", "광주", "뉴딜" → Phase 4: "전환", "행정", "청년" — 위기 대응에서 구조 전환으로<br>
• 제조 Phase 1: "스마트", "코로나" → Phase 4: "로봇", "반도체", "투자" — 개념에서 실투자로<br>
• IT Phase 1: "채용", "소프트웨어" → Phase 4: "현지", "시간", "인재" — 국내 채용에서 글로벌 인재 경쟁으로
</div>

<h2>3.3 키워드 생애주기 (6년 시계열)</h2>
<p>주요 키워드의 월별 TF-IDF 추이를 6년 시계열로 추적하였다. 빨간 점선은 Phase 전환 시점(ChatGPT 등장, AI 도입 본격화, AI Agent 시대)을 나타낸다.</p>

<div class="figure">
    {img("keyword_lifecycle.png", "95%")}
    <div class="caption">그림 4. 키워드 생애주기 — 고용 키워드(상단)와 기술 키워드(하단)의 6년 월별 추이. 빨간 점선 = Phase 전환점.</div>
</div>

<div class="highlight">
<b>생애주기 핵심 발견:</b><br>
• <b>"채용"</b>: Phase 1에서 높은 변동 → Phase 3~4에서 안정적 하락 추세 — AI에 의한 채용 방식 변화 반영<br>
• <b>"로봇"</b>: Phase 3 후반~Phase 4에서 급등 — 휴머노이드 로봇(아틀라스 등) 화제<br>
• <b>"디지털"</b>: Phase 1~2 정점 → Phase 3~4 하락 — "디지털 전환"이 당연한 전제가 되면서 명시적 언급 감소<br>
• <b>"자동화"</b>: 전 기간 낮은 수준 유지 — 아직 직접적 "자동화" 담론보다 우회적 표현이 많음
</div>

<h2>3.4 Phase 전환 변곡점 분석</h2>
<p>각 Phase 전환 시점에서 TF-IDF가 급등하거나 급락한 키워드를 자동 탐지하였다. 이는 담론의 <b>구조적 전환</b>을 보여준다.</p>

<div class="figure">
    {img("phase_inflection_points.png", "95%")}
    <div class="caption">그림 5. Phase 전환 시 키워드 변곡점 (급등=초록, 급락=빨강)</div>
</div>

<table>
    <tr><th>전환</th><th>급등 키워드</th><th>급락 키워드</th><th>해석</th></tr>
    <tr><td>P1→P2<br>(ChatGPT 등장)</td><td>생성형, 현지, 반도체</td><td><b>코로나</b>, 뉴딜, 스마트</td>
        <td>코로나 담론 종료, AI·반도체 담론 시작</td></tr>
    <tr><td>P2→P3<br>(AI 도입 본격화)</td><td>트럼프, 후보, 대선</td><td>스타트업, 디지털</td>
        <td>정치 이슈 유입, "디지털"이 당연한 전제로 전환</td></tr>
    <tr><td>P3→P4<br>(AI Agent 시대)</td><td><b>전환</b>, 현장</td><td>반도체, 대선, 디지털</td>
        <td>"전환" 담론 부상 — AI가 구조 변화 단계에 진입</td></tr>
</table>

<h2>3.5 감성 분석</h2>
<p>AI-고용 담론의 긍정/부정 프레이밍을 키워드 기반 감성 분석으로 추적하였다. 감성 점수는 +1(완전 긍정)에서 -1(완전 부정) 사이 값이다.</p>

<div class="figure">
    {img("sentiment_trend.png", "95%")}
    <div class="caption">그림 6. AI-고용 담론 감성 추이 (2020~2026, 부문별). 초록=긍정 영역, 빨강=부정 영역.</div>
</div>

<table>
    <tr><th>Phase</th><th>공공</th><th>제조업</th><th>IT</th><th>해석</th></tr>
    <tr><td>Phase 1</td><td>+0.247</td><td>+0.346</td><td>+0.231</td><td>전반적 긍정 — "디지털 뉴딜" 기대감</td></tr>
    <tr><td>Phase 2</td><td>+0.284</td><td>+0.321</td><td>+0.227</td><td>생성형 AI 등장에도 아직 긍정 유지</td></tr>
    <tr><td>Phase 3</td><td>+0.251</td><td>+0.277</td><td><b>+0.184</b></td><td>IT 부문 긍정도 하락 시작</td></tr>
    <tr><td>Phase 4</td><td>+0.226</td><td>+0.311</td><td><b>+0.140</b></td><td><b>IT 부문 감성 급락</b></td></tr>
</table>

<div class="highlight">
<b>감성 분석 핵심 발견:</b><br>
• <b>IT 부문의 감성이 지속적으로 하락</b> (Phase 1: +0.231 → Phase 4: +0.140) — AI Agent 시대에 접어들면서 고용 불안 심화<br>
• <b>제조업은 상대적으로 안정적</b> — 이미 자동화에 익숙한 부문이라 충격이 덜함<br>
• <b>공공 부문도 점진적 하락</b> — 디지털 전환 가속에 따른 우려 증가<br>
• 전 부문에서 긍정이 우세하지만, <b>시간이 지날수록 긍정도가 감소하는 추세</b>
</div>

<!-- 4. 미래학 분석 -->
<h1>4. 미래학 분석</h1>

<h2>4.1 Emerging Issues / 약한 신호 탐지</h2>
<p>6년간 데이터에서 최근 3개월간 급부상한 키워드를 탐지하여 미래 변화의 조짐을 포착하였다.</p>

<div class="figure">
    {img("emerging_issues_weak_signals.png", "90%")}
    <div class="caption">그림 7. Emerging Issues 버블 차트 (X=성장률, Y=최근 빈도, 크기=약한 신호 점수)</div>
</div>

<div class="figure">
    {img("emerging_issues_by_sector.png", "95%")}
    <div class="caption">그림 8. 부문별 Emerging Issues Top 10</div>
</div>

<table>
    <tr><th>부문</th><th>주요 약한 신호</th><th>해석</th></tr>
    <tr><td>공공</td><td>행정 통합, 지방선거</td><td>AI 기반 행정 통합 논의, 선거와 AI 정책 연계</td></tr>
    <tr><td>제조업</td><td>새만금, 캐나다</td><td>국가 산업단지 AI 전환, 글로벌 공급망 재편</td></tr>
    <tr><td>IT</td><td>휴머노이드 로봇</td><td>소프트웨어를 넘어 물리적 AI로 관심 확장</td></tr>
</table>

<h2>4.2 Futures Wheel (미래 바퀴)</h2>
<p>Jerome Glenn(1971)의 Futures Wheel 기법으로 각 부문 AI 도입의 1차→2차 파급 효과를 구조화하였다.</p>

<div class="figure">
    {img("futures_wheel_public.png", "80%")}
    <div class="caption">그림 9. 공공부문 Futures Wheel</div>
</div>
<div class="figure">
    {img("futures_wheel_manufacturing.png", "80%")}
    <div class="caption">그림 10. 제조업 Futures Wheel</div>
</div>
<div class="figure">
    {img("futures_wheel_it.png", "80%")}
    <div class="caption">그림 11. IT부문 Futures Wheel</div>
</div>

<h2>4.3 Cross-Impact Matrix (교차영향분석)</h2>
<p>8개 주요 동인 간 상호 영향을 -2(강한 억제)~+2(강한 촉진) 스케일로 평가하였다.</p>

<div class="figure">
    {img("cross_impact_matrix.png", "95%")}
    <div class="caption">그림 12. 교차영향분석 — 매트릭스, 영향력, 민감도, 동인 유형</div>
</div>

<table>
    <tr><th>유형</th><th>동인</th><th>정책 함의</th></tr>
    <tr><td><b>핵심 동인</b></td><td>AI 기술 발전, 기업 AI 투자</td><td>가장 레버리지 큰 변수, 집중 모니터링</td></tr>
    <tr><td><b>능동 동인</b></td><td>글로벌 경쟁</td><td>외부 변수, 적응 전략 필요</td></tr>
    <tr><td><b>수동 동인</b></td><td>교육/재훈련</td><td><b>정책 최우선순위</b> — 모든 변화의 영향 수렴점</td></tr>
</table>

<h2>4.4 Causal Layered Analysis (인과 계층 분석)</h2>
<p>Sohail Inayatullah의 CLA로 4개 층위(리터니→시스템→세계관→신화)를 분석하였다.</p>

<div class="figure">
    {img("cla_analysis.png", "95%")}
    <div class="caption">그림 13. 인과 계층 분석 — 3개 부문의 표면~심층 구조</div>
</div>

<!-- 5. 시나리오 분석 -->
<h1>5. 시나리오 분석</h1>

<h2>5.1 시나리오 매트릭스</h2>
<div class="scenario-grid">
    <div class="scenario-box s1">
        <h4>S1. 연착륙 (점진적 기술 + 적극적 정책)</h4>
        <p>재교육으로 대부분 흡수. 감성 분석 Phase 1~2 수준 유지. 공공 행정 효율화, 제조 점진적 스마트화, IT 생산성 향상으로 시장 확대.</p>
    </div>
    <div class="scenario-box s2">
        <h4>S2. 전환 가속 (급진적 기술 + 적극적 정책)</h4>
        <p>빠른 직무 전환과 신규 일자리 동시 창출. Phase 4의 "전환" 담론 부상이 이 시나리오의 전조. 일부 구조적 마찰 발생.</p>
    </div>
    <div class="scenario-box s3">
        <h4>S3. 현상 유지 (점진적 기술 + 소극적 정책)</h4>
        <p>큰 변화 없으나 글로벌 경쟁력 약화. Cross-Impact에서 "글로벌 경쟁" 능동 동인이 외부 압력으로 작용.</p>
    </div>
    <div class="scenario-box s4">
        <h4>S4. 충격 (급진적 기술 + 소극적 정책)</h4>
        <p>대량 실업 리스크. IT 부문 감성 하락 추세(+0.231→+0.140)가 이 시나리오 방향을 시사. 교육/재훈련 미비 시 현실화 가능성 높음.</p>
    </div>
</div>

<h2>5.2 6년 데이터가 시사하는 시나리오 방향</h2>
<div class="highlight">
<b>데이터 기반 시나리오 평가:</b><br>
• <b>감성 하락 추세</b>(특히 IT: +0.231→+0.140)는 S4(충격) 시나리오 방향을 시사<br>
• <b>"전환" 키워드 급등</b>(Phase 4 1위)은 S2(전환 가속) 시나리오의 전조<br>
• <b>"코로나→디지털→반도체→전환"</b>의 키워드 전환은 담론이 점점 구체화되고 있음을 의미<br>
• <b>교육/재훈련이 수동 동인</b>으로 확인 — 정책 대응 수준이 S1/S2와 S3/S4를 가르는 핵심 분기점<br>
<br>
현재 데이터는 <b>S2(전환 가속)와 S4(충격) 사이</b>에서 정책 대응에 따라 갈림길에 있음을 보여준다.
</div>

<h2>5.3 시나리오 지형도: 각 부문의 현재 위치</h2>
<p>4개 시나리오 공간에서 각 부문이 현재 어디에 위치하고, 어느 방향으로 이동 중인지를 매핑하였다.</p>

<div class="figure">
    {img("scenario_landscape.png", "75%")}
    <div class="caption">그림 14. 시나리오 지형도 — 공공(S1 방향), 제조업(S2 방향), IT(S4 방향 경고). 점선 화살표는 데이터 기반 이동 추세.</div>
</div>

<div class="highlight">
<b>부문별 현재 위치 해석:</b><br>
• <b>공공</b>: S1(연착륙) 영역 — 기술 변화 느리고 정책 대응 비교적 적극적<br>
• <b>제조업</b>: S1~S2 경계 — 기술 발전 빠르지만 정부 지원(스마트팩토리 등)이 완충<br>
• <b>IT</b>: S4(충격) 방향으로 이동 중 — 기술 변화 가장 빠른데 정책 대응은 부족. <b>감성 하락 추세가 이를 뒷받침</b>
</div>

<!-- 5.4 부문별 미래 전망 -->
<h2>5.4 부문별 미래 전망 (2026~2035)</h2>
<p>6년간의 담론 분석, 감성 추이, 변곡점 패턴, 미래학 기법 결과를 종합하여 각 부문의 10년 미래를 전망하였다.</p>

<div class="figure">
    {img("future_roadmap.png", "95%")}
    <div class="caption">그림 15. 부문별 미래 로드맵 (2026~2035). 각 부문의 3단계 전환 경로와 리스크/기회 요인.</div>
</div>

<h3>공공 부문: 디지털 행정 → 구조 재편 → AI 거버넌스</h3>
<table>
    <tr><th>시기</th><th>전망</th><th>고용 영향</th></tr>
    <tr><td>2026~2028<br>디지털 행정 확산</td><td>AI 민원 자동 응대 보편화, 공무원 AI 리터러시 필수화</td><td>직접 감축 적으나 업무 재배치 시작</td></tr>
    <tr><td>2028~2031<br>행정 구조 재편</td><td>단순 행정직 30~40% 감축/전환, AI 정책 시뮬레이션 도입</td><td>공무원 역할: 집행자 → 감독자/설계자</td></tr>
    <tr><td>2031~2035<br>AI 거버넌스 성숙</td><td>AI 의사결정 투명성 제도 정착, 시민 참여형 AI 거버넌스</td><td>새로운 공공 AI 전문직 창출</td></tr>
</table>
<p><b>핵심 리스크:</b> AI 편향에 의한 행정 불공정, 디지털 소외 고착화<br>
<b>핵심 기회:</b> 맞춤형 복지, 선제적 정책 대응, 행정 효율 혁신</p>

<h3>제조업 (민간): 스마트팩토리 → 무인화 → 제조 서비스화</h3>
<table>
    <tr><th>시기</th><th>전망</th><th>고용 영향</th></tr>
    <tr><td>2026~2028<br>스마트팩토리 고도화</td><td>대기업 완전 자동화 확대, AI 예측 정비 표준화</td><td>중소기업 스마트화 격차 심화</td></tr>
    <tr><td>2028~2031<br>무인화·자율 공장</td><td>생산직 40~50% 전환/감축, 로봇-AI 융합 엔지니어 폭증</td><td>가장 큰 고용 충격 구간</td></tr>
    <tr><td>2031~2035<br>제조 서비스화</td><td>MaaS(제조 서비스) 정착, 인간-로봇 협업 표준화</td><td>탄소중립·순환경제와 AI 융합</td></tr>
</table>
<p><b>핵심 리스크:</b> 대-중소기업 격차 극대화, 지역 경제 공동화<br>
<b>핵심 기회:</b> 글로벌 제조 경쟁력 강화, 에너지 효율 혁명</p>

<h3>IT (민간): AI 네이티브 → 직군 재편 → AI 생태계 성숙</h3>
<table>
    <tr><th>시기</th><th>전망</th><th>고용 영향</th></tr>
    <tr><td>2026~2028<br>AI 네이티브 전환</td><td>AI 코딩 도구로 생산성 3~5배, 주니어 개발자 수요 급감</td><td>가장 빠르고 직접적 충격</td></tr>
    <tr><td>2028~2031<br>직군 재편</td><td>기존 개발자 50% 역할 전환, AI 윤리·감사 직군 성장</td><td>코딩 교육 → AI 활용 교육 전면 개편</td></tr>
    <tr><td>2031~2035<br>AI 생태계 성숙</td><td>AI가 AI를 개발하는 자기순환, 인간 역할: 창의·윤리·감성</td><td>IT와 비IT 경계 소멸, 새 산업 폭발</td></tr>
</table>
<p><b>핵심 리스크:</b> 개발자 대량 실업, 기술 양극화, 플랫폼 독점 심화<br>
<b>핵심 기회:</b> 1인 창업 폭발, 비개발자의 소프트웨어 창작, 완전히 새로운 산업 창출</p>

<h2>5.5 시나리오별 고용 변화 전망</h2>
<p>3개 시나리오(S1 연착륙, S2 전환 가속, S4 충격)에 대해 부문별 고용 변화율을 추정하였다. 2026년을 기준(0%)으로, 10년간의 변화를 전망한다.</p>

<div class="figure">
    {img("employment_projection.png", "95%")}
    <div class="caption">그림 16. 시나리오별 부문 고용 변화 전망 (2026~2035). S1은 완만한 조정, S2는 V자 회복, S4는 장기 하락.</div>
</div>

<div class="highlight">
<b>고용 전망 핵심:</b><br>
• <b>IT 부문</b>: 모든 시나리오에서 초기(2026~2030) 충격이 가장 크지만, S1·S2에서는 2031년 이후 <b>반등</b> — 새 직군 창출로 회복<br>
• <b>제조업</b>: S4에서 최대 -45% 감축 전망. S2에서도 -30%까지 하락 후 -15%로 회복<br>
• <b>공공</b>: 세 부문 중 가장 완만. S1에서 최대 -8%, S4에서도 -35% 수준<br>
• <b>핵심 분기점</b>: 2028~2031년이 "골든 타임" — 이 시기의 정책 대응이 S2와 S4를 가른다
</div>

<h2>5.6 부문별 AI 고용 영향 비교</h2>

<div class="figure">
    {img("sector_impact_radar.png", "60%")}
    <div class="caption">그림 17. 부문별 AI 고용 영향 레이더 차트 (10점 만점). IT가 거의 모든 차원에서 최고 영향.</div>
</div>

<table>
    <tr><th>차원</th><th>공공</th><th>제조업</th><th>IT</th><th>해석</th></tr>
    <tr><td>AI 대체 위험도</td><td>5</td><td>8</td><td><b>9</b></td><td>IT가 가장 높음 — AI가 코딩/테스트를 직접 수행</td></tr>
    <tr><td>신규 일자리 창출</td><td>4</td><td>5</td><td><b>8</b></td><td>IT에서 AI 윤리, 프롬프트 엔지니어 등 새 직군</td></tr>
    <tr><td>재교육 긴급성</td><td>7</td><td>8</td><td><b>9</b></td><td>모든 부문에서 높지만 IT가 가장 시급</td></tr>
    <tr><td>정책 대응 속도</td><td>3</td><td>5</td><td>4</td><td>전 부문 미흡 — 기술 변화 대비 정책이 뒤처짐</td></tr>
    <tr><td>사회적 수용도</td><td>4</td><td>6</td><td>5</td><td>제조업이 가장 수용적 (자동화 경험)</td></tr>
    <tr><td>글로벌 경쟁 압력</td><td>3</td><td><b>9</b></td><td>8</td><td>제조업 수출 경쟁이 자동화를 강제</td></tr>
</table>

<!-- 추가: TF-IDF 그래프 분석 -->
<h1>부록 A. TF-IDF 상세 그래프 분석</h1>

<h2>A.1 Phase별 TF-IDF Top 12 키워드</h2>
<div class="figure">
    {img("tfidf_phase_bar.png", "95%")}
    <div class="caption">그림 A1. Phase별 TF-IDF 상위 12개 키워드 (수평 막대 그래프). 짙은 색 = Top 3.</div>
</div>

<h2>A.2 Phase × 부문별 주요 키워드 비교</h2>
<div class="figure">
    {img("tfidf_sector_grouped_bar.png", "95%")}
    <div class="caption">그림 A2. 10개 핵심 키워드의 Phase × 부문별 TF-IDF 비교 (그룹 막대 그래프). 파랑=공공, 주황=제조, 초록=IT.</div>
</div>

<div class="highlight">
<b>그룹 막대 그래프 핵심 관찰:</b><br>
• <b>"채용"</b>: 모든 Phase에서 IT(초록)가 압도적 — IT 부문의 고용 민감도를 재확인<br>
• <b>"로봇"</b>: Phase 3~4에서 제조업(주황) 급등 — 스마트팩토리 본격화<br>
• <b>"전환"</b>: Phase 4에서 공공(파랑) 급등 — 정부 디지털 전환 정책 가속<br>
• <b>"교육"</b>: 전 부문에서 Phase 4에 상승 — 재교육 필요성 인식 확산
</div>

<h2>A.3 키워드 순위 변화 (Bump Chart)</h2>
<p>주요 키워드의 TF-IDF 순위가 4개 Phase에 걸쳐 어떻게 변화했는지를 추적한다. 선이 위로 올라갈수록 순위 상승, 아래로 내려갈수록 하락.</p>

<div class="figure">
    {img("tfidf_bump_chart.png", "90%")}
    <div class="caption">그림 A3. 키워드 순위 변화 Bump Chart (2020~2026). 굵은 선 = Top 5 진입 키워드.</div>
</div>

<div class="highlight">
<b>Bump Chart 핵심 관찰:</b><br>
• <b>"코로나"</b>: P1에서 1위 → P2 이후 급락 (팬데믹 담론 종료)<br>
• <b>"전환"</b>: P1에서 하위권 → P4에서 1위 등극 (가장 극적인 상승)<br>
• <b>"반도체"</b>: P2~P3 정점 → P4 하락 (반도체 투자 담론 안정화)<br>
• <b>"정부"</b>: 전 Phase 안정적 상위권 (정책 담론의 지속성)
</div>

<!-- 부록 B. 키워드 공출현 네트워크 -->
<h1>부록 B. 키워드 공출현 네트워크 분석</h1>

<p>키워드 공출현(co-occurrence) 네트워크는 같은 뉴스 기사에서 함께 등장하는 키워드 쌍을 연결하여, 담론의 <b>구조적 관계</b>를 시각화한다. 노드 크기는 빈도, 연결선 굵기는 공출현 빈도를 나타낸다.</p>

<h2>B.1 부문별 키워드 네트워크</h2>
<div class="figure">
    {img("cooccurrence_network_sector.png", "95%")}
    <div class="caption">그림 B1. 부문별 키워드 공출현 네트워크 (2020~2026 전체). 노드 크기=빈도, 연결선=공출현 강도.</div>
</div>

<div class="highlight">
<b>네트워크 구조 비교:</b><br>
• <b>공공</b>: 분산형 구조 — "정부", "전환", "디지털"이 중심이지만 밀도가 낮음. 담론이 다양한 주제로 분산<br>
• <b>제조업</b>: 고밀도 클러스터 — "투자", "제조", "로봇", "반도체"가 촘촘히 연결. 담론이 집중적이고 응집력 높음<br>
• <b>IT</b>: 이중 클러스터 — "채용/인재" 클러스터와 "투자/데이터" 클러스터가 구분됨. 고용 담론과 기술 담론이 분리
</div>

<h2>B.2 Phase별 네트워크 변화</h2>
<p>4개 Phase에 걸쳐 네트워크 구조가 어떻게 변화했는지를 추적하였다.</p>

<div class="figure">
    {img("cooccurrence_network_phase.png", "90%")}
    <div class="caption">그림 B2. Phase별 키워드 공출현 네트워크 변화. P1(코로나 중심) → P2(투자·반도체 중심) → P3(혁신·정부 중심) → P4(전환·현장 중심)</div>
</div>

<div class="highlight">
<b>Phase별 네트워크 변화:</b><br>
• <b>P1 (AI 이전)</b>: "코로나"가 압도적 허브 — 모든 담론이 팬데믹을 경유<br>
• <b>P2 (생성형AI)</b>: "투자", "반도체"가 새 허브로 부상 — 기술 인프라 담론 중심 이동<br>
• <b>P3 (AI 도입)</b>: 네트워크 밀도 감소 — 담론이 다양화되고 있음을 의미<br>
• <b>P4 (AI Agent)</b>: "전환", "혁신"이 허브 — 구조적 변화 담론이 중심으로 재응집
</div>

<h2>B.3 브리지 키워드 (매개 중심성)</h2>
<p>매개 중심성(betweenness centrality)이 높은 키워드는 서로 다른 담론 클러스터를 <b>연결하는 매개체</b> 역할을 한다. 이 키워드가 사라지면 네트워크가 분절된다.</p>

<div class="figure">
    {img("network_bridge_keywords.png", "95%")}
    <div class="caption">그림 B3. 부문별 브리지 키워드 Top 12 (매개 중심성 기준). 담론 간 연결의 핵심 매개체.</div>
</div>

<table>
    <tr><th>부문</th><th>Top 3 브리지 키워드</th><th>해석</th></tr>
    <tr><td>공공</td><td>전환, 미래, 도시</td><td>"전환"이 정책·기술·행정 담론을 연결하는 핵심 매개어</td></tr>
    <tr><td>제조업</td><td>혁신, 정부, 투자</td><td>"정부"가 기업과 기술 담론을 잇는 매개 — 정책 의존도 높음</td></tr>
    <tr><td>IT</td><td>서울, 채용, 데이터</td><td>"채용"이 기술과 고용 담론을 잇는 핵심 브리지</td></tr>
</table>

<div class="highlight">
<b>네트워크 분석 핵심 시사점:</b><br>
• 각 부문에서 <b>브리지 키워드가 사라지면 담론이 파편화</b>된다. 예: IT에서 "채용" 담론이 약화되면 기술과 고용 이슈가 분리되어 정책 대응이 어려워질 수 있다.<br>
• 제조업에서 <b>"정부"가 브리지 역할</b>이라는 것은 산업 전환에 정책 개입이 필수적임을 구조적으로 보여준다.<br>
• Phase별로 허브가 "코로나" → "투자" → "혁신" → "전환"으로 이동한 것은 <b>담론의 성숙 과정</b>을 반영한다.
</div>

<!-- 6. 결론 -->
<h1>6. 결론 및 정책 제언</h1>

<h2>6.1 주요 발견 (6년 분석 기반)</h2>
<ol>
    <li><b>담론이 "위기 대응"에서 "구조 전환"으로 진화하고 있다.</b> 코로나(P1) → 반도체/인재(P2~3) → 전환(P4). 이 담론 변화는 AI가 단순 도구를 넘어 산업 구조 자체를 바꾸는 단계에 진입했음을 의미한다.</li>
    <li><b>IT 부문의 감성이 6년간 지속 하락하고 있다.</b> (+0.231→+0.140) AI 기술을 가장 잘 아는 부문이 가장 큰 불안을 느끼고 있다는 점은 시사적이다.</li>
    <li><b>제조업은 상대적으로 안정적이다.</b> 이미 자동화에 익숙한 부문이라 AI 추가 도입에 대한 담론 충격이 덜하다.</li>
    <li><b>"전환"이 Phase 4의 핵심 키워드로 부상했다.</b> 더 이상 "도입할 것인가?"가 아니라 "어떻게 전환할 것인가?"가 핵심 의제다.</li>
    <li><b>교육/재훈련이 교차영향분석에서 핵심 수동 동인으로 확인되었다.</b> 정책 대응의 최우선 과제.</li>
</ol>

<h2>6.2 정책 제언</h2>
<h3>단기 (1~2년)</h3>
<ul>
    <li>IT 부문 주니어 개발자 전환 지원 프로그램 신설</li>
    <li>AI 리터러시 교육을 공무원 필수 역량으로 지정</li>
    <li>중소 제조기업 스마트팩토리 도입 격차 해소 지원</li>
</ul>
<h3>중기 (3~5년)</h3>
<ul>
    <li>AI 시대 직업 교육 체계 전면 재설계 (CLA 세계관 층위 전환)</li>
    <li>산업별 AI 영향 모니터링 시스템 구축 (약한 신호 상시 탐지)</li>
    <li>노사정 AI 전환 사회적 대화 기구 설치</li>
</ul>
<h3>장기 (5~10년)</h3>
<ul>
    <li>AI 시대 사회안전망 재설계 (기본소득, 전환소득 등 검토)</li>
    <li>"노동"의 재정의에 대한 사회적 합의 (CLA 신화 층위 전환)</li>
</ul>

<h2>6.3 연구의 한계 및 향후 과제</h2>
<ul>
    <li>뉴스 텍스트 기반 분석으로, 실제 고용 통계(KOSIS)와의 교차검증 미실시</li>
    <li>감성 분석이 키워드 기반으로, 문맥 기반 딥러닝 모델 대비 정확도 한계</li>
    <li>전문가 델파이 조사 미시행 — 시나리오의 정성적 검증 필요</li>
    <li>향후: 직무 AI 노출도 모델링, 토픽 모델링(LDA), KOSIS/ECOS 정량 데이터 연계</li>
</ul>

<!-- 참고 문헌 -->
<h1>참고 문헌</h1>
<ul style="font-size: 9.5pt; line-height: 2;">
    <li>Eloundou, T. et al. (2023). "GPTs are GPTs: An Early Look at the Labor Market Impact Potential of Large Language Models." <i>arXiv:2303.10130</i>.</li>
    <li>Frey, C. B. & Osborne, M. A. (2017). "The Future of Employment." <i>Technological Forecasting and Social Change</i>, 114.</li>
    <li>Glenn, J. C. (1971). "Futurizing Teaching vs. Futures Courses." <i>Social Science Record</i>, 9(3).</li>
    <li>Inayatullah, S. (1998). "Causal Layered Analysis: Poststructuralism as Method." <i>Futures</i>, 30(8).</li>
    <li>OECD (2023). <i>OECD Employment Outlook 2023: AI and the Labour Market</i>.</li>
    <li>World Economic Forum (2025). <i>The Future of Jobs Report 2025</i>.</li>
    <li>한국고용정보원 (2023). "AI 시대의 직업 변화와 대응."</li>
    <li>국회미래연구원 (2024). "AI가 일자리에 미치는 영향 분석."</li>
    <li>한국언론진흥재단 빅카인즈. https://bigkinds.or.kr</li>
</ul>

</body></html>"""
    return html


if __name__ == "__main__":
    from src.config import FIGURES_DIR, TABLES_DIR, OUTPUTS_DIR

    html = generate_report_html(FIGURES_DIR, TABLES_DIR)
    html_path = OUTPUTS_DIR / "report_v2.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"HTML saved: {html_path}")

    try:
        from weasyprint import HTML
        pdf_path = OUTPUTS_DIR / "AI_고용영향_연구보고서_6년분석.pdf"
        HTML(string=html, base_url=str(OUTPUTS_DIR)).write_pdf(str(pdf_path))
        print(f"PDF saved: {pdf_path}")
        print(f"Size: {pdf_path.stat().st_size / 1024 / 1024:.1f} MB")
    except Exception as e:
        print(f"PDF failed: {e}")
