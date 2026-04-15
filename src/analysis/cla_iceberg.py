"""CLA (Causal Layered Analysis) iceberg-shape visualization.

Layer-band layout: full-width horizontal bands, 3-column grid per layer,
small iceberg on left as visual depth marker.
"""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

matplotlib.use("Agg")
matplotlib.rcParams["font.family"] = "AppleGothic"
matplotlib.rcParams["axes.unicode_minus"] = False


def _draw_small_iceberg(ax, x, y_top, y_bottom, water_line):
    """Draw a small decorative iceberg on the left side as depth marker."""
    cx = x
    tip_height = (y_top - water_line)
    body_height = (water_line - y_bottom)

    # Sky
    ax.add_patch(mpatches.Rectangle((x - 1.2, water_line), 2.4, tip_height,
                                     facecolor="#e8f1f8", zorder=0))

    # Water (gradient)
    n = 4
    for i in range(n):
        top = water_line - (body_height * i / n)
        bot = water_line - (body_height * (i + 1) / n)
        shade = 0.3 + i * 0.15
        color = (0.1 + shade * 0.1, 0.3 - shade * 0.1, 0.5 - shade * 0.15)
        ax.add_patch(mpatches.Rectangle((x - 1.2, bot), 2.4, top - bot,
                                         facecolor=color, zorder=0))

    # Waterline
    ax.plot([x - 1.2, x + 1.2], [water_line, water_line],
            color="#ffffff", linewidth=1.5, alpha=0.9, zorder=1)

    # Tip (above water)
    tip = np.array([
        [cx - 0.35, water_line],
        [cx - 0.5, water_line + tip_height * 0.4],
        [cx - 0.25, water_line + tip_height * 0.65],
        [cx - 0.35, water_line + tip_height * 0.85],
        [cx, water_line + tip_height * 0.95],
        [cx + 0.4, water_line + tip_height * 0.85],
        [cx + 0.55, water_line + tip_height * 0.55],
        [cx + 0.35, water_line + tip_height * 0.3],
        [cx + 0.4, water_line],
    ])
    ax.add_patch(mpatches.Polygon(tip, closed=True, facecolor="#ffffff",
                                   edgecolor="#c0c0c0", linewidth=1.2, zorder=3))

    # Body (below water)
    body = np.array([
        [cx - 0.85, water_line],
        [cx - 1.1, water_line - body_height * 0.2],
        [cx - 1.15, water_line - body_height * 0.5],
        [cx - 0.95, water_line - body_height * 0.75],
        [cx - 0.6, water_line - body_height * 0.92],
        [cx, water_line - body_height * 0.98],
        [cx + 0.6, water_line - body_height * 0.92],
        [cx + 0.95, water_line - body_height * 0.75],
        [cx + 1.15, water_line - body_height * 0.5],
        [cx + 1.1, water_line - body_height * 0.2],
        [cx + 0.85, water_line],
    ])
    ax.add_patch(mpatches.Polygon(body, closed=True, facecolor="#d4e4ee",
                                   edgecolor="#a8c0d0", linewidth=1.2,
                                   alpha=0.85, zorder=2))

    # Depth arrow
    ax.annotate("",
                xy=(cx, y_bottom + 0.3), xytext=(cx, water_line - 0.2),
                arrowprops=dict(arrowstyle="->", color="#ffffff", lw=2.2,
                                alpha=0.75),
                zorder=5)


