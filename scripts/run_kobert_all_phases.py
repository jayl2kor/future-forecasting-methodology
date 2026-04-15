"""Run KoBERT sentiment analysis on ALL phases (85,661 articles)."""
import sys, warnings, time
warnings.filterwarnings('ignore')
sys.path.insert(0, '.')

import numpy as np
import pandas as pd
from pathlib import Path
from src.config import DATA_PROCESSED_DIR
from src.analysis.kobert_sentiment import KoBERTSentiment

OUT = DATA_PROCESSED_DIR
print('=== All Phases KoBERT Sentiment Analysis ===')

df = pd.read_csv(DATA_PROCESSED_DIR / 'corpus_all.csv')
df = df.dropna(subset=['tokens_joined', 'phase', 'body']).reset_index(drop=True)
print(f'Total articles: {len(df):,}')

# Check if Phase 4 already done — skip if so
p4_path = DATA_PROCESSED_DIR / 'phase4_kobert_sentiment.csv'

# Load classifier
print('\n[1/2] Loading KoBERT model...')
t0 = time.time()
classifier = KoBERTSentiment()
print(f'  Loaded in {time.time()-t0:.1f}s')

# Inference
print('\n[2/2] Predicting sentiment for all articles...')
t0 = time.time()
docs = df['body'].fillna('').tolist()
scores = classifier.predict_documents(
    docs, batch_size=64, max_length=256, chunks_per_doc=2, progress_every=4000,
)
total = time.time() - t0
print(f'\nTotal: {total:.0f}s ({total/60:.1f}min), avg {len(docs)/total:.1f} docs/sec')

df['kobert_sentiment'] = scores
df[['date', 'sector', 'phase', 'title', 'kobert_sentiment']].to_csv(
    OUT / 'kobert_all_phases.csv', index=False, encoding='utf-8-sig'
)
print(f'Saved: kobert_all_phases.csv')

# Summary per phase × sector
print('\n=== Summary ===')
summary = df.groupby(['phase', 'sector'])['kobert_sentiment'].agg(['mean', 'std', 'count'])
print(summary)

summary.to_csv(OUT / 'kobert_phase_sector_summary.csv', encoding='utf-8-sig')
