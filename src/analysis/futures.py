"""Futures Studies analytical techniques.

1. Emerging Issues / Weak Signal Detection
2. Futures Wheel
3. Cross-Impact Matrix
4. Causal Layered Analysis (CLA)
"""

import math
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd

matplotlib.use("Agg")
matplotlib.rcParams["font.family"] = "AppleGothic"
matplotlib.rcParams["axes.unicode_minus"] = False

from src.config import FIGURES_DIR, SECTORS


# ============================================================
# 1. Emerging Issues / Weak Signal Detection
# ============================================================

def detect_weak_signals(
    df: pd.DataFrame,
    text_column: str = "tokens_joined",
    date_column: str = "date",
    top_n: int = 30,
) -> pd.DataFrame:
    """Detect emerging issues by finding keywords with low overall frequency
    but high recent growth rate.

    Weak Signal Score = growth_rate × (1 / log(total_freq))
    - High growth + low baseline = strong weak signal
    """
    from sklearn.feature_extraction.text import CountVectorizer

    df = df.copy()
    df[date_column] = pd.to_datetime(df[date_column], errors="coerce")
    df = df.dropna(subset=[date_column, text_column])

    # Split into early period and recent period (last 3 months)
    max_date = df[date_column].max()
    cutoff = max_date - pd.DateOffset(months=3)

    early = df[df[date_column] < cutoff]
    recent = df[df[date_column] >= cutoff]

    if early.empty or recent.empty:
        return pd.DataFrame()

    # Count term frequencies
    vectorizer = CountVectorizer(max_features=2000, min_df=3, ngram_range=(1, 2))
    vectorizer.fit(df[text_column])
    features = vectorizer.get_feature_names_out()

    early_counts = vectorizer.transform(early[text_column]).sum(axis=0).A1
    recent_counts = vectorizer.transform(recent[text_column]).sum(axis=0).A1
    total_counts = early_counts + recent_counts

    # Normalize by number of documents in each period
    early_rate = early_counts / len(early)
    recent_rate = recent_counts / len(recent)

    # Growth rate (avoid division by zero)
    growth_rate = np.where(
        early_rate > 0,
        (recent_rate - early_rate) / early_rate,
        np.where(recent_rate > 0, 5.0, 0.0),  # New terms get score 5
    )

    # Weak signal score: high growth × low baseline frequency
    log_freq = np.log1p(total_counts)
    weak_signal_score = growth_rate / np.where(log_freq > 0, log_freq, 1.0)

    results = pd.DataFrame({
        "term": features,
        "total_freq": total_counts.astype(int),
        "early_freq": early_counts.astype(int),
        "recent_freq": recent_counts.astype(int),
        "early_rate": early_rate,
        "recent_rate": recent_rate,
        "growth_rate": growth_rate,
        "weak_signal_score": weak_signal_score,
    })

    # Filter: must appear at least in recent period, exclude very common terms
    results = results[
        (results["recent_freq"] > 0)
        & (results["total_freq"] < results["total_freq"].quantile(0.9))
        & (results["growth_rate"] > 0)
    ]

    return results.sort_values("weak_signal_score", ascending=False).head(top_n).reset_index(drop=True)


def plot_weak_signals(signals_df: pd.DataFrame, title: str = "Emerging Issues / 약한 신호 탐지") -> Path:
    """Visualize weak signals as a bubble chart."""
    if signals_df.empty:
        return Path()

    fig, ax = plt.subplots(figsize=(14, 8))

    x = signals_df["growth_rate"].values
    y = signals_df["recent_rate"].values
    size = signals_df["weak_signal_score"].values
    size_normalized = (size - size.min()) / (size.max() - size.min() + 1e-9) * 800 + 50

    scatter = ax.scatter(
        x, y, s=size_normalized, alpha=0.6, c=size, cmap="YlOrRd", edgecolors="gray", linewidth=0.5
    )

    # Label top signals
    for i, row in signals_df.head(15).iterrows():
        ax.annotate(
            row["term"], (row["growth_rate"], row["recent_rate"]),
            fontsize=9, fontweight="bold",
            xytext=(5, 5), textcoords="offset points",
        )

    ax.set_xlabel("성장률 (최근 3개월 vs 이전 기간)", fontsize=11)
    ax.set_ylabel("최근 출현 빈도 (문서당)", fontsize=11)
    ax.set_title(title, fontsize=14, fontweight="bold")
    plt.colorbar(scatter, ax=ax, label="약한 신호 점수")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()

    filepath = FIGURES_DIR / "emerging_issues_weak_signals.png"
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(filepath, dpi=300, bbox_inches="tight")
    plt.close()
    return filepath


