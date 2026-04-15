"""Word Cloud generator with Korean font support and sector-specific color schemes."""

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
from wordcloud import WordCloud

from src.config import FIGURES_DIR, SECTORS

matplotlib.use("Agg")  # Non-interactive backend for server/notebook use

# Common Korean font paths by OS
_FONT_SEARCH_PATHS = [
    # macOS
    "/Library/Fonts/NanumGothic.ttf",
    "/Library/Fonts/NanumGothicBold.ttf",
    "/System/Library/Fonts/Supplemental/AppleGothic.ttf",
    "/Library/Fonts/AppleGothic.ttf",
    # Linux
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/nanum/NanumGothic.ttf",
    # Windows
    "C:/Windows/Fonts/NanumGothic.ttf",
    "C:/Windows/Fonts/malgun.ttf",
]


def _find_korean_font() -> str:
    """Auto-detect a Korean font on the system."""
    for path in _FONT_SEARCH_PATHS:
        if Path(path).exists():
            return path

    raise FileNotFoundError(
        "Korean font not found. Install NanumGothic:\n"
        "  macOS: brew install font-nanum-gothic\n"
        "  Ubuntu: sudo apt install fonts-nanum\n"
        "  Or pass font_path explicitly to WordCloudGenerator()"
    )


class WordCloudGenerator:
    """Generates word clouds with Korean font and sector-specific colors."""

    SECTOR_COLORMAPS = {
        "public": "Blues",
        "manufacturing": "Oranges",
        "it": "Greens",
    }

    def __init__(self, font_path: str | None = None):
        self.font_path = font_path or _find_korean_font()

    def generate(
        self,
        word_freq: dict[str, float],
        sector: str = "public",
        width: int = 800,
        height: int = 400,
        background_color: str = "white",
        max_words: int = 100,
    ) -> WordCloud:
        """Create a WordCloud from word frequency/TF-IDF scores.

        Args:
            word_freq: Dict of {word: score}.
            sector: Sector key for color scheme.
            width: Image width in pixels.
            height: Image height in pixels.
            background_color: Background color.
            max_words: Maximum number of words.
        """
        colormap = self.SECTOR_COLORMAPS.get(sector, "viridis")

        wc = WordCloud(
            font_path=self.font_path,
            width=width,
            height=height,
            background_color=background_color,
            colormap=colormap,
            max_words=max_words,
            prefer_horizontal=0.7,
            relative_scaling=0.5,
        )

        wc.generate_from_frequencies(word_freq)
        return wc

    def generate_from_tfidf(
        self,
        tfidf_scores: dict[str, float],
        sector: str = "public",
        **kwargs,
    ) -> WordCloud:
        """Generate word cloud weighted by TF-IDF scores (not raw frequency)."""
        # Filter out zero/negative scores
        positive_scores = {k: v for k, v in tfidf_scores.items() if v > 0}
        return self.generate(positive_scores, sector=sector, **kwargs)

    def save(
        self,
        wc: WordCloud,
        filename: str,
        output_dir: Path | None = None,
        dpi: int = 300,
    ) -> Path:
        """Save word cloud as PNG."""
        output_dir = output_dir or FIGURES_DIR
        output_dir.mkdir(parents=True, exist_ok=True)
        filepath = output_dir / filename

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        fig.savefig(filepath, dpi=dpi, bbox_inches="tight", facecolor="white")
        plt.close(fig)

        return filepath

    def generate_comparison(
        self,
        sector_word_freqs: dict[str, dict[str, float]],
        title: str = "부문별 AI-고용 키워드 Word Cloud",
    ) -> Path:
        """Create a 1x3 comparison figure with all three sectors.

        Args:
            sector_word_freqs: {sector_key: {word: tfidf_score}}.
            title: Figure title.

        Returns:
            Path to saved figure.
        """
        sectors = list(sector_word_freqs.keys())
        n = len(sectors)

        fig, axes = plt.subplots(1, n, figsize=(6 * n, 5))
        if n == 1:
            axes = [axes]

        for ax, sector in zip(axes, sectors):
            wc = self.generate_from_tfidf(
                sector_word_freqs[sector], sector=sector
            )
            ax.imshow(wc, interpolation="bilinear")
            ax.set_title(
                SECTORS.get(sector, {}).get("name", sector),
                fontsize=14,
                fontweight="bold",
            )
            ax.axis("off")

        fig.suptitle(title, fontsize=16, fontweight="bold", y=1.02)
        fig.tight_layout()

        filepath = FIGURES_DIR / "wordcloud_comparison.png"
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(filepath, dpi=300, bbox_inches="tight", facecolor="white")
        plt.close(fig)

        return filepath

    def generate_temporal(
        self,
        period_word_freqs: dict[str, dict[str, float]],
        sector: str = "public",
        title: str | None = None,
    ) -> Path:
        """Create a grid of word clouds showing temporal evolution.

        Args:
            period_word_freqs: {period_label: {word: score}}.
            sector: Sector key for color scheme.
            title: Figure title.
        """
        periods = sorted(period_word_freqs.keys())
        n = len(periods)
        cols = min(n, 3)
        rows = (n + cols - 1) // cols

        fig, axes = plt.subplots(rows, cols, figsize=(6 * cols, 4 * rows))
        if rows == 1 and cols == 1:
            axes = [[axes]]
        elif rows == 1:
            axes = [axes]
        elif cols == 1:
            axes = [[ax] for ax in axes]

        sector_name = SECTORS.get(sector, {}).get("name", sector)
        if title is None:
            title = f"{sector_name} 부문 시기별 키워드 변화"

        for idx, period in enumerate(periods):
            r, c = divmod(idx, cols)
            ax = axes[r][c]
            wc = self.generate_from_tfidf(
                period_word_freqs[period], sector=sector, width=600, height=300
            )
            ax.imshow(wc, interpolation="bilinear")
            ax.set_title(str(period), fontsize=12)
            ax.axis("off")

        # Hide empty subplots
        for idx in range(n, rows * cols):
            r, c = divmod(idx, cols)
            axes[r][c].axis("off")

        fig.suptitle(title, fontsize=14, fontweight="bold", y=1.02)
        fig.tight_layout()

        filepath = FIGURES_DIR / f"wordcloud_temporal_{sector}.png"
        FIGURES_DIR.mkdir(parents=True, exist_ok=True)
        fig.savefig(filepath, dpi=300, bbox_inches="tight", facecolor="white")
        plt.close(fig)

        return filepath