def _draw_layer_band(ax, y_center, height, label_en, label_kr, depth_note,
                      items, border_color, bg_color, label_bg_color):
    """Draw one horizontal layer band with 2-column grid of items."""
    # Background band
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.5, y_center - height / 2), 29, height,
        boxstyle="round,pad=0.05,rounding_size=0.4",
        facecolor=bg_color, edgecolor=border_color, linewidth=2.5,
        alpha=0.95, zorder=2,
    ))

    # Layer label block (left)
    ax.add_patch(mpatches.FancyBboxPatch(
        (0.7, y_center - height / 2 + 0.15), 4.3, height - 0.3,
        boxstyle="round,pad=0.05,rounding_size=0.3",
        facecolor=label_bg_color, edgecolor="none", zorder=3,
    ))
    ax.text(2.85, y_center + height * 0.28, label_en, fontsize=22,
            fontweight="bold", ha="center", va="center",
            color="#ffffff", zorder=4)
    ax.text(2.85, y_center + height * 0.05, label_kr, fontsize=16,
            ha="center", va="center", color="#ffffff", zorder=4,
            fontweight="bold")
    ax.text(2.85, y_center - height * 0.25, depth_note, fontsize=10,
            ha="center", va="center", color="#ffffff", zorder=4,
            style="italic", alpha=0.9)

    # 2-column grid
    col_xmin = 5.5
    col_xmax = 29.0
    col_width = (col_xmax - col_xmin) / 2
    cols = [col_xmin + i * col_width for i in range(2)]

    n_items = len(items)
    items_per_col = (n_items + 1) // 2

    for col_idx in range(2):
        col_items = items[col_idx * items_per_col:(col_idx + 1) * items_per_col]
        if not col_items:
            continue

        row_h = (height - 0.6) / max(len(col_items), 1)
        col_top = y_center + height / 2 - 0.3

        for row_idx, item in enumerate(col_items):
            y = col_top - row_h * (row_idx + 0.5)
            x = cols[col_idx] + 0.2
            ax.text(x, y, f"•  {item}", fontsize=14,
                    color="#1a1a2e", ha="left", va="center", zorder=4)


def draw_iceberg_cla(title: str, subtitle: str, layers: dict,
                      output_path: Path, figsize=(22, 26)):
    """Draw CLA diagram with full-width layer bands and 2-column grids."""
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 30)
    ax.set_ylim(0, 42)
    ax.set_aspect("auto")
    ax.axis("off")

    # --- Title ---
    ax.text(15, 41, title, fontsize=28, fontweight="bold",
            ha="center", color="#1a1a2e", zorder=5)
    ax.text(15, 39.5, subtitle, fontsize=15, ha="center",
            color="#555", style="italic", zorder=5)

    # --- Iceberg metaphor header bar ---
    ax.text(15, 37.5, "빙산 비유: 표면의 현상 아래에 거대한 구조·세계관·신화가 있다",
            fontsize=13, ha="center", color="#2c5f80", zorder=5,
            fontweight="bold", style="italic")

    # --- Layer bands ---
    # Total vertical range: 1 ~ 36 (35 units) for 4 bands
    # Each band ~ 8 units
    layer_configs = [
        {
            "key": "litany",
            "label_en": "LITANY",
            "depth_note": "↑ 표면",
            "y_center": 31,
            "height": 8.5,
            "border": "#d4a843",
            "bg": "#fff9e6",
            "label_bg": "#d4a843",
        },
        {
            "key": "system",
            "label_en": "CAUSES",
            "depth_note": "↓ 보이지 않는 구조",
            "y_center": 22,
            "height": 8.5,
            "border": "#e67e22",
            "bg": "#fff4e0",
            "label_bg": "#e67e22",
        },
        {
            "key": "worldview",
            "label_en": "WORLDVIEW",
            "depth_note": "↓↓ 깊은 가치관",
            "y_center": 13,
            "height": 8.5,
            "border": "#c0392b",
            "bg": "#ffe8e8",
            "label_bg": "#c0392b",
        },
        {
            "key": "myth",
            "label_en": "MYTHS",
            "depth_note": "↓↓↓ 집단 무의식",
            "y_center": 4,
            "height": 8.5,
            "border": "#7d3c98",
            "bg": "#f0e6ff",
            "label_bg": "#7d3c98",
        },
    ]

    for cfg in layer_configs:
        layer = layers.get(cfg["key"], {})
        _draw_layer_band(
            ax,
            y_center=cfg["y_center"],
            height=cfg["height"],
            label_en=cfg["label_en"],
            label_kr=layer.get("label_kr", ""),
            depth_note=cfg["depth_note"],
            items=layer.get("items", []),
            border_color=cfg["border"],
            bg_color=cfg["bg"],
            label_bg_color=cfg["label_bg"],
        )

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    return output_path


# ============================================================
# Content — expanded, structured for 3-column display
# ============================================================