def plot_weak_signals_by_sector(
    df: pd.DataFrame, text_column: str = "tokens_joined", date_column: str = "date"
) -> Path:
    """Detect and compare weak signals across sectors."""
    sector_signals = {}
    for sector in SECTORS:
        sdf = df[df["sector"] == sector]
        if len(sdf) > 50:
            signals = detect_weak_signals(sdf, text_column, date_column, top_n=10)
            if not signals.empty:
                sector_signals[sector] = signals

    if not sector_signals:
        return Path()

    n = len(sector_signals)
    fig, axes = plt.subplots(1, n, figsize=(7 * n, 6))
    if n == 1:
        axes = [axes]

    colors = {"public": "#2171b5", "manufacturing": "#e6550d", "it": "#31a354"}

    for ax, (sector, signals) in zip(axes, sector_signals.items()):
        top10 = signals.head(10).iloc[::-1]
        bars = ax.barh(
            range(len(top10)), top10["weak_signal_score"],
            color=colors.get(sector, "gray"), alpha=0.8
        )
        ax.set_yticks(range(len(top10)))
        ax.set_yticklabels(top10["term"], fontsize=10)
        ax.set_xlabel("약한 신호 점수")
        ax.set_title(f"{SECTORS[sector]['name']} 부문", fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.3, axis="x")

    fig.suptitle("부문별 Emerging Issues (약한 신호)", fontsize=15, fontweight="bold", y=1.02)
    plt.tight_layout()

    filepath = FIGURES_DIR / "emerging_issues_by_sector.png"
    fig.savefig(filepath, dpi=300, bbox_inches="tight")
    plt.close()
    return filepath


# ============================================================
# 2. Futures Wheel
# ============================================================

def draw_futures_wheel(
    center: str,
    impacts: dict[str, list[str]],
    title: str = "Futures Wheel: AI의 고용 영향",
) -> Path:
    """Draw a Futures Wheel diagram.

    Args:
        center: Central event/change.
        impacts: {first_order_impact: [second_order_impacts, ...]}.
        title: Figure title.
    """
    fig, ax = plt.subplots(figsize=(16, 16))
    ax.set_xlim(-10, 10)
    ax.set_ylim(-10, 10)
    ax.set_aspect("equal")
    ax.axis("off")

    # Center node
    center_circle = plt.Circle((0, 0), 1.2, color="#d62728", alpha=0.9, zorder=5)
    ax.add_patch(center_circle)
    ax.text(0, 0, center, ha="center", va="center", fontsize=12,
            fontweight="bold", color="white", zorder=6, wrap=True)

    # First-order impacts
    n1 = len(impacts)
    r1 = 4.0  # radius for first order
    r2 = 7.5  # radius for second order

    colors_1st = ["#1f77b4", "#ff7f0e", "#2ca02c", "#9467bd", "#8c564b",
                  "#e377c2", "#7f7f7f", "#bcbd22", "#17becf", "#d62728"]

    for i, (impact1, impact2_list) in enumerate(impacts.items()):
        angle1 = 2 * math.pi * i / n1 - math.pi / 2
        x1 = r1 * math.cos(angle1)
        y1 = r1 * math.sin(angle1)

        color = colors_1st[i % len(colors_1st)]

        # Line from center to first order
        ax.annotate(
            "", xy=(x1, y1), xytext=(0, 0),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=2),
            zorder=3,
        )

        # First order node
        box1 = mpatches.FancyBboxPatch(
            (x1 - 1.3, y1 - 0.5), 2.6, 1.0,
            boxstyle="round,pad=0.15", facecolor=color, alpha=0.85, zorder=4
        )
        ax.add_patch(box1)
        ax.text(x1, y1, impact1, ha="center", va="center",
                fontsize=9, fontweight="bold", color="white", zorder=5)

        # Second-order impacts
        n2 = len(impact2_list)
        if n2 == 0:
            continue

        spread = math.pi / (n1 * 1.2)
        for j, impact2 in enumerate(impact2_list):
            offset = (j - (n2 - 1) / 2) * spread * 0.8
            angle2 = angle1 + offset
            x2 = r2 * math.cos(angle2)
            y2 = r2 * math.sin(angle2)

            # Line from first to second order
            ax.annotate(
                "", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2, alpha=0.6),
                zorder=2,
            )

            # Second order node
            box2 = mpatches.FancyBboxPatch(
                (x2 - 1.2, y2 - 0.4), 2.4, 0.8,
                boxstyle="round,pad=0.1", facecolor=color, alpha=0.4, zorder=3
            )
            ax.add_patch(box2)
            ax.text(x2, y2, impact2, ha="center", va="center",
                    fontsize=8, color="black", zorder=4)

    # Legend
    ax.text(-9.5, 9.5, "● 1차 영향 (직접)", fontsize=10, fontweight="bold", color="#333")
    ax.text(-9.5, 9.0, "○ 2차 영향 (파생)", fontsize=10, color="#666")

    ax.set_title(title, fontsize=16, fontweight="bold", pad=20)

    filepath = FIGURES_DIR / "futures_wheel.png"
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(filepath, dpi=300, bbox_inches="tight")
    plt.close()
    return filepath


