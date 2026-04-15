"""TF-IDF analysis module for sector and temporal keyword comparison."""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.config import SECTORS


class TFIDFAnalyzer:
    """TF-IDF analysis for Korean text corpora."""

    def __init__(
        self,
        max_features: int = 500,
        min_df: int = 5,
        max_df: float = 0.85,
        ngram_range: tuple[int, int] = (1, 2),
        sublinear_tf: bool = True,
    ):
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            min_df=min_df,
            max_df=max_df,
            ngram_range=ngram_range,
            sublinear_tf=sublinear_tf,
        )
        self._tfidf_matrix = None
        self._feature_names = None
        self._doc_labels = None

    def fit_transform(
        self,
        corpus: pd.Series,
        labels: pd.Series | None = None,
    ) -> pd.DataFrame:
        """Fit TF-IDF vectorizer and return document-term matrix.

        Args:
            corpus: Series of space-joined token strings.
            labels: Optional document labels (e.g., sector names).

        Returns:
            DataFrame with terms as columns, documents as rows.
        """
        self._tfidf_matrix = self.vectorizer.fit_transform(corpus)
        self._feature_names = self.vectorizer.get_feature_names_out()
        self._doc_labels = labels

        return pd.DataFrame(
            self._tfidf_matrix.toarray(),
            columns=self._feature_names,
            index=labels if labels is not None else range(len(corpus)),
        )

    def get_top_terms(self, n: int = 30) -> pd.DataFrame:
        """Get top N terms by mean TF-IDF score across all documents.

        Returns:
            DataFrame with columns: term, mean_tfidf, doc_frequency.
        """
        if self._tfidf_matrix is None:
            raise RuntimeError("Call fit_transform() first")

        mean_scores = self._tfidf_matrix.mean(axis=0).A1
        doc_freq = (self._tfidf_matrix > 0).sum(axis=0).A1

        df = pd.DataFrame({
            "term": self._feature_names,
            "mean_tfidf": mean_scores,
            "doc_frequency": doc_freq,
        })

        return (
            df.sort_values("mean_tfidf", ascending=False)
            .head(n)
            .reset_index(drop=True)
        )

    def compare_sectors(
        self,
        sector_corpora: dict[str, str],
    ) -> pd.DataFrame:
        """Compare TF-IDF across sectors.

        Each sector's corpus is treated as a single document (concatenated).

        Args:
            sector_corpora: Dict of {sector_key: concatenated_tokens_string}.

        Returns:
            DataFrame with sectors as rows, terms as columns.
        """
        labels = pd.Series(list(sector_corpora.keys()))
        corpus = pd.Series(list(sector_corpora.values()))

        # Use lower min_df since we only have ~3 documents
        original_min_df = self.vectorizer.min_df
        self.vectorizer.min_df = 1
        result = self.fit_transform(corpus, labels)
        self.vectorizer.min_df = original_min_df

        return result

    def get_sector_top_terms(
        self,
        sector_corpora: dict[str, str],
        n: int = 20,
    ) -> dict[str, pd.DataFrame]:
        """Get top N distinctive terms for each sector.

        Args:
            sector_corpora: Dict of {sector_key: concatenated_tokens_string}.
            n: Number of top terms per sector.

        Returns:
            Dict of {sector_key: DataFrame with term and tfidf_score columns}.
        """
        matrix = self.compare_sectors(sector_corpora)
        result = {}

        for sector in matrix.index:
            scores = matrix.loc[sector].sort_values(ascending=False).head(n)
            result[sector] = pd.DataFrame({
                "term": scores.index,
                "tfidf_score": scores.values,
                "sector_name": SECTORS.get(sector, {}).get("name", sector),
            }).reset_index(drop=True)

        return result

    def compare_periods(
        self,
        corpus_df: pd.DataFrame,
        period_column: str = "year",
        text_column: str = "tokens_joined",
        n_top: int = 15,
    ) -> pd.DataFrame:
        """Track keyword changes over time periods.

        Groups documents by period, concatenates text, runs TF-IDF.

        Args:
            corpus_df: DataFrame with text and period columns.
            period_column: Column name for time period.
            text_column: Column name for preprocessed text.
            n_top: Number of top terms per period.

        Returns:
            DataFrame with periods as rows, top terms as columns.
        """
        period_texts = (
            corpus_df.groupby(period_column)[text_column]
            .apply(lambda texts: " ".join(texts))
        )

        labels = period_texts.index.astype(str)
        corpus = period_texts.values

        original_min_df = self.vectorizer.min_df
        self.vectorizer.min_df = 1
        result = self.fit_transform(pd.Series(corpus), pd.Series(labels))
        self.vectorizer.min_df = original_min_df

        return result

    def to_heatmap_data(
        self,
        sector_corpora: dict[str, str],
        top_n: int = 20,
    ) -> pd.DataFrame:
        """Format sector comparison as a heatmap-ready DataFrame.

        Selects the top_n terms that have the highest variance across sectors
        (i.e., most distinctive terms).
        """
        matrix = self.compare_sectors(sector_corpora)

        # Select terms with highest cross-sector variance
        term_variance = matrix.var(axis=0).sort_values(ascending=False)
        top_terms = term_variance.head(top_n).index

        heatmap_df = matrix[top_terms].T
        heatmap_df.columns = [
            SECTORS.get(s, {}).get("name", s) for s in heatmap_df.columns
        ]

        return heatmap_df
