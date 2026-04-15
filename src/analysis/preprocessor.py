"""Korean NLP preprocessor for text analysis.

Supports Mecab (preferred, faster) with automatic Okt fallback.
"""

import re
from pathlib import Path

import pandas as pd

_STOPWORDS_PATH = Path(__file__).parent / "stopwords_ko.txt"


def _load_stopwords(path: Path = _STOPWORDS_PATH) -> set[str]:
    """Load stopwords from file, ignoring comments and empty lines."""
    stopwords = set()
    if not path.exists():
        return stopwords
    for line in path.read_text(encoding="utf-8").splitlines():
        word = line.strip()
        if word and not word.startswith("#"):
            stopwords.add(word)
    return stopwords


class KoreanPreprocessor:
    """Korean text preprocessor with morphological analysis and stopword filtering."""

    def __init__(self, analyzer: str = "auto"):
        """Initialize with the specified analyzer.

        Args:
            analyzer: "mecab", "okt", or "auto" (try Mecab first, fallback to Okt).
        """
        self.analyzer_name = analyzer
        self._analyzer = self._load_analyzer(analyzer)
        self.stopwords = _load_stopwords()

    def _load_analyzer(self, analyzer: str):
        """Load the morphological analyzer."""
        if analyzer in ("mecab", "auto"):
            try:
                from konlpy.tag import Mecab
                self.analyzer_name = "mecab"
                print("[Preprocessor] Using Mecab analyzer")
                return Mecab()
            except Exception:
                if analyzer == "mecab":
                    raise
                print("[Preprocessor] Mecab not available, falling back to Okt")

        from konlpy.tag import Okt
        self.analyzer_name = "okt"
        print("[Preprocessor] Using Okt analyzer")
        return Okt()

    def extract_nouns(self, text: str) -> list[str]:
        """Extract nouns from Korean text."""
        if not text or not isinstance(text, str):
            return []
        text = self._clean_text(text)
        return self._analyzer.nouns(text)

    def tokenize(self, text: str) -> list[tuple[str, str]]:
        """Full POS tagging. Returns list of (word, pos) tuples."""
        if not text or not isinstance(text, str):
            return []
        text = self._clean_text(text)
        return self._analyzer.pos(text)

    def remove_stopwords(self, tokens: list[str]) -> list[str]:
        """Remove stopwords from token list."""
        return [t for t in tokens if t not in self.stopwords]

    def filter_by_length(self, tokens: list[str], min_len: int = 2) -> list[str]:
        """Remove tokens shorter than min_len characters."""
        return [t for t in tokens if len(t) >= min_len]

    def preprocess_document(self, text: str) -> list[str]:
        """Full preprocessing pipeline for a single document.

        Steps: clean → extract nouns → remove stopwords → filter by length.
        """
        nouns = self.extract_nouns(text)
        nouns = self.remove_stopwords(nouns)
        nouns = self.filter_by_length(nouns, min_len=2)
        return nouns

    def preprocess_corpus(
        self,
        df: pd.DataFrame,
        text_column: str = "body",
    ) -> pd.DataFrame:
        """Apply preprocessing to an entire DataFrame.

        Adds 'tokens' (list) and 'tokens_joined' (space-separated string) columns.
        """
        result = df.copy()
        result["tokens"] = result[text_column].apply(self.preprocess_document)
        result["tokens_joined"] = result["tokens"].apply(lambda t: " ".join(t))
        return result

    @staticmethod
    def _clean_text(text: str) -> str:
        """Basic text cleaning: remove URLs, emails, special chars."""
        # Remove URLs
        text = re.sub(r"https?://\S+", "", text)
        # Remove email addresses
        text = re.sub(r"\S+@\S+\.\S+", "", text)
        # Remove HTML tags
        text = re.sub(r"<[^>]+>", "", text)
        # Remove special characters but keep Korean, English, numbers, spaces
        text = re.sub(r"[^\w\s가-힣a-zA-Z0-9]", " ", text)
        # Collapse whitespace
        text = re.sub(r"\s+", " ", text).strip()
        return text