def draw_futures_wheel_by_sector() -> dict[str, Path]:
    """Generate Futures Wheels for each sector."""
    wheels = {
        "public": {
            "center": "공공부문\nAI 도입",
            "impacts": {
                "행정 자동화": ["민원처리 시간 단축", "행정직 역할 변화", "디지털 소외 심화"],
                "AI 기반 의사결정": ["정책 효율성 향상", "알고리즘 편향 우려", "공무원 전문성 재정의"],
                "디지털 전환 가속": ["IT 인력 수요 증가", "기존 공무원 재교육", "조직 저항"],
                "데이터 기반 행정": ["개인정보 이슈", "투명성 향상", "감시 우려"],
                "복지 서비스 AI": ["맞춤형 복지 확대", "사회복지사 역할 변화", "접근성 격차"],
            },
            "title": "Futures Wheel: 공공부문 AI 도입의 파급 효과",
        },
        "manufacturing": {
            "center": "제조업\nAI 자동화",
            "impacts": {
                "스마트팩토리 확산": ["생산직 감소", "엔지니어 수요 증가", "중소기업 격차"],
                "AI 품질관리": ["품질관리직 변화", "불량률 감소", "데이터 의존도 증가"],
                "로봇 밀도 증가": ["단순작업 대체", "로봇 유지보수 일자리", "산업재해 감소"],
                "예측 정비 도입": ["정비직 역할 전환", "설비 가동률 향상", "공급망 안정화"],
                "생산 최적화": ["관리직 축소", "에너지 효율 향상", "의사결정 속도 증가"],
            },
            "title": "Futures Wheel: 제조업 AI 자동화의 파급 효과",
        },
        "it": {
            "center": "IT부문\nAI 도입",
            "impacts": {
                "코딩 자동화": ["주니어 개발자 수요 변화", "생산성 급증", "코드 품질 양극화"],
                "AI 기반 테스트": ["QA 인력 재배치", "출시 주기 단축", "테스트 신뢰성 변화"],
                "생성형 AI 서비스": ["새 직군 창출", "기존 서비스 대체", "스타트업 진입장벽 변화"],
                "IT 인재 양극화": ["고급인력 몸값 상승", "중급인력 경쟁 심화", "교육체계 재편"],
                "플랫폼 자동화": ["운영인력 감소", "자동화 엔지니어 수요", "서비스 품질 변동"],
            },
            "title": "Futures Wheel: IT부문 AI 도입의 파급 효과",
        },
    }

    paths = {}
    for sector, config in wheels.items():
        path = draw_futures_wheel(
            center=config["center"],
            impacts=config["impacts"],
            title=config["title"],
        )
        # Rename to sector-specific filename
        new_path = FIGURES_DIR / f"futures_wheel_{sector}.png"
        path.rename(new_path)
        paths[sector] = new_path

    return paths


