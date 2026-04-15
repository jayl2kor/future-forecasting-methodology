"""Preferred Future derivation from CLA analysis.

Generates:
1. Preferred Future CLA (2035 vision) — iceberg diagram
2. Gap Analysis Matrix (current vs preferred)
3. Backcasting Roadmap (2026 → 2028 → 2031 → 2035)
"""

from pathlib import Path

import matplotlib
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

matplotlib.use("Agg")
matplotlib.rcParams["font.family"] = "AppleGothic"
matplotlib.rcParams["axes.unicode_minus"] = False


# ============================================================
# Preferred Future Content (2035)
# ============================================================

PREFERRED_FUTURE_CONTENT = {
    "litany": {
        "label_kr": "2035 바라는 현상",
        "items": [
            "AI-인간 협업 직무가 고용의 과반 차지",
            "청년 취업률 회복 — 신규 AI 직군 폭발적 창출",
            "평생학습 참여율 80% 달성 (OECD 1위)",
            "중소기업 AI 활용률 70% — 격차 해소",
            "1인 창업가 100만 명 돌파",
            "AI 윤리·감사 직군 등 신직업 정착",
            "행정 서비스 만족도 세계 1위",
            "제조업 재취업·전환 성공 사례 표준화",
            "한국발 AI 윤리 표준 글로벌 채택",
            "남북 AI 협력 파일럿 프로젝트 시작",
            "탄소중립-AI 융합 신산업 형성",
            "시니어 세대의 AI 활용 보편화",
        ],
    },
    "system": {
        "label_kr": "2035 작동하는 구조",
        "items": [
            "공공-민간-학계 AI 거버넌스 상설 체계",
            "전환 소득제 정착 — 기본소득 일부 도입",
            "평생학습 크레딧 제도 운영",
            "노사정 AI 전환 위원회 상설화",
            "중소기업 AI 공동 이용 플랫폼 구축",
            "규제 샌드박스 고도화·글로벌 표준화",
            "프리랜서·플랫폼 노동 사회안전망 편입",
            "지역 균형 AI 허브 5개 구축",
            "교육-산업 연계 체계 완성",
            "데이터 주권 제도화 (개인·공공·기업)",
            "AI 감사·윤리 인증 제도",
            "고용 보험의 AI 시대 재설계",
            "세대별 맞춤 재교육 체계",
            "지방 AI 연구소 거점화",
            "공정 경쟁 플랫폼 규제 체계",
        ],
    },
    "worldview": {
        "label_kr": "2035 공유 가치관",
        "items": [
            "\"AI는 협력자, 대체자가 아니다\" 합의",
            "\"일하는 방식의 다원화\" 수용",
            "\"평생학습이 삶의 기본\" 문화",
            "\"공정한 AI 전환\" 사회적 합의",
            "\"인간 고유 역량\" 재발견 (창의·공감·윤리)",
            "\"기술과 윤리의 통합\" 당연화",
            "\"경쟁과 협력의 균형\" 회복",
            "\"다양성이 창조성의 원천\"",
            "\"안정 vs 유연\" 이분법 해체",
            "\"성장과 분배의 선순환\" 재구축",
            "\"공공재로서의 AI\" 인식",
            "\"세대 공존\" 가치의 제도화",
            "\"지속가능성\"이 경쟁력의 전제",
            "\"느린 기술\"의 가치 재발견",
        ],
    },
    "myth": {
        "label_kr": "2035 새 서사",
        "items": [
            "\"AI와 함께 춤추는 나라\" — 공생 서사",
            "\"호모 콜라보라투스(Homo Collaboratus)\"",
            "\"한강의 기적 3.0 — 인간의 기적\"",
            "\"모두가 창조자\" — 민주화 완성",
            "\"Korean AI Ethics\" — 새 글로벌 표준",
            "\"작지만 지혜로운 나라\" — 현명한 선택",
            "\"AI 민주주의\" — 기술 거버넌스",
            "\"평생 성장자\" — 새 인간상",
            "\"따뜻한 기술\" — 인간 중심 AI",
            "\"함께 가는 한국\" — 포용 서사",
            "\"K-AI Way\" — 차별화된 모델",
            "\"Great Reintegration\" — 대통합",
            "\"Human Renaissance\" — 인간성 르네상스",
            "\"배려의 알고리즘\" — 공동체 AI",
            "\"상처 입은 치유자\" — 위기 극복 원형",
        ],
    },
}


