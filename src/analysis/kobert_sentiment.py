"""KoBERT-based sentiment analysis for Korean news articles.

Uses a pre-trained Korean sentiment model via HuggingFace transformers.
Optimized for Apple Silicon (MPS).
"""

import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer


# Preferred model: Korean news/finance sentiment (3-class: negative/neutral/positive)
# Fallback: binary sentiment on NSMC
MODEL_CANDIDATES = [
    "snunlp/KR-FinBert-SC",  # 3-class, Korean finance/news sentiment
    "matthewburke/korean_sentiment",  # binary sentiment, NSMC-trained
    "sangrimlee/bert-base-multilingual-cased-nsmc",  # multilingual NSMC fallback
]


def get_device() -> torch.device:
    """Return the best available device: MPS on Apple Silicon, CUDA, or CPU."""
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


class KoBERTSentiment:
    """KoBERT-based sentiment classifier for Korean text."""

    def __init__(self, model_name: str | None = None, device: str | None = None):
        self.device = torch.device(device) if device else get_device()
        print(f"[KoBERT] Using device: {self.device}")

        self.model_name = model_name or MODEL_CANDIDATES[0]
        self._load_model()

    def _load_model(self):
        """Load the tokenizer and model with automatic fallback."""
        last_err = None
        for name in [self.model_name] + [m for m in MODEL_CANDIDATES if m != self.model_name]:
            try:
                print(f"[KoBERT] Loading model: {name}")
                self.tokenizer = AutoTokenizer.from_pretrained(name)
                self.model = AutoModelForSequenceClassification.from_pretrained(name)
                self.model.to(self.device)
                self.model.eval()
                self.model_name = name
                self.num_labels = self.model.config.num_labels
                self.id2label = self.model.config.id2label
                print(f"[KoBERT] Loaded: {name} ({self.num_labels} classes)")
                print(f"[KoBERT] Labels: {self.id2label}")
                return
            except Exception as e:
                print(f"[KoBERT] Failed to load {name}: {e}")
                last_err = e
        raise RuntimeError(f"All candidate models failed. Last error: {last_err}")

    def _score_from_logits(self, logits: torch.Tensor) -> np.ndarray:
        """Convert logits to a single sentiment score in [-1, +1].

        3-class (NEG/NEU/POS): score = P(pos) - P(neg)
        2-class (NEG/POS): score = P(pos) - P(neg) = 2*P(pos) - 1
        """
        probs = torch.softmax(logits, dim=-1).cpu().numpy()
        labels_lower = [self.id2label[i].lower() for i in range(self.num_labels)]

        neg_idx, pos_idx = None, None
        for i, lb in enumerate(labels_lower):
            if any(k in lb for k in ("negative", "neg", "0", "부정")):
                neg_idx = i
            elif any(k in lb for k in ("positive", "pos", "1", "긍정")):
                pos_idx = i

        if neg_idx is None or pos_idx is None:
            # Fallback: assume index 0 = neg, last = pos
            neg_idx, pos_idx = 0, self.num_labels - 1

        return probs[:, pos_idx] - probs[:, neg_idx]

    @torch.no_grad()
    def predict_batch(self, texts: list[str], max_length: int = 256) -> np.ndarray:
        """Batch sentiment prediction. Returns scores in [-1, +1]."""
        # Truncate + pad
        enc = self.tokenizer(
            texts,
            truncation=True,
            padding=True,
            max_length=max_length,
            return_tensors="pt",
        ).to(self.device)
        outputs = self.model(**enc)
        return self._score_from_logits(outputs.logits)

    @torch.no_grad()
    def predict_documents(
        self,
        docs: list[str],
        batch_size: int = 32,
        max_length: int = 256,
        chunks_per_doc: int = 3,
        progress_every: int = 500,
    ) -> np.ndarray:
        """Predict sentiment for each document.

        For long documents: split into `chunks_per_doc` chunks, average scores.
        """
        n = len(docs)
        scores = np.zeros(n, dtype=np.float32)

        # Flatten to (doc_idx, chunk_idx, text)
        flat = []
        for i, doc in enumerate(docs):
            if not isinstance(doc, str) or len(doc.strip()) == 0:
                continue
            tokens = doc.split()
            chunk_size = max(len(tokens) // chunks_per_doc, 1)
            for c in range(chunks_per_doc):
                start = c * chunk_size
                end = start + chunk_size if c < chunks_per_doc - 1 else len(tokens)
                chunk = " ".join(tokens[start:end])
                if len(chunk) >= 10:  # skip tiny chunks
                    flat.append((i, chunk))
            if len(tokens) < chunks_per_doc * 5:
                # Short doc: just use the whole doc once
                flat.append((i, doc))

        # Deduplicate chunks per doc
        seen = set()
        unique_flat = []
        for i, chunk in flat:
            key = (i, chunk[:50])
            if key not in seen:
                seen.add(key)
                unique_flat.append((i, chunk))
        flat = unique_flat

        chunk_scores = np.zeros(len(flat), dtype=np.float32)
        start_time = time.time()

        for b_start in range(0, len(flat), batch_size):
            batch = flat[b_start : b_start + batch_size]
            batch_texts = [t for _, t in batch]
            batch_scores = self.predict_batch(batch_texts, max_length=max_length)
            chunk_scores[b_start : b_start + len(batch)] = batch_scores

            if (b_start // batch_size) % (progress_every // batch_size + 1) == 0:
                done = b_start + len(batch)
                elapsed = time.time() - start_time
                pct = done / len(flat) * 100
                eta = elapsed / max(done, 1) * (len(flat) - done)
                print(
                    f"[KoBERT] {done:,}/{len(flat):,} chunks ({pct:.1f}%) "
                    f"- {elapsed:.0f}s elapsed, ETA {eta:.0f}s"
                )

        # Aggregate chunks back to documents (mean)
        doc_chunk_scores: dict[int, list[float]] = {}
        for (doc_idx, _), score in zip(flat, chunk_scores):
            doc_chunk_scores.setdefault(doc_idx, []).append(float(score))

        for i in range(n):
            if i in doc_chunk_scores:
                scores[i] = np.mean(doc_chunk_scores[i])

        return scores


def compute_keyword_sentiment(
    df: pd.DataFrame,
    doc_sentiments: np.ndarray,
    keywords: list[str],
    min_docs: int = 10,
) -> dict[str, dict]:
    """Aggregate document-level sentiment by keyword.

    For each keyword, find all docs containing it and compute mean sentiment.
    """
    result = {}
    tokens_list = [
        set(t.split()) if isinstance(t, str) else set()
        for t in df["tokens_joined"].values
    ]

    for kw in keywords:
        mask = np.array([kw in tokens for tokens in tokens_list])
        count = int(mask.sum())
        if count < min_docs:
            result[kw] = {"sentiment": 0.0, "count": count, "std": 0.0}
            continue
        doc_scores = doc_sentiments[mask]
        result[kw] = {
            "sentiment": float(np.mean(doc_scores)),
            "count": count,
            "std": float(np.std(doc_scores)),
        }
    return result