PHASE4_CONTENT = {
    "litany": {
        "label_kr": "표면 현상",
        "items": [
            "AI Agent 본격 도입 — 코딩·행정·고객응대 자동화",
            "\"전환\" TF-IDF 1위 등극 (공공 26Q2: 0.157)",
            "제조업 \"로봇\" TF-IDF 피크 (26Q1: 0.047)",
            "IT 감성 급락 (+0.23→+0.14, 6년 최저)",
            "고용·일자리·청년·인력이 부정 담론 결집",
            "\"구조\" 담론 부정 맥락에서 부상 (-0.51)",
            "주니어 개발자 채용 감소 보도 폭발",
            "정부 디지털 전환 정책 가속",
            "스마트팩토리 세계 1위 지속",
            "글로벌 빅테크 국내 진출 (\"아마존\" 약한 신호)",
            "노조 AI 대응 본격화 (\"노총\" 부상)",
            "AI 인재 글로벌 쟁탈전 본격화",
        ],
    },
    "system": {
        "label_kr": "사회적 원인",
        "items": [
            "AI 기술 독점 심화 — 소수 빅테크 지배",
            "플랫폼 경제 독점 — 네트워크 효과 승자독식",
            "대-중소기업 기술·자본 격차 확대",
            "교육-산업 미스매치 지속",
            "공무원 신분보장 vs 민간 유연성 괴리",
            "글로벌 공급망 재편 압력 (반도체·배터리)",
            "미-중 기술 냉전, 한국의 전략적 모호성",
            "노사정 대화 체계 부재",
            "인구구조 변화와 AI 도입의 충돌",
            "수도권 집중·지역 공동화",
            "한국형 노사관계 경직성",
            "공공부문 혁신 저항",
            "AI 규제·진흥 정책 갈등",
            "데이터 주권 법제도 지체",
            "스타트업 엑싯 시장 미성숙",
        ],
    },
    "worldview": {
        "label_kr": "세계관",
        "items": [
            "\"AI 전환은 필연\" — 기술결정론 고착",
            "효율성·생산성·경쟁력이 최우선",
            "인간 노동의 고유 가치 재평가 부상",
            "글로벌 기술 주권 담론 강화",
            "\"적응 못하면 도태\" 위기 의식",
            "\"기술 = 국가 경쟁력\" 등식 절대화",
            "\"코딩=미래 역량\" 믿음의 흔들림",
            "노동 유연성 vs 안정성 가치 충돌",
            "\"AI 리터러시는 기본 소양\" 당연화",
            "공공서비스는 인간이 해야 — 점진 약화",
            "\"제조업은 국가 근간\" 믿음 지속",
            "\"교육이 곧 미래\" — 내용은 해체 중",
            "성과·능력주의의 정당화와 한계 인식",
            "\"자동화될 일자리\" 이분법 확산",
        ],
    },
    "myth": {
        "label_kr": "메타포어와 신화",
        "items": [
            "\"AI가 AI를 만드는 자기순환\" 신화",
            "\"대전환(Great Transition)\" 서사",
            "\"특이점(Singularity)\" — 기계의 인간 추월",
            "\"디지털 원주민 vs 이주민\" 세대 이분법",
            "\"코딩 없는 창조\" — 민주화 서사",
            "\"프롬프트가 곧 권력\" — 새 지배 자원",
            "\"AI 주권 경쟁\" — 21세기 핵주권",
            "\"인간=감독자, AI=일꾼\" 주종 구도",
            "\"새로운 르네상스\" — 창조성 해방",
            "\"유토피아 vs 디스토피아\" 양극 서사",
            "\"호모 사피엔스 → 호모 프롬프투스\"",
            "\"로봇이 공장을 지배하는 날\"",
            "\"사이보그 인간\" — 인간-기계 융합",
            "\"AI 독립전쟁\" — 기술주권 군사 수사",
            "\"판도라의 상자\" — 되돌릴 수 없는 선택",
        ],
    },
}