# ============================================================
# Gap Analysis: Current (2026) vs Preferred (2035)
# ============================================================

GAP_ANALYSIS = [
    # (layer, current_state, preferred_state, gap_type, priority)
    ("Litany", "IT 감성 하락 (+0.14)\n고용·일자리 부정 담론",
     "AI-인간 협업 직무 과반\n청년 취업률 회복",
     "하락 → 회복", "HIGH"),
    ("Litany", "중소기업 AI 격차 심화",
     "중소기업 AI 활용률 70%",
     "격차 해소 필요", "HIGH"),
    ("Litany", "주니어 개발자 채용 감소",
     "신규 AI 직군 폭발적 창출",
     "직군 재편", "HIGH"),
    ("Causes", "플랫폼 독점 구조 고착",
     "공정 경쟁 플랫폼 규제 체계",
     "제도 재설계", "MEDIUM"),
    ("Causes", "공공-민간 고용 시스템 분리",
     "통합 사회안전망 (프리랜서 포함)",
     "구조 통합", "HIGH"),
    ("Causes", "교육-산업 미스매치",
     "평생학습 크레딧 제도",
     "체계 재구축", "HIGH"),
    ("Causes", "수도권 집중",
     "지역 균형 AI 허브 5개",
     "분산화", "MEDIUM"),
    ("Worldview", "\"효율성=선\" 가치관",
     "\"공정한 AI 전환\" 합의",
     "가치관 전환", "HIGH"),
    ("Worldview", "\"코딩=미래역량\" 흔들림",
     "\"인간 고유 역량\" 재발견",
     "패러다임 교체", "MEDIUM"),
    ("Worldview", "\"안정 vs 유연\" 충돌",
     "이분법 해체·통합",
     "재개념화", "MEDIUM"),
    ("Myth", "\"기계 vs 인간\" 대립",
     "\"AI와 함께 춤추는 나라\"",
     "서사 재창조", "LOW"),
    ("Myth", "\"특이점\" 공포 서사",
     "\"Human Renaissance\"",
     "서사 재해석", "LOW"),
    ("Myth", "\"한강의 기적\" 과거형",
     "\"한강의 기적 3.0\"",
     "신화 갱신", "LOW"),
]


# ============================================================
# Backcasting Roadmap
# ============================================================

BACKCASTING = [
    {
        "period": "2026 (현재)",
        "milestones": [
            "AI Agent 본격 도입",
            "IT 감성 하락 추세",
            "\"전환\" 담론 부상",
            "노동계 AI 대응 시작",
        ],
        "color": "#c0392b",
    },
    {
        "period": "2028 (단기 전환점)",
        "milestones": [
            "전환 소득제 시범 도입",
            "평생학습 크레딧 법제화",
            "노사정 AI 위원회 설치",
            "중소기업 AI 지원 확대",
            "AI 윤리 가이드라인 제정",
        ],
        "color": "#e67e22",
    },
    {
        "period": "2031 (중기 재구축)",
        "milestones": [
            "사회안전망 AI 시대 재설계 완료",
            "지역 AI 허브 3개 구축",
            "교육-산업 연계 체계 정착",
            "공공 AI 서비스 혁신 확산",
            "\"인간 고유 역량\" 교육 주류화",
            "프리랜서·플랫폼 노동 안전망 통합",
        ],
        "color": "#f1c40f",
    },
    {
        "period": "2035 (장기 비전)",
        "milestones": [
            "AI-인간 협업 직무 고용 과반",
            "평생학습 참여율 80% 달성",
            "중소기업 AI 활용률 70%",
            "한국형 AI 윤리 글로벌 표준화",
            "지역 AI 허브 5개 완성",
            "\"함께 가는 한국\" 서사 정착",
            "공정 전환 성공 모델 수립",
        ],
        "color": "#27ae60",
    },
]


