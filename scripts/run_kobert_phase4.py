"""Run KoBERT sentiment analysis on Phase 4 articles."""
import sys, warnings, time
warnings.filterwarnings('ignore')
sys.path.insert(0, '.')

import numpy as np
import pandas as pd
from pathlib import Path
from src.config import DATA_PROCESSED_DIR
from src.analysis.kobert_sentiment import KoBERTSentiment, compute_keyword_sentiment

OUT_DIR = Path('data/processed')
OUT_DIR.mkdir(parents=True, exist_ok=True)

print('=== Phase 4 KoBERT Sentiment Analysis ===')

# Load corpus
print('\n[1/4] Loading corpus...')
df = pd.read_csv(DATA_PROCESSED_DIR / 'corpus_all.csv')
df = df.dropna(subset=['tokens_joined', 'phase', 'body'])
phase4_df = df[df['phase'] == 'Phase 4: AI Agent 시대'].reset_index(drop=True)
print(f'  Phase 4: {len(phase4_df):,} articles')

# Load classifier
print('\n[2/4] Loading KoBERT model...')
t0 = time.time()
classifier = KoBERTSentiment()
print(f'  Loaded in {time.time()-t0:.1f}s')

# Predict document-level sentiment
print('\n[3/4] Predicting document sentiment...')
t0 = time.time()

# Use article body directly (more context than just tokens)
docs = phase4_df['body'].fillna('').tolist()

scores = classifier.predict_documents(
    docs,
    batch_size=64,
    max_length=256,
    chunks_per_doc=2,
    progress_every=2000,
)

total_time = time.time() - t0
print(f'\n  Total inference time: {total_time:.0f}s ({total_time/60:.1f}min)')
print(f'  Avg: {len(docs)/total_time:.1f} docs/sec')

# Save document-level scores
phase4_df['kobert_sentiment'] = scores
phase4_df[['date', 'sector', 'title', 'kobert_sentiment']].to_csv(
    OUT_DIR / 'phase4_kobert_sentiment.csv', index=False, encoding='utf-8-sig'
)
print(f'  Saved: phase4_kobert_sentiment.csv')

# Summary
print('\n[4/4] Summary by sector:')
for sector in ['public', 'manufacturing', 'it']:
    sdf = phase4_df[phase4_df['sector'] == sector]
    if len(sdf) > 0:
        mean_s = sdf['kobert_sentiment'].mean()
        pos_pct = (sdf['kobert_sentiment'] > 0.2).mean() * 100
        neg_pct = (sdf['kobert_sentiment'] < -0.2).mean() * 100
        print(f'  {sector}: n={len(sdf):,}, mean={mean_s:+.3f}, '
              f'pos={pos_pct:.1f}%, neg={neg_pct:.1f}%')

print(f'\nOverall Phase 4 sentiment: {scores.mean():+.3f}')
print('Done!')