FULL_PERIOD_CONTENT = {
    "litany": {
        "label_kr": "표면 현상",
        "items": [
            "2020 코로나 → 2020-21 디지털 뉴딜",
            "2022.11 ChatGPT → 2023 생성형 AI 대중화",
            "2024 Copilot/Gemini → 2025 AI Agent",
            "TF-IDF 1위 변천: 코로나→디지털→반도체→전환",
            "반도체·스마트팩토리 전방위 확산",
            "로봇 밀도 세계 1위 지속 (2020~2026)",
            "IT 감성 +0.23→+0.14 하락",
            "제조 감성 +0.35→+0.31 안정",
            "공공 감성 +0.25→+0.23 상대적 안정",
            "\"전환·혁신\" 6년 내내 상위권 고수",
            "채용 구조 변동 — 공채 약화, 수시 확대",
            "AI 인재 글로벌 쟁탈전",
            "스타트업 투자 붐(20-22)→겨울→AI 재편",
            "플랫폼 노동·긱 이코노미 정착",
            "로봇·자율주행·휴머노이드 관심 급증",
            "노동계 AI 대응 본격화",
        ],
    },
    "system": {
        "label_kr": "사회적 원인",
        "items": [
            "수출·대기업 중심 경제 구조",
            "대-중소기업 이중구조 고착",
            "공공-민간 분리형 고용 시스템",
            "교육-산업 연계 미흡",
            "빠른 기술 교체 사이클 (3~5년)",
            "인구 감소·고령화 가속",
            "수도권 집중·지역 공동화",
            "비정규직 확대·플랫폼 노동 증가",
            "글로벌 공급망 의존성",
            "기술 추격자 위치의 한계",
            "R&D 세액공제 대기업 편중",
            "노조 조직률 10% 미만",
            "공공부문 비대화·혁신 저항",
            "규제산업 갈라파고스화",
            "주 52시간제와 AI 자동화의 긴장",
            "세대 간 노동관 차이 (BB/X/MZ)",
        ],
    },
    "worldview": {
        "label_kr": "세계관",
        "items": [
            "\"기술 = 국가 경쟁력\" 절대적 신봉",
            "\"노동 = 인간 존엄\" 가치관",
            "\"안정적 고용 = 사회 기반\" — 정규직 중심",
            "\"효율성 = 선(善)\" — 비효율 제거",
            "\"글로벌 추격자\" 자의식",
            "\"교육 = 계층 이동 사다리\" (흔들리는 중)",
            "\"대기업 취업 = 성공\"",
            "\"제조업은 국가 근간\"",
            "\"공무원 = 가장 안정\"",
            "\"기술 발전 = 필연적 진보\"",
            "\"성장 우선\" — 분배·복지 후순위",
            "\"수출 없이 한국 없다\"",
            "\"혁신=선, 규제=악\" 이분법",
            "\"능력 있는 자만 살아남는다\"",
            "\"집단>개인\" (약화 중)",
        ],
    },
    "myth": {
        "label_kr": "메타포어와 신화",
        "items": [
            "\"한강의 기적\" — 개발국가 성장 서사",
            "\"제조 강국 한국\" 국가 정체성",
            "\"빨리빨리\" 문화·추격 전략",
            "\"기계 vs 인간\" 대립 구도",
            "\"공장 없는 나라는 망한다\"",
            "\"교육이 곧 미래\" 신화",
            "\"IT 강국 한국\" 자부심",
            "\"반도체는 쌀\" — 전략산업 식량 메타포",
            "\"Korea Discount/Premium\" 양면 서사",
            "\"과로 사회\" 문화",
            "\"시험이 모든 걸 결정\"",
            "\"평생 직장\" 이상",
            "\"한류 → K-Everything\" 확장 서사",
            "\"작은 나라\" 콤플렉스",
            "\"빨리 혼자 vs 멀리 함께\" 협력 서사",
            "\"기적 → AI 기적\" 담론 재귀",
        ],
    },
}