# ============================================================
# Visualizations
# ============================================================

def draw_preferred_future_cla(output_path: Path):
    """Preferred Future CLA iceberg (2035 vision)."""
    # Import from existing module
    from src.analysis.cla_iceberg import draw_iceberg_cla

    draw_iceberg_cla(
        title="Preferred Future CLA — 2035 Vision",
        subtitle="바라는 미래 (Preferred Futures) · 공공 + 제조업 + IT 통합",
        layers=PREFERRED_FUTURE_CONTENT,
        output_path=output_path,
    )
    return output_path


def draw_gap_matrix(output_path: Path):
    """Gap analysis matrix: current (2026) vs preferred (2035)."""
    fig, ax = plt.subplots(figsize=(20, 14))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, len(GAP_ANALYSIS) + 3)
    ax.axis("off")

    # Title
    ax.text(10, len(GAP_ANALYSIS) + 2.3,
            "Gap Analysis — 현재(2026) vs 바라는 미래(2035)",
            fontsize=22, fontweight="bold", ha="center", color="#1a1a2e")
    ax.text(10, len(GAP_ANALYSIS) + 1.5,
            "각 층위별 현재 상태와 바라는 상태의 격차 — 정책 우선순위 식별",
            fontsize=12, ha="center", color="#555", style="italic")

    # Header
    headers = ["층위", "현재 상태 (2026)", "바라는 상태 (2035)", "변화 유형", "우선순위"]
    widths = [1.5, 5.5, 5.5, 3, 1.5]
    x_positions = []
    x = 0.3
    for w in widths:
        x_positions.append(x + w / 2)
        x += w

    header_y = len(GAP_ANALYSIS) + 0.7
    for i, (hx, header, w) in enumerate(zip(x_positions, headers, widths)):
        ax.add_patch(mpatches.Rectangle((hx - w / 2, header_y - 0.3), w, 0.6,
                                         facecolor="#1a1a2e", zorder=1))
        ax.text(hx, header_y, header, fontsize=12, fontweight="bold",
                ha="center", va="center", color="white", zorder=2)

    # Layer colors
    layer_colors = {
        "Litany": "#fff9e6", "Causes": "#fff4e0",
        "Worldview": "#ffe8e8", "Myth": "#f0e6ff",
    }
    layer_borders = {
        "Litany": "#d4a843", "Causes": "#e67e22",
        "Worldview": "#c0392b", "Myth": "#7d3c98",
    }
    priority_colors = {"HIGH": "#c0392b", "MEDIUM": "#e67e22", "LOW": "#7f8c8d"}

    # Rows
    for idx, (layer, current, preferred, gap_type, priority) in enumerate(
            reversed(GAP_ANALYSIS)):
        y = idx + 0.5

        # Row background
        ax.add_patch(mpatches.Rectangle((0.3, y - 0.4), sum(widths) + 0.1, 0.85,
                                         facecolor=layer_colors[layer],
                                         edgecolor=layer_borders[layer],
                                         linewidth=1, alpha=0.6, zorder=1))

        # Layer cell
        ax.text(x_positions[0], y, layer, fontsize=11, fontweight="bold",
                ha="center", va="center", color=layer_borders[layer], zorder=2)

        # Current
        ax.text(x_positions[1], y, current, fontsize=10,
                ha="center", va="center", color="#1a1a2e", zorder=2)

        # Arrow
        ax.text(8.8, y, "→", fontsize=16, ha="center", va="center",
                color="#555", zorder=2, fontweight="bold")

        # Preferred
        ax.text(x_positions[2], y, preferred, fontsize=10,
                ha="center", va="center", color="#1a1a2e",
                fontweight="bold", zorder=2)

        # Gap type
        ax.text(x_positions[3], y, gap_type, fontsize=10,
                ha="center", va="center", color="#1a1a2e", zorder=2)

        # Priority badge
        p_color = priority_colors[priority]
        ax.add_patch(mpatches.FancyBboxPatch(
            (x_positions[4] - 0.6, y - 0.2), 1.2, 0.4,
            boxstyle="round,pad=0.05,rounding_size=0.15",
            facecolor=p_color, edgecolor="none", zorder=2))
        ax.text(x_positions[4], y, priority, fontsize=10, fontweight="bold",
                ha="center", va="center", color="white", zorder=3)

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    return output_path