# ============================================================
# 3. Cross-Impact Matrix
# ============================================================

def draw_cross_impact_matrix(
    drivers: list[str],
    matrix: list[list[float]],
    title: str = "교차영향분석 (Cross-Impact Matrix)",
) -> Path:
    """Draw a cross-impact matrix heatmap.

    Args:
        drivers: List of driver names.
        matrix: NxN influence matrix (row influences column).
                 Values: -2 (strong inhibit) to +2 (strong promote).
    """
    n = len(drivers)
    mat = np.array(matrix)

    # Calculate activity (row sum) and passivity (column sum)
    activity = np.abs(mat).sum(axis=1)
    passivity = np.abs(mat).sum(axis=0)

    fig = plt.figure(figsize=(16, 12))
    gs = fig.add_gridspec(2, 2, width_ratios=[3, 1], height_ratios=[3, 1], hspace=0.3, wspace=0.3)

    # Main heatmap
    ax_main = fig.add_subplot(gs[0, 0])
    im = ax_main.imshow(mat, cmap="RdYlGn", vmin=-2, vmax=2, aspect="auto")

    ax_main.set_xticks(range(n))
    ax_main.set_xticklabels(drivers, rotation=45, ha="right", fontsize=9)
    ax_main.set_yticks(range(n))
    ax_main.set_yticklabels(drivers, fontsize=9)
    ax_main.set_xlabel("영향 받는 동인 →", fontsize=10)
    ax_main.set_ylabel("← 영향 주는 동인", fontsize=10)

    # Annotate values
    for i in range(n):
        for j in range(n):
            if i == j:
                ax_main.text(j, i, "—", ha="center", va="center", fontsize=9, color="gray")
            else:
                color = "white" if abs(mat[i, j]) > 1.2 else "black"
                ax_main.text(j, i, f"{mat[i,j]:+.1f}", ha="center", va="center", fontsize=9, color=color)

    plt.colorbar(im, ax=ax_main, label="영향도 (-2: 강한 억제 ~ +2: 강한 촉진)", shrink=0.8)

    # Activity bar (right side)
    ax_act = fig.add_subplot(gs[0, 1])
    bars = ax_act.barh(range(n), activity, color="#2171b5", alpha=0.7)
    ax_act.set_yticks(range(n))
    ax_act.set_yticklabels(drivers, fontsize=9)
    ax_act.set_xlabel("능동성\n(Active Sum)")
    ax_act.set_title("영향력", fontsize=10, fontweight="bold")
    ax_act.invert_yaxis()

    # Passivity bar (bottom)
    ax_pas = fig.add_subplot(gs[1, 0])
    ax_pas.bar(range(n), passivity, color="#e6550d", alpha=0.7)
    ax_pas.set_xticks(range(n))
    ax_pas.set_xticklabels(drivers, rotation=45, ha="right", fontsize=9)
    ax_pas.set_ylabel("수동성\n(Passive Sum)")
    ax_pas.set_title("민감도", fontsize=10, fontweight="bold")

    # Driver typology (bottom right)
    ax_type = fig.add_subplot(gs[1, 1])
    median_act = np.median(activity)
    median_pas = np.median(passivity)

    for i in range(n):
        color = "#d62728" if activity[i] > median_act and passivity[i] > median_pas else \
                "#2171b5" if activity[i] > median_act else \
                "#e6550d" if passivity[i] > median_pas else "#999999"
        ax_type.scatter(activity[i], passivity[i], s=100, c=color, zorder=3)
        ax_type.annotate(drivers[i], (activity[i], passivity[i]),
                        fontsize=7, xytext=(3, 3), textcoords="offset points")

    ax_type.axvline(median_act, color="gray", linestyle="--", alpha=0.5)
    ax_type.axhline(median_pas, color="gray", linestyle="--", alpha=0.5)
    ax_type.set_xlabel("능동성 (Active)")
    ax_type.set_ylabel("수동성 (Passive)")
    ax_type.set_title("동인 유형", fontsize=10, fontweight="bold")

    # Quadrant labels
    ax_type.text(0.95, 0.95, "핵심동인\n(Critical)", transform=ax_type.transAxes,
                ha="right", va="top", fontsize=8, color="#d62728", fontweight="bold")
    ax_type.text(0.05, 0.95, "수동동인\n(Reactive)", transform=ax_type.transAxes,
                ha="left", va="top", fontsize=8, color="#e6550d")
    ax_type.text(0.95, 0.05, "능동동인\n(Active)", transform=ax_type.transAxes,
                ha="right", va="bottom", fontsize=8, color="#2171b5")
    ax_type.text(0.05, 0.05, "완충동인\n(Buffer)", transform=ax_type.transAxes,
                ha="left", va="bottom", fontsize=8, color="#999999")

    fig.suptitle(title, fontsize=15, fontweight="bold", y=0.98)

    filepath = FIGURES_DIR / "cross_impact_matrix.png"
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(filepath, dpi=300, bbox_inches="tight")
    plt.close()
    return filepath