PHASE4_POSITIVE_CONTENT = {
    "litany": {
        "label_kr": "긍정 현상",
        "items": [
            "\"인재\" TF-IDF 긍정 맥락 +0.90 (IT 부문 최상위)",
            "\"스마트\" 긍정 맥락 +1.05 (제조업 최상위)",
            "\"첨단\" 긍정 맥락 +1.03 — 기술 육성 담론",
            "\"교육\" 긍정 맥락 +0.69 — 재교육 확산",
            "\"대학\" 긍정 맥락 +0.73 — 산학협력 활발",
            "AI 스타트업 투자 재활성화",
            "스마트팩토리 세계 1위 지속",
            "대기업 AI R&D 투자 급증",
            "신규 직군 창출 — AI 엔지니어·프롬프트 디자이너",
            "정부 AI 리터러시 교육 전면 도입",
            "산업별 AI 융합 성공 사례 확산",
            "글로벌 빅테크의 한국 R&D 유치",
        ],
    },
    "system": {
        "label_kr": "강점·기회 구조",
        "items": [
            "풍부한 AI 인재 풀 — KAIST·서울대·포스텍",
            "세계 최고 수준 IT 인프라 (5G·초고속망)",
            "제조업 기반의 실물 경제 탄탄함",
            "빠른 기술 수용성 — 얼리어답터 문화",
            "활발한 벤처캐피탈 생태계",
            "GDP 대비 R&D 투자 세계 2위",
            "대-중소기업 상생 협력 모델 실험",
            "높은 교육 수준과 디지털 리터러시",
            "강력한 정부 정책 드라이브 (K-디지털 뉴딜 등)",
            "한류 기반 글로벌 소프트파워",
            "제조-IT 융합 역량 (반도체·디스플레이·배터리)",
            "스마트시티 실험장 역할 가능",
            "공공 AI 서비스 혁신 여지 큼",
            "디지털 네이티브 세대의 성장",
            "유연한 정책 실행력 (규제 샌드박스)",
        ],
    },
    "worldview": {
        "label_kr": "긍정 가치관",
        "items": [
            "\"사람이 곧 자원\" — 인적자본 중시 문화",
            "\"교육으로 미래를 연다\" 신념",
            "\"위기는 기회\" 문화적 회복력",
            "\"협력과 상생\" 담론 강화",
            "\"기술은 인간을 위한 도구\" 재정립",
            "\"창의성이 곧 경쟁력\" 인식 확산",
            "\"다양성 존중\" 가치 부상",
            "\"지속가능성\" 가치 확산 (ESG·탄소중립)",
            "\"글로벌 시민\" 의식 성장",
            "\"공정과 정의\" 가치 부상",
            "\"AI는 도구, 인간이 주체\" 재확인",
            "\"평생 학습\" 당연화",
            "\"모두를 위한 AI\" 담론 형성",
            "세대 간 공존의 지혜 모색",
        ],
    },
    "myth": {
        "label_kr": "희망적 서사",
        "items": [
            "\"한강의 기적 → AI의 기적\" — 재귀적 성장 서사",
            "\"작지만 강한 나라\" 자부심의 재발견",
            "\"교육 강국\" — AI 시대에도 유효한 강점",
            "\"역경을 이긴 민족\" — 회복 탄력성 신화",
            "\"K-컬처 → K-AI\" — 한류의 확장 서사",
            "\"기술 민주화\" — 누구나 창조자가 되는 꿈",
            "\"인간과 AI의 공생\" — 공진화 서사",
            "\"새로운 르네상스\" — 창조성 해방 담론",
            "\"창조적 재건\" — 파괴 후 재건의 낙관",
            "\"한국적 AI 윤리\" — 차별화된 리더십",
            "\"동방의 AI 허브\" — 새로운 국가 포지셔닝",
            "\"인간 중심 기술\" — 유럽·미국과 차별화",
            "\"추격자에서 선도자로\" — 패러다임 전환",
            "\"AI로 통일·평화\" — 남북 협력 상상력",
            "\"호모 사피엔스의 재정의\" — 확장된 인간",
        ],
    },
}