def draw_backcasting_roadmap(output_path: Path):
    """Backcasting roadmap from 2026 to 2035."""
    fig, ax = plt.subplots(figsize=(22, 12))
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 12)
    ax.axis("off")

    # Title
    ax.text(10, 11.3, "Backcasting Roadmap — 2026 → 2035",
            fontsize=24, fontweight="bold", ha="center", color="#1a1a2e")
    ax.text(10, 10.6,
            "바라는 미래(2035)에서 현재(2026)로 역추적한 전환 경로",
            fontsize=13, ha="center", color="#555", style="italic")

    # Timeline axis
    ax.plot([1, 19], [5.5, 5.5], color="#333", linewidth=3, zorder=2)
    ax.annotate("", xy=(19.5, 5.5), xytext=(19, 5.5),
                arrowprops=dict(arrowstyle="->", color="#333", lw=3),
                zorder=2)

    # Phase positions
    x_positions = [3, 8, 13, 18]

    for idx, (phase, x) in enumerate(zip(BACKCASTING, x_positions)):
        color = phase["color"]

        # Milestone marker on timeline
        ax.scatter(x, 5.5, s=500, c=color, zorder=4,
                   edgecolors="white", linewidths=3)

        # Period label (above)
        ax.text(x, 6.3, phase["period"], fontsize=13, fontweight="bold",
                ha="center", color=color, zorder=5)

        # Milestones box (alternating above/below)
        if idx % 2 == 0:
            box_y_center = 8.5
            connector_y1 = 7.2
            connector_y2 = 5.8
        else:
            box_y_center = 2.5
            connector_y1 = 4.2
            connector_y2 = 5.2

        # Connector line
        ax.plot([x, x], [connector_y1, connector_y2],
                color=color, linewidth=2, linestyle="--", alpha=0.6, zorder=1)

        # Content box
        milestones_text = "\n".join(f"•  {m}" for m in phase["milestones"])
        box_h = 0.4 + 0.42 * len(phase["milestones"])

        ax.add_patch(mpatches.FancyBboxPatch(
            (x - 2.0, box_y_center - box_h / 2), 4.0, box_h,
            boxstyle="round,pad=0.1,rounding_size=0.2",
            facecolor="white", edgecolor=color, linewidth=2.5, zorder=3))

        ax.text(x, box_y_center, milestones_text, fontsize=10,
                ha="center", va="center", color="#1a1a2e",
                linespacing=1.6, zorder=4)

    # Legend: 긴급도
    ax.text(1, 0.5,
            "빨강(현재) → 주황(단기) → 노랑(중기) → 초록(장기 비전)  "
            "·  간섭점(Intervention Point): 단기~중기 구간이 가장 중요",
            fontsize=10, color="#555", style="italic")

    plt.tight_layout()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    return output_path


def generate_all():
    output_dir = Path(__file__).parent.parent.parent / "outputs" / "figures"

    pf_path = draw_preferred_future_cla(output_dir / "preferred_future_cla.png")
    gap_path = draw_gap_matrix(output_dir / "preferred_future_gap.png")
    bc_path = draw_backcasting_roadmap(output_dir / "preferred_future_backcasting.png")

    return pf_path, gap_path, bc_path


if __name__ == "__main__":
    results = generate_all()
    for p in results:
        print(f"Saved: {p}")