# ============================================================
# 4. Causal Layered Analysis (CLA)
# ============================================================

def draw_cla(
    layers: dict[str, dict[str, list[str]]],
    title: str = "인과 계층 분석 (Causal Layered Analysis)",
) -> Path:
    """Draw a CLA iceberg/layer diagram.

    Args:
        layers: {sector: {layer_name: [descriptions]}}.
    """
    layer_names = ["리터니\n(Litany)", "시스템\n(System)", "세계관\n(Worldview)", "신화/메타포\n(Myth)"]
    layer_colors = ["#fee5d9", "#fcae91", "#fb6a4a", "#cb181d"]
    layer_descriptions = [
        "표면적 사건, 미디어 헤드라인",
        "사회·경제적 원인, 구조와 제도",
        "깊은 가치관, 문화적 가정",
        "무의식적 서사, 집단 메타포",
    ]

    sectors = list(layers.keys())
    n_sectors = len(sectors)

    fig, ax = plt.subplots(figsize=(16, 10))
    ax.set_xlim(-0.5, n_sectors + 0.5)
    ax.set_ylim(-0.5, 4.5)
    ax.axis("off")

    layer_height = 1.0
    sector_width = 1.0 / n_sectors

    # Draw layer backgrounds
    for i, (name, color, desc) in enumerate(zip(layer_names, layer_colors, layer_descriptions)):
        y = 3 - i
        rect = mpatches.FancyBboxPatch(
            (-0.3, y - 0.05), n_sectors + 0.6, 0.9,
            boxstyle="round,pad=0.05", facecolor=color, alpha=0.3, zorder=1
        )
        ax.add_patch(rect)

        # Layer label on the left
        ax.text(-0.25, y + 0.45, name, fontsize=11, fontweight="bold",
                va="center", ha="right", color=layer_colors[i])
        ax.text(-0.25, y + 0.15, desc, fontsize=7, va="center", ha="right",
                color="#666", style="italic")

    # Sector headers
    sector_colors = {"public": "#2171b5", "manufacturing": "#e6550d", "it": "#31a354"}
    for j, sector in enumerate(sectors):
        ax.text(j + 0.5, 4.2, SECTORS.get(sector, {}).get("name", sector),
                fontsize=14, fontweight="bold", ha="center",
                color=sector_colors.get(sector, "black"))

        # Fill in each layer
        layer_keys = ["litany", "system", "worldview", "myth"]
        for i, layer_key in enumerate(layer_keys):
            y = 3 - i
            items = layers.get(sector, {}).get(layer_key, [])
            text = "\n".join(f"• {item}" for item in items)
            ax.text(j + 0.5, y + 0.45, text, fontsize=8, va="center", ha="center",
                    color="#333", linespacing=1.6,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.7, edgecolor="none"))

    # Depth arrow
    ax.annotate(
        "심층", xy=(-0.4, 0.0), xytext=(-0.4, 3.8),
        fontsize=10, fontweight="bold", color="#888",
        arrowprops=dict(arrowstyle="->", color="#888", lw=2),
        ha="center",
    )

    ax.set_title(title, fontsize=16, fontweight="bold", pad=30)

    filepath = FIGURES_DIR / "cla_analysis.png"
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(filepath, dpi=300, bbox_inches="tight")
    plt.close()
    return filepath