FULL_POSITIVE_CONTENT = {
    "litany": {
        "label_kr": "긍정 현상",
        "items": [
            "6년간 일관된 R&D 투자 성장 (연평균 +8%)",
            "AI 인재 양성 프로그램 확대 — KAIST AI대학원 등",
            "스타트업 생태계 성장 — 유니콘 20개 돌파",
            "글로벌 빅테크 한국 R&D 센터 설립 가속",
            "국가 AI 전략 수립 (2019, 2023 재수립)",
            "디지털 뉴딜 120만명 일자리 목표 달성 중",
            "제조-AI 융합 성과 — 스마트팩토리 보급률 세계 1위",
            "해외 인재 유입 확대 — K-비자 도입",
            "AI 윤리 담론 성숙 — 가이드라인 제정",
            "K-컬처 세계화와 맞물린 AI 서비스 확산",
            "반도체-AI 시너지 강화 (HBM·엔비디아 협력)",
            "R&D 세액공제 확대",
            "대학 AI 커리큘럼 전면 개편",
            "공공데이터 개방 확대 (데이터 댐)",
            "ESG·탄소중립 정책과 AI 결합",
            "AI 교육 초중고 전면 도입 (2025~)",
        ],
    },
    "system": {
        "label_kr": "강점·기회 구조",
        "items": [
            "탄탄한 제조업 기반 — GDP 제조업 비중 27%",
            "세계 최고 수준의 교육열과 인재 밀도",
            "강력한 정부 정책 드라이브 역량",
            "풍부한 디지털 인프라 — 세계 최고 보급률",
            "성숙한 IT 생태계 — 네이버·카카오·삼성",
            "글로벌 진출 노하우 (수출 중심 경제)",
            "벤처 투자 활성화 — 2020년대 역대 최대",
            "우수한 이공계 인재 풀",
            "기업가 정신과 빠른 실행력",
            "추격에서 선도로의 전환 기회",
            "디지털 네이티브 세대의 대두",
            "협력적 노사 문화의 가능성",
            "공공-민간 파트너십 성공 사례 축적",
            "KORUS·FTA 네트워크 활용 가능",
            "중진국 함정 돌파의 경험치",
            "K-방역 등 위기관리 역량 검증",
        ],
    },
    "worldview": {
        "label_kr": "긍정 가치관",
        "items": [
            "\"함께 간다\" 공동체 의식 — \"우리\" 문화",
            "\"교육은 모두의 기회\" — 계층 이동 신념",
            "\"기술로 삶을 개선\" — 실용주의",
            "\"글로벌 리더십\" 자신감 (K-컬처 성공)",
            "\"혁신은 숙명\" — 변화 수용 의지",
            "\"위기 속 기회\" — 낙관적 자세",
            "\"인간 중심 기술\" 담론 성숙",
            "\"윤리적 AI\" — 가치 기반 차별화",
            "\"모두를 위한 AI\" — 포용 담론",
            "\"공정한 사회\" 가치 부상",
            "\"지속가능성\" 세대 가치관",
            "\"세계에 기여하는 한국\" 책임감",
            "\"배움에 끝이 없다\" 평생학습 문화",
            "\"다양성 존중\" — MZ 세대의 가치",
            "\"성장과 분배의 균형\" 모색",
        ],
    },
    "myth": {
        "label_kr": "희망적 서사",
        "items": [
            "\"한강의 기적\" — 반복되는 성장 원형",
            "\"역경을 이긴 불굴의 민족\" 서사",
            "\"작지만 위대한 나라\" 자부심",
            "\"K-컬처 세계화\" 현재진행형 신화",
            "\"교육 강국\" — 시대를 초월하는 강점",
            "\"반도체 강국\" — 전략 산업 서사",
            "\"IT 강국\" — 인프라·서비스 자부심",
            "\"빠른 추격자 → 글로벌 리더\" 전환 서사",
            "\"세대를 잇는 기적\" — 계승 담론",
            "\"Korea Premium\" 확장 가능성",
            "\"한강의 기적 2.0\" — AI 시대 재현",
            "\"동북아 AI 허브\" — 지정학적 포지션",
            "\"민주·경제·기술 3중 기적\" 서사",
            "\"문화와 기술의 융합\" — K-AI",
            "\"상처를 딛고 다시\" — 회복 탄력성",
            "\"모두가 창조자인 시대\" — 민주화 서사",
        ],
    },
}


def generate_all():
    output_dir = Path(__file__).parent.parent.parent / "outputs" / "figures"

    p4 = draw_iceberg_cla(
        title="인과 계층 분석 (CLA) — Phase 4",
        subtitle="AI Agent 시대 (2025.07 ~ 2026.04) · 공공 + 제조업 + IT 통합",
        layers=PHASE4_CONTENT,
        output_path=output_dir / "cla_iceberg_phase4.png",
    )

    full = draw_iceberg_cla(
        title="인과 계층 분석 (CLA) — 전체 기간",
        subtitle="2020.01 ~ 2026.04 (6년) · 공공 + 제조업 + IT 통합",
        layers=FULL_PERIOD_CONTENT,
        output_path=output_dir / "cla_iceberg_full.png",
    )

    p4_pos = draw_iceberg_cla(
        title="Preferred Futures CLA — Phase 4 (긍정 전망)",
        subtitle="AI Agent 시대 · 기회·강점·희망적 담론만 추출",
        layers=PHASE4_POSITIVE_CONTENT,
        output_path=output_dir / "cla_iceberg_phase4_positive.png",
    )

    full_pos = draw_iceberg_cla(
        title="Preferred Futures CLA — 전체 기간 (긍정 전망)",
        subtitle="2020~2026 · 기회·강점·희망적 담론만 추출",
        layers=FULL_POSITIVE_CONTENT,
        output_path=output_dir / "cla_iceberg_full_positive.png",
    )

    return p4, full, p4_pos, full_pos


if __name__ == "__main__":
    results = generate_all()
    for path in results:
        print(f"Saved: {path}")
