"""Generate the full research report as PDF via HTML rendering."""

import base64
from pathlib import Path


def img_to_base64(filepath: Path) -> str:
    """Convert image file to base64 data URI for embedding in HTML."""
    data = filepath.read_bytes()
    b64 = base64.b64encode(data).decode()
    return f"data:image/png;base64,{b64}"


def generate_report_html(figures_dir: Path, tables_dir: Path) -> str:
    """Generate complete HTML report with embedded images."""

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
@page {{
    size: A4;
    margin: 2cm 2.5cm;
    @bottom-center {{
        content: counter(page);
        font-size: 9pt;
        color: #888;
    }}
}}
body {{
    font-family: 'AppleGothic', 'Nanum Gothic', 'Malgun Gothic', sans-serif;
    font-size: 10.5pt;
    line-height: 1.7;
    color: #222;
}}
h1 {{
    font-size: 22pt;
    color: #1a1a2e;
    border-bottom: 3px solid #1a1a2e;
    padding-bottom: 8px;
    margin-top: 40px;
    page-break-before: always;
}}
h1:first-of-type {{ page-break-before: avoid; }}
h2 {{
    font-size: 15pt;
    color: #16213e;
    border-left: 4px solid #e94560;
    padding-left: 10px;
    margin-top: 30px;
}}
h3 {{
    font-size: 12pt;
    color: #0f3460;
    margin-top: 20px;
}}
.cover {{
    text-align: center;
    padding-top: 120px;
    page-break-after: always;
}}
.cover h1 {{
    font-size: 28pt;
    border: none;
    color: #1a1a2e;
    margin-bottom: 10px;
    page-break-before: avoid;
}}
.cover .subtitle {{
    font-size: 16pt;
    color: #555;
    margin-bottom: 60px;
}}
.cover .meta {{
    font-size: 11pt;
    color: #777;
    line-height: 2;
}}
table {{
    border-collapse: collapse;
    width: 100%;
    margin: 15px 0;
    font-size: 9.5pt;
}}
th, td {{
    border: 1px solid #ddd;
    padding: 8px 10px;
    text-align: left;
}}
th {{
    background: #1a1a2e;
    color: white;
    font-weight: bold;
}}
tr:nth-child(even) {{ background: #f8f8f8; }}
.figure {{
    text-align: center;
    margin: 20px 0;
    page-break-inside: avoid;
}}
.figure img {{
    border: 1px solid #eee;
    border-radius: 4px;
}}
.figure .caption {{
    font-size: 9pt;
    color: #666;
    margin-top: 6px;
    font-style: italic;
}}
.highlight {{
    background: #fff3cd;
    border-left: 4px solid #ffc107;
    padding: 10px 15px;
    margin: 15px 0;
    font-size: 10pt;
}}
.toc {{
    page-break-after: always;
}}
.toc h2 {{
    border: none;
    text-align: center;
    font-size: 18pt;
}}
.toc ul {{
    list-style: none;
    padding: 0;
    font-size: 12pt;
    line-height: 2.2;
}}
.toc li {{ border-bottom: 1px dotted #ccc; }}
.toc li span {{ float: right; }}
.scenario-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    margin: 15px 0;
}}
.scenario-box {{
    border: 2px solid #ddd;
    border-radius: 8px;
    padding: 12px;
    font-size: 9.5pt;
}}
.scenario-box.s1 {{ border-color: #28a745; background: #f0fff0; }}
.scenario-box.s2 {{ border-color: #ffc107; background: #fffff0; }}
.scenario-box.s3 {{ border-color: #6c757d; background: #f8f8f8; }}
.scenario-box.s4 {{ border-color: #dc3545; background: #fff5f5; }}
.scenario-box h4 {{ margin: 0 0 6px 0; font-size: 11pt; }}
</style>
</head>
<body>

<!-- ============ 표지 ============ -->
<div class="cover">
    <h1>AI가 대한민국 고용에 미치는 영향</h1>
    <div class="subtitle">미래학적 시나리오 분석: 공공, 제조업, IT 부문</div>
    <br><br><br>
    <div class="meta">
        연구 방법론: 텍스트 마이닝 (TF-IDF) + 미래학 기법<br>
        분석 데이터: 빅카인즈 뉴스 15,287건 (2025.04 ~ 2026.04)<br>
        분석 부문: 공공 (1,147건) · 제조업 (7,793건) · IT (6,347건)<br>
        <br>
        2026년 4월
    </div>
</div>

<!-- ============ 목차 ============ -->
<div class="toc">
    <h2>목차</h2>
    <ul>
        <li>1. 연구 개요 <span>3</span></li>
        <li>2. 연구 방법론 <span>4</span></li>
        <li>3. 텍스트 분석 결과 <span>5</span></li>
        <li>&nbsp;&nbsp;&nbsp;3.1 부문별 TF-IDF 분석 <span>5</span></li>
        <li>&nbsp;&nbsp;&nbsp;3.2 Word Cloud 시각화 <span>7</span></li>
        <li>&nbsp;&nbsp;&nbsp;3.3 시기별 키워드 트렌드 <span>8</span></li>
        <li>4. 미래학 분석 결과 <span>10</span></li>
        <li>&nbsp;&nbsp;&nbsp;4.1 Emerging Issues / 약한 신호 탐지 <span>10</span></li>
        <li>&nbsp;&nbsp;&nbsp;4.2 Futures Wheel (미래 바퀴) <span>12</span></li>
        <li>&nbsp;&nbsp;&nbsp;4.3 Cross-Impact Matrix (교차영향분석) <span>14</span></li>
        <li>&nbsp;&nbsp;&nbsp;4.4 Causal Layered Analysis (인과 계층 분석) <span>15</span></li>
        <li>5. 시나리오 분석 <span>16</span></li>
        <li>6. 결론 및 정책 제언 <span>18</span></li>
        <li>참고 문헌 <span>19</span></li>
    </ul>
</div>

<!-- ============ 1. 연구 개요 ============ -->
<h1>1. 연구 개요</h1>

<h2>1.1 연구 배경</h2>
<p>
2024-2025년을 기점으로 AI Agent가 본격 도입되면서, 단순 자동화를 넘어 의사결정, 문서 작성,
코드 생성 등 지식노동 영역까지 AI의 영향이 확대되고 있다. 한국은 제조업 로봇 밀도 세계 1위,
IT 인프라 선진국이라는 특수성이 있어, AI의 고용 영향이 다른 국가와 다른 양상으로 전개될
가능성이 높다.
</p>
<p>
그러나 AI Agent 도입이 최근에야 본격화되어 직접적인 정량 데이터가 부족하다.
이에 <b>미래학적 방법론</b>과 <b>데이터 사이언스 기법</b>을 결합하여
AI의 고용 영향을 다각도로 분석하였다.
</p>

<h2>1.2 연구 목적</h2>
<ol>
    <li>AI가 한국의 <b>공공, 제조업, IT</b> 부문 고용에 미치는 영향을 분석한다.</li>
    <li>부문별 AI-고용 담론의 구조와 트렌드를 정량적으로 파악한다.</li>
    <li>미래학적 기법을 적용하여 <b>가능한 미래(possible futures)</b>를 제시한다.</li>
    <li>정책적 시사점을 도출한다.</li>
</ol>

<h2>1.3 분석 대상</h2>
<table>
    <tr><th>부문</th><th>KSIC 코드</th><th>분석 건수</th><th>특성</th></tr>
    <tr><td>공공</td><td>O (공공행정)</td><td>1,147건</td><td>정책 중심, 제도적 관성</td></tr>
    <tr><td>제조업</td><td>C (제조업)</td><td>7,793건</td><td>자동화 선도, 로봇 밀도 세계 1위</td></tr>
    <tr><td>IT</td><td>J (정보통신업)</td><td>6,347건</td><td>AI 생산·소비 동시 부문</td></tr>
    <tr><td><b>합계</b></td><td></td><td><b>15,287건</b></td><td></td></tr>
</table>

<!-- ============ 2. 연구 방법론 ============ -->
<h1>2. 연구 방법론</h1>

<h2>2.1 혼합 방법론 (Mixed Methods)</h2>
<p>본 연구는 데이터 사이언스 기법과 미래학 고유 기법을 결합한 혼합 방법론을 사용하였다.</p>

<table>
    <tr><th>분석 기법</th><th>유형</th><th>목적</th></tr>
    <tr><td>TF-IDF</td><td>텍스트 마이닝</td><td>부문별/시기별 핵심 키워드 추출</td></tr>
    <tr><td>Word Cloud</td><td>시각화</td><td>담론 구조의 직관적 파악</td></tr>
    <tr><td>Emerging Issues Analysis</td><td>미래학</td><td>약한 신호(weak signal) 탐지</td></tr>
    <tr><td>Futures Wheel</td><td>미래학</td><td>AI 도입의 파급 효과 매핑</td></tr>
    <tr><td>Cross-Impact Matrix</td><td>미래학</td><td>주요 동인 간 상호 영향 분석</td></tr>
    <tr><td>Causal Layered Analysis</td><td>미래학</td><td>표면~심층 4개 층위 구조 분석</td></tr>
</table>

<h2>2.2 데이터 수집</h2>
<table>
    <tr><th>소스</th><th>URL</th><th>데이터</th><th>기간</th></tr>
    <tr><td>빅카인즈 (BIGKinds)</td><td>bigkinds.or.kr</td><td>54개 언론사 뉴스 전문</td><td>2025.04 ~ 2026.04</td></tr>
</table>
<p>
검색 쿼리는 부문별로 설계하였으며, "인공지능", "AI", "고용", "일자리", "인력" 등 핵심 키워드를
조합하여 각 부문의 AI-고용 담론을 포괄적으로 수집하였다.
</p>

<h2>2.3 텍스트 전처리</h2>
<p>
한국어 형태소 분석기(KoNLPy Okt)를 사용하여 명사를 추출하고, 불용어 제거, 1글자 필터링을
적용하였다. "인공지능", "기술", "산업" 등 모든 문서에 등장하여 변별력이 없는 용어는
도메인 불용어로 처리하였다.
</p>
<table>
    <tr><th>항목</th><th>수치</th></tr>
    <tr><td>전체 문서 수</td><td>15,287건</td></tr>
    <tr><td>추출된 토큰 수</td><td>427,881개</td></tr>
    <tr><td>고유 어휘 수</td><td>18,961개</td></tr>
    <tr><td>문서당 평균 토큰</td><td>약 28개</td></tr>
</table>

<!-- ============ 3. 텍스트 분석 결과 ============ -->
<h1>3. 텍스트 분석 결과</h1>

<h2>3.1 부문별 TF-IDF 분석</h2>
<p>
TF-IDF(Term Frequency-Inverse Document Frequency)를 문서 단위로 산출한 뒤, 부문별 평균을 계산하여
각 부문의 특징적 키워드를 추출하였다. scikit-learn의 TfidfVectorizer를 사용하였으며,
상위 500개 용어, min_df=5, max_df=0.85, 1-2gram, sublinear TF 스케일링을 적용하였다.
</p>

<h3>부문별 상위 키워드 (Top 10)</h3>
<table>
    <tr><th>순위</th><th>공공 부문</th><th>TF-IDF</th><th>제조업 부문</th><th>TF-IDF</th><th>IT 부문</th><th>TF-IDF</th></tr>
    <tr><td>1</td><td>정부</td><td>0.0380</td><td>제조</td><td>0.0347</td><td><b>채용</b></td><td><b>0.0397</b></td></tr>
    <tr><td>2</td><td>전환</td><td>0.0336</td><td>투자</td><td>0.0291</td><td>인재</td><td>0.0295</td></tr>
    <tr><td>3</td><td>혁신</td><td>0.0333</td><td>전환</td><td>0.0289</td><td>투자</td><td>0.0240</td></tr>
    <tr><td>4</td><td>행정</td><td>0.0265</td><td>로봇</td><td>0.0288</td><td>청년</td><td>0.0233</td></tr>
    <tr><td>5</td><td>미래</td><td>0.0252</td><td>반도체</td><td>0.0283</td><td>일자리</td><td>0.0230</td></tr>
    <tr><td>6</td><td>대통령</td><td>0.0245</td><td>혁신</td><td>0.0274</td><td>시간</td><td>0.0215</td></tr>
    <tr><td>7</td><td>위원회</td><td>0.0245</td><td>정부</td><td>0.0260</td><td>데이터</td><td>0.0203</td></tr>
    <tr><td>8</td><td>도시</td><td>0.0236</td><td>생산</td><td>0.0233</td><td>취업</td><td>0.0201</td></tr>
    <tr><td>9</td><td>데이터</td><td>0.0227</td><td>미래</td><td>0.0228</td><td>미래</td><td>0.0201</td></tr>
    <tr><td>10</td><td>시대</td><td>0.0223</td><td>첨단</td><td>0.0209</td><td>소프트웨어</td><td>0.0194</td></tr>
</table>

<div class="highlight">
<b>핵심 발견:</b> 공공 부문은 "정부", "행정", "위원회" 등 <b>정책 중심</b> 담론이 지배적이다.
제조업은 "로봇", "반도체", "생산" 등 <b>실물 자동화</b> 키워드가 두드러진다.
IT 부문은 "채용", "인재", "일자리", "취업" 등 <b>고용 시장 직접 영향</b>이 가장 뚜렷하게 나타난다.
</div>

<h3>부문별 TF-IDF 히트맵</h3>
<div class="figure">
    {img("tfidf_heatmap_sector.png", "65%")}
    <div class="caption">그림 1. 부문별 TF-IDF 키워드 히트맵 (상위 30개 특징어). 색이 진할수록 해당 부문에서 중요도가 높음.</div>
</div>

<h2>3.2 Word Cloud 시각화</h2>
<p>
TF-IDF 가중치를 기반으로 부문별 Word Cloud를 생성하였다. 단순 빈도가 아닌 TF-IDF 점수를
단어 크기에 반영하여, 각 부문에서 <b>특징적인</b> 키워드가 부각되도록 하였다.
색상은 부문별로 구분하였다 (공공=파랑, 제조업=주황, IT=초록).
</p>

<div class="figure">
    {img("wordcloud_comparison.png", "95%")}
    <div class="caption">그림 2. 부문별 AI-고용 키워드 Word Cloud 비교 (TF-IDF 가중치 기반)</div>
</div>

<div class="figure">
    {img("wordcloud_public.png", "75%")}
    <div class="caption">그림 3. 공공 부문 Word Cloud — 정부, 전환, 행정, 교육, 복지 등 정책 키워드 중심</div>
</div>

<div class="figure">
    {img("wordcloud_manufacturing.png", "75%")}
    <div class="caption">그림 4. 제조업 부문 Word Cloud — 투자, 로봇, 반도체, 생산, 공장 등 실물 자동화 중심</div>
</div>

<div class="figure">
    {img("wordcloud_it.png", "75%")}
    <div class="caption">그림 5. IT 부문 Word Cloud — 채용, 인재, 일자리, 청년, 취업 등 고용 시장 직접 영향</div>
</div>

<h2>3.3 시기별 키워드 트렌드</h2>
<p>
분석 기간(2025.04 ~ 2026.04) 동안 주요 키워드의 TF-IDF 변화를 월별/분기별로 추적하였다.
</p>

<div class="figure">
    {img("tfidf_trend_overall.png", "95%")}
    <div class="caption">그림 6. 주요 키워드 월별 TF-IDF 추이 (전체). 투자, 전환, 혁신이 상위권 유지.</div>
</div>

<div class="figure">
    {img("tfidf_trend_by_sector.png", "95%")}
    <div class="caption">그림 7. 부문별 분기별 키워드 추이. 각 부문의 담론 변화를 시계열로 확인 가능.</div>
</div>

<h3>부문별 분기별 히트맵</h3>

<div class="figure">
    {img("tfidf_heatmap_temporal_public.png", "90%")}
    <div class="caption">그림 8. 공공 부문 분기별 키워드 히트맵. "전환"이 2026Q2에 0.157로 급등.</div>
</div>

<div class="figure">
    {img("tfidf_heatmap_temporal_manufacturing.png", "90%")}
    <div class="caption">그림 9. 제조업 부문 분기별 키워드 히트맵. "로봇"이 2026Q1에 피크(0.047).</div>
</div>

<div class="figure">
    {img("tfidf_heatmap_temporal_it.png", "90%")}
    <div class="caption">그림 10. IT 부문 분기별 키워드 히트맵. "채용"이 전 기간 최고치, 2025Q3에 피크(0.053).</div>
</div>

<div class="highlight">
<b>시계열 핵심 발견:</b><br>
• <b>공공:</b> "전환"이 2026Q2 급등 (0.157) — 정부 디지털 전환 정책 가속<br>
• <b>제조:</b> "로봇"이 2026Q1 피크 — 보스턴다이나믹스 아틀라스 등 로봇 도입 화제<br>
• <b>IT:</b> "채용"이 2025Q3 피크 후 하락 — AI로 인한 채용 시장 변동 반영
</div>

<!-- ============ 4. 미래학 분석 결과 ============ -->
<h1>4. 미래학 분석 결과</h1>

<h2>4.1 Emerging Issues / 약한 신호 탐지</h2>
<p>
Emerging Issues Analysis는 미래학의 핵심 기법으로, 아직 주류 담론이 아니지만
최근 급부상하는 키워드를 자동 탐지하여 <b>미래 변화의 조짐(weak signal)</b>을 포착한다.
</p>
<p>
약한 신호 점수 = 성장률 × (1 / log(전체빈도))로 산출하였다.
높은 성장률과 낮은 기존 빈도를 가진 키워드가 강한 약한 신호로 분류된다.
</p>

<div class="figure">
    {img("emerging_issues_weak_signals.png", "90%")}
    <div class="caption">그림 11. Emerging Issues 버블 차트. X축=성장률, Y축=최근 출현 빈도, 크기/색상=약한 신호 점수.</div>
</div>

<div class="figure">
    {img("emerging_issues_by_sector.png", "95%")}
    <div class="caption">그림 12. 부문별 Emerging Issues (약한 신호) Top 10</div>
</div>

<h3>부문별 주요 약한 신호 해석</h3>
<table>
    <tr><th>부문</th><th>약한 신호</th><th>해석</th></tr>
    <tr><td>공공</td><td>행정 통합, 아마존</td><td>지방행정 AI 통합 논의 시작, 해외 빅테크의 공공 서비스 진출 가능성</td></tr>
    <tr><td>제조업</td><td>노총, 강판</td><td>노동조합의 AI 자동화 대응 본격화, 소재 산업까지 AI 적용 확대</td></tr>
    <tr><td>IT</td><td>로봇 아틀라스, 댄스, 이모티콘</td><td>휴머노이드 로봇 관심 급증, AI 콘텐츠 생성 영역 확장</td></tr>
</table>

<div class="highlight">
<b>약한 신호의 의미:</b> 특히 IT 부문에서 "로봇 아틀라스"의 급등은 소프트웨어를 넘어
<b>물리적 AI(로봇)</b>에 대한 관심이 IT 업계에서도 확산되고 있음을 시사한다.
제조업에서 "노총"의 부상은 AI 자동화에 대한 <b>노동계의 조직적 대응</b>이 본격화되고 있는 신호다.
</div>

<h2>4.2 Futures Wheel (미래 바퀴)</h2>
<p>
Futures Wheel은 Jerome Glenn(1971)이 개발한 미래학 기법으로, 하나의 변화를 중심에 놓고
1차 영향(직접)과 2차 영향(파생)을 방사형으로 매핑한다.
각 부문별로 AI 도입의 파급 효과를 구조화하였다.
</p>

<div class="figure">
    {img("futures_wheel_public.png", "85%")}
    <div class="caption">그림 13. 공공부문 Futures Wheel — 행정 자동화, AI 의사결정, 디지털 전환, 데이터 행정, 복지 AI</div>
</div>

<div class="figure">
    {img("futures_wheel_manufacturing.png", "85%")}
    <div class="caption">그림 14. 제조업 Futures Wheel — 스마트팩토리, AI 품질관리, 로봇, 예측 정비, 생산 최적화</div>
</div>

<div class="figure">
    {img("futures_wheel_it.png", "85%")}
    <div class="caption">그림 15. IT부문 Futures Wheel — 코딩 자동화, AI 테스트, 생성형 AI, 인재 양극화, 플랫폼 자동화</div>
</div>

<div class="highlight">
<b>Futures Wheel 핵심 발견:</b><br>
• 공공: AI 도입 → 디지털 소외 심화, 알고리즘 편향 등 <b>사회적 부작용</b>이 2차 영향으로 부각<br>
• 제조: 로봇 밀도 증가 → 단순작업 대체와 동시에 유지보수 일자리 <b>창출</b> 효과 공존<br>
• IT: 코딩 자동화 → 주니어 개발자 수요 변화가 가장 직접적 고용 영향, 교육체계 재편 필요
</div>

<h2>4.3 Cross-Impact Matrix (교차영향분석)</h2>
<p>
AI 고용 영향을 결정하는 8개 주요 동인 간의 상호 영향을 -2(강한 억제)에서 +2(강한 촉진)
스케일로 평가하였다. 능동성(Active Sum)은 다른 동인에 미치는 영향력 합,
수동성(Passive Sum)은 다른 동인으로부터 받는 영향 합이다.
</p>

<div class="figure">
    {img("cross_impact_matrix.png", "95%")}
    <div class="caption">그림 16. 교차영향분석 — 매트릭스, 영향력(능동성), 민감도(수동성), 동인 유형 분류</div>
</div>

<h3>동인 유형 분류</h3>
<table>
    <tr><th>유형</th><th>동인</th><th>특성</th><th>정책 함의</th></tr>
    <tr><td><b>핵심 동인</b><br>(능동+수동 높음)</td><td>AI 기술 발전, 기업 AI 투자</td>
        <td>다른 동인에 영향을 강하게 미치면서 자신도 영향 받음</td>
        <td>가장 레버리지가 큰 변수, 집중 모니터링 필요</td></tr>
    <tr><td><b>능동 동인</b><br>(영향력 높음)</td><td>글로벌 경쟁</td>
        <td>다른 동인을 촉발하지만 자체는 외부에서 결정</td>
        <td>국내 정책으로 통제 어려움, 적응 전략 필요</td></tr>
    <tr><td><b>수동 동인</b><br>(민감도 높음)</td><td>교육/재훈련</td>
        <td>거의 모든 동인에 의해 영향 받음</td>
        <td><b>정책 우선순위</b> — 다른 변화에 대응하는 핵심 버퍼</td></tr>
    <tr><td><b>완충 동인</b></td><td>인구구조 변화</td>
        <td>영향 주고받는 정도 모두 낮음</td>
        <td>장기적이고 구조적, 단기 정책으로 변경 어려움</td></tr>
</table>

<h2>4.4 Causal Layered Analysis (인과 계층 분석)</h2>
<p>
Sohail Inayatullah가 개발한 CLA는 미래 이슈를 4개 층위(리터니→시스템→세계관→신화)로
분석하여 표면적 현상 이면의 깊은 구조를 파악한다.
</p>

<div class="figure">
    {img("cla_analysis.png", "95%")}
    <div class="caption">그림 17. 인과 계층 분석 (CLA) — 공공, 제조업, IT 부문의 4개 층위 비교</div>
</div>

<h3>CLA 층위별 분석</h3>

<table>
    <tr><th>층위</th><th>공공</th><th>제조업</th><th>IT</th></tr>
    <tr><td><b>리터니</b><br>(표면 사건)</td>
        <td>공무원 AI 활용 확대<br>디지털 정부 예산 증가</td>
        <td>스마트팩토리 확산<br>로봇 밀도 세계 1위</td>
        <td>AI 코딩 도구 보편화<br>IT 채용 시장 변동</td></tr>
    <tr><td><b>시스템</b><br>(구조/제도)</td>
        <td>공무원 신분보장 제도<br>정부조직법의 경직성</td>
        <td>대기업-중소기업 이중구조<br>수출 중심 경제 모델</td>
        <td>개발자 공급 과잉 구조<br>플랫폼 경제 독점 심화</td></tr>
    <tr><td><b>세계관</b><br>(가치/패러다임)</td>
        <td>공공서비스는 인간이 해야<br>안정적 고용이 사회의 기본</td>
        <td>제조업 = 국가 경쟁력<br>효율성이 최고 가치</td>
        <td>IT 인력은 항상 부족<br>코딩 = 미래 핵심 역량</td></tr>
    <tr><td><b>신화/메타포</b><br>(깊은 내러티브)</td>
        <td>"관료제는 영원하다"<br>"공직 = 안정의 상징"</td>
        <td>"공장 없는 나라는 망한다"<br>"기계 vs 인간"</td>
        <td>"실리콘밸리 성공 신화"<br>"AI가 AI를 만드는 시대"</td></tr>
</table>

<div class="highlight">
<b>CLA 핵심 통찰:</b> 각 부문의 표면적 변화(리터니) 이면에는 깊은 구조적 제약과 문화적 가정이 존재한다.
특히 <b>"코딩 = 미래 핵심 역량"이라는 세계관</b>은 AI 코딩 자동화에 의해 도전받고 있으며,
<b>"공직 = 안정의 상징"이라는 신화</b>는 AI 행정 자동화의 실질적 진행을 지연시키는 요인이다.
진정한 변화를 위해서는 표면적 기술 도입뿐 아니라 이러한 심층 구조의 전환이 필요하다.
</div>

<!-- ============ 5. 시나리오 분석 ============ -->
<h1>5. 시나리오 분석</h1>

<h2>5.1 시나리오 매트릭스</h2>
<p>
두 가지 핵심 불확실성 축을 기반으로 4개 시나리오를 구성하였다.
</p>
<ul>
    <li><b>X축:</b> AI 기술 발전 속도 (점진적 ↔ 급진적)</li>
    <li><b>Y축:</b> 정책 대응 수준 (적극적 ↔ 소극적)</li>
</ul>

<div class="scenario-grid">
    <div class="scenario-box s1">
        <h4>S1. 연착륙 (점진적 기술 + 적극적 정책)</h4>
        <p>AI 기술이 점진적으로 발전하고 정부가 적극적으로 재교육·전환 정책을 추진.
        대부분의 일자리 변화가 흡수됨. 공공 부문은 행정 효율화, 제조업은 점진적 스마트화,
        IT는 생산성 향상으로 시장 확대.</p>
    </div>
    <div class="scenario-box s2">
        <h4>S2. 전환 가속 (급진적 기술 + 적극적 정책)</h4>
        <p>AI 기술이 급격히 발전하지만 정부가 신속하게 대응. 빠른 직무 전환과
        신규 일자리 창출이 동시 진행. 일부 구조적 마찰 발생하나 안전망이 작동.
        IT 부문에서 가장 큰 변동, 제조업은 로봇-AI 융합 가속.</p>
    </div>
    <div class="scenario-box s3">
        <h4>S3. 현상 유지 (점진적 기술 + 소극적 정책)</h4>
        <p>AI 기술 발전이 느리고 정부 대응도 소극적. 현재와 큰 차이 없음.
        제조업의 기존 자동화 추세만 지속. IT 채용 시장 변동 최소화.
        그러나 글로벌 경쟁력 약화 리스크.</p>
    </div>
    <div class="scenario-box s4">
        <h4>S4. 충격 (급진적 기술 + 소극적 정책)</h4>
        <p>AI 기술이 급격히 발전하는데 정부 대응이 느림. 대량 실업 리스크.
        IT 주니어 개발자, 제조업 생산직, 공공 행정직에서 급격한 고용 감소.
        사회적 불안정 증가. Cross-Impact 분석에서 이 시나리오를 촉발하는
        핵심 동인은 "글로벌 경쟁"과 "AI 기술 발전".</p>
    </div>
</div>

<h2>5.2 시나리오별 부문 영향 전망</h2>
<table>
    <tr><th>시나리오</th><th>공공</th><th>제조업</th><th>IT</th></tr>
    <tr><td><b>S1 연착륙</b></td>
        <td>행정 효율화<br>인력 재배치</td>
        <td>점진적 스마트화<br>숙련 전환</td>
        <td>생산성 향상<br>시장 확대로 흡수</td></tr>
    <tr><td><b>S2 전환 가속</b></td>
        <td>디지털 전환 가속<br>일부 마찰</td>
        <td>로봇-AI 융합<br>중소기업 격차 심화</td>
        <td>직군 재편<br>AI 엔지니어 수요 급증</td></tr>
    <tr><td><b>S3 현상 유지</b></td>
        <td>변화 미미</td>
        <td>기존 추세 지속</td>
        <td>변동 최소</td></tr>
    <tr><td><b>S4 충격</b></td>
        <td>행정직 급감<br>디지털 소외 심화</td>
        <td>생산직 대량 감소<br>중소기업 도산</td>
        <td>주니어 채용 급감<br>양극화 극대화</td></tr>
</table>

<!-- ============ 6. 결론 ============ -->
<h1>6. 결론 및 정책 제언</h1>

<h2>6.1 주요 발견</h2>
<ol>
    <li><b>부문별 담론 차이가 뚜렷하다.</b> 공공은 정책 중심, 제조업은 실물 자동화,
    IT는 고용 시장 직접 영향으로 담론이 분화되어 있다.</li>
    <li><b>IT 부문이 가장 민감하다.</b> "채용", "인재", "일자리"가 TF-IDF 최상위 —
    AI의 고용 영향이 가장 직접적으로 체감되는 부문이다.</li>
    <li><b>약한 신호에서 노동계 대응이 감지된다.</b> 제조업에서 "노총"의 부상은
    AI 자동화에 대한 조직적 대응이 시작됨을 의미한다.</li>
    <li><b>교차영향분석에서 "교육/재훈련"이 핵심 수동 동인</b>으로 확인되었다 —
    거의 모든 다른 동인에 영향을 받는 변수로, 정책 우선순위가 되어야 한다.</li>
    <li><b>CLA 분석은 심층 구조의 전환 필요성</b>을 보여준다.
    "코딩 = 미래 역량"이라는 세계관이 AI에 의해 도전받고 있다.</li>
</ol>

<h2>6.2 정책 제언</h2>

<h3>단기 (1~2년)</h3>
<ul>
    <li>IT 부문 주니어 개발자 전환 지원 프로그램 신설</li>
    <li>AI 리터러시 교육을 공무원 필수 역량으로 지정</li>
    <li>중소 제조기업 스마트팩토리 도입 지원 확대</li>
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
    <li>공공부문 조직 모델 혁신 (CLA 시스템 층위 전환)</li>
    <li>"노동"의 재정의에 대한 사회적 합의 (CLA 신화 층위 전환)</li>
</ul>

<h2>6.3 연구의 한계</h2>
<ul>
    <li>분석 기간이 1년(2025.04~2026.04)으로 짧아 장기 트렌드 파악에 한계</li>
    <li>뉴스 텍스트 기반 분석으로, 실제 고용 데이터와의 교차검증 미실시</li>
    <li>전문가 델파이 조사 미시행 — 시나리오의 정성적 검증 필요</li>
    <li>AI Agent 도입 초기로 직접적인 고용 영향 데이터가 부재</li>
</ul>

<h2>6.4 향후 연구 방향</h2>
<ul>
    <li>KOSIS/ECOS 정량 데이터와 연계한 직무 AI 노출도 모델링</li>
    <li>2020년부터의 장기 시계열 텍스트 분석</li>
    <li>전문가 델파이 조사를 통한 시나리오 검증</li>
    <li>감성 분석(Sentiment Analysis)을 통한 담론의 긍정/부정 프레이밍 분석</li>
    <li>토픽 모델링(LDA)을 통한 잠재 주제 구조 심화 분석</li>
</ul>

<!-- ============ 참고 문헌 ============ -->
<h1>참고 문헌</h1>
<ul style="font-size: 9.5pt; line-height: 2;">
    <li>Eloundou, T. et al. (2023). "GPTs are GPTs: An Early Look at the Labor Market Impact Potential of Large Language Models." <i>arXiv:2303.10130</i>.</li>
    <li>Frey, C. B. & Osborne, M. A. (2017). "The Future of Employment: How Susceptible Are Jobs to Computerisation?" <i>Technological Forecasting and Social Change</i>, 114, 254-280.</li>
    <li>Glenn, J. C. (1971). "Futurizing Teaching vs. Futures Courses." <i>Social Science Record</i>, 9(3), 26-29.</li>
    <li>Inayatullah, S. (1998). "Causal Layered Analysis: Poststructuralism as Method." <i>Futures</i>, 30(8), 815-829.</li>
    <li>OECD (2023). <i>OECD Employment Outlook 2023: Artificial Intelligence and the Labour Market</i>. OECD Publishing.</li>
    <li>World Economic Forum (2025). <i>The Future of Jobs Report 2025</i>. WEF.</li>
    <li>한국고용정보원 (2023). "AI 시대의 직업 변화와 대응."</li>
    <li>국회미래연구원 (2024). "AI가 일자리에 미치는 영향 분석."</li>
    <li>한국언론진흥재단 빅카인즈. https://bigkinds.or.kr</li>
</ul>

</body>
</html>"""
    return html


if __name__ == "__main__":
    from src.config import FIGURES_DIR, TABLES_DIR, OUTPUTS_DIR

    html = generate_report_html(FIGURES_DIR, TABLES_DIR)

    # Save HTML
    html_path = OUTPUTS_DIR / "report.html"
    html_path.write_text(html, encoding="utf-8")
    print(f"HTML saved: {html_path}")

    # Convert to PDF
    try:
        from weasyprint import HTML
        pdf_path = OUTPUTS_DIR / "AI_고용영향_연구보고서.pdf"
        HTML(string=html, base_url=str(OUTPUTS_DIR)).write_pdf(str(pdf_path))
        print(f"PDF saved: {pdf_path}")
    except Exception as e:
        print(f"PDF conversion failed: {e}")
        print("HTML file can be opened in a browser and printed to PDF.")
