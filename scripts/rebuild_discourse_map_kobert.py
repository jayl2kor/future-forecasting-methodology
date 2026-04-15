"""Rebuild Phase 4 discourse map using KoBERT sentiment scores."""
import sys, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, '.')

import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx
from collections import Counter
from itertools import combinations
from sklearn.feature_extraction.text import TfidfVectorizer
from pathlib import Path
from src.config import DATA_PROCESSED_DIR, FIGURES_DIR, TABLES_DIR

matplotlib.rcParams['font.family'] = 'AppleGothic'
matplotlib.rcParams['axes.unicode_minus'] = False

# Same filters as before
EXCLUDE = {
    '이재명', '윤석열', '트럼프', '문재인', '대통령', '민주당', '국민의힘',
    '후보', '대선', '지방선거', '선거', '국회', '의원', '장관', '시장', '도지사',
    '이준석', '한덕수', '정치', '정당',
    '광주', '서울', '부산', '대구', '울산', '인천', '경기도', '전남', '전북',
    '충남', '충북', '강원', '제주', '경남', '경북', '대전', '세종',
    '수원', '고양', '성남', '용인', '아산', '천안', '창원', '포항', '여수',
    '화순', '목포', '군산', '구미', '울주', '김포', '화성',
    '시간', '현지', '지난', '당시', '이번', '주요', '최근', '향후',
    '발표', '개최', '체결', '지난해', '올해', '내년',
    '코로나', '코로나19', '팬데믹',
    '기자', '뉴스', '연합뉴스', '특파원',
    '국민', '정부', '국가', '국내', '국외', '세계', '한국',
    '오늘', '내일', '어제',
    '지역', '도시', '충남도', '한국형', '파이',
}

FUTURE_SEED = {
    'AI', '인공지능', '자동화', '로봇', '머신러닝', '딥러닝', '챗GPT',
    '인재', '교육', '전환', '혁신', '채용', '일자리', '인력', '고용',
    '스마트', '디지털', '제조', '반도체', '투자', '스타트업', '플랫폼',
    '데이터', '청년', '미래', '역량', '전문', '융합', '기술', '산업',
    '개발자', '소프트웨어', '스마트팩토리', '자율', '생산',
    '에너지', '탄소', '친환경', '바이오', '메타버스',
    '일자리박람회', '재교육', '리스킬링', '업스킬링',
}

POS = {'성장','혁신','기회','발전','향상','확대','지원','협력','양성','육성','창출','활성화',
       '선도','강화','도약','진출','성과','우수','체결','협약','출시','수상','달성','돌파',
       '최고','최초','최대','긍정','개선','증대','활발','활약','성공','안정','기대','환영',
       '유망','확산','효율','효과','우위','극복','완화','구축','정상'}
NEG = {'위기','실업','감소','축소','불안','대체','위협','해고','폐업','격차','소외','갈등',
       '부족','하락','침체','우려','피해','리스크','불황','붕괴','논란','반발','문제','지연',
       '실패','부작용','악화','정체','혼란','한계','비판','갑론','사임','사퇴','파업','부진',
       '우울','폭락','쇼크','긴장','타격','취소','중단','위축','악재','공포','충격'}


def compute_keyword_kobert_sentiment(df, doc_sentiments, keywords, min_docs=15):
    """For each keyword, compute mean KoBERT sentiment of articles containing it."""
    tokens_list = [set(t.split()) if isinstance(t, str) else set()
                   for t in df['tokens_joined'].values]
    result = {}
    for kw in keywords:
        mask = np.array([kw in tokens for tokens in tokens_list])
        count = int(mask.sum())
        if count < min_docs:
            result[kw] = 0.0
            continue
        result[kw] = float(np.mean(doc_sentiments[mask]))
    return result


def sentiment_to_color(score, max_score=0.6):
    normalized = np.clip(score / max_score, -1, 1)
    if normalized > 0.1:
        intensity = min(normalized, 1.0)
        return (0.12, 0.47, 0.71, 0.45 + intensity * 0.45)
    elif normalized < -0.1:
        intensity = min(abs(normalized), 1.0)
        return (0.89, 0.10, 0.11, 0.45 + intensity * 0.45)
    else:
        return (0.6, 0.6, 0.6, 0.55)


def build_kobert_network(phase_df, doc_sentiments, top_n=45, min_cooccur_ratio=0.008):
    docs = phase_df['tokens_joined'].dropna()
    vec = TfidfVectorizer(max_features=800, min_df=max(len(docs)//300, 5),
                          max_df=0.85, ngram_range=(1, 1), sublinear_tf=True)
    tfidf_matrix = vec.fit_transform(docs)
    features = vec.get_feature_names_out()
    mean_tfidf = tfidf_matrix.mean(axis=0).A1

    lexicon = POS | NEG
    scored = []
    for i, term in enumerate(features):
        if term in EXCLUDE or term in lexicon or len(term) < 2:
            continue
        boost = 1.5 if term in FUTURE_SEED else 1.0
        scored.append((term, mean_tfidf[i] * boost, mean_tfidf[i]))
    scored.sort(key=lambda x: x[1], reverse=True)

    top_terms = [t for t, _, _ in scored[:top_n]]
    tfidf_scores = {t: real for t, _, real in scored[:top_n]}

    # KoBERT sentiment per keyword
    sentiment_scores = compute_keyword_kobert_sentiment(phase_df, doc_sentiments, top_terms)

    # Co-occurrence
    cooccur = Counter()
    doc_count = Counter()
    top_set = set(top_terms)
    for doc in docs:
        if not isinstance(doc, str): continue
        tokens = set(doc.split()) & top_set
        for t in tokens: doc_count[t] += 1
        for w1, w2 in combinations(sorted(tokens), 2):
            cooccur[(w1, w2)] += 1

    min_cooccur = max(int(len(docs) * min_cooccur_ratio), 5)
    G = nx.Graph()
    for term in top_terms:
        G.add_node(term,
                   sentiment=sentiment_scores.get(term, 0),
                   tfidf=tfidf_scores.get(term, 0),
                   freq=doc_count.get(term, 0))
    for (w1, w2), count in cooccur.items():
        if count >= min_cooccur:
            pmi = count / np.sqrt(doc_count[w1] * doc_count[w2])
            G.add_edge(w1, w2, weight=count, strength=pmi)

    G.remove_nodes_from([n for n in list(G.nodes()) if G.degree(n) == 0])
    if len(G.nodes()) > 0:
        comps = list(nx.connected_components(G))
        if len(comps) > 1:
            G = G.subgraph(max(comps, key=len)).copy()
    return G


def draw_map(G, ax, title):
    if len(G.nodes()) < 2:
        ax.text(0.5, 0.5, 'N/A', ha='center', va='center'); ax.axis('off'); return
    try:
        pos = nx.kamada_kawai_layout(G, weight='strength')
    except Exception:
        pos = nx.spring_layout(G, k=0.8, iterations=200, seed=42, weight='strength')

    tfidfs = [G.nodes[n]['tfidf'] for n in G.nodes()]
    max_t = max(tfidfs) if tfidfs else 1
    node_sizes = [max(t / max_t * 3200, 500) for t in tfidfs]

    sentiments = [G.nodes[n]['sentiment'] for n in G.nodes()]
    max_abs = max(max(abs(s) for s in sentiments) if sentiments else 0.5, 0.3)
    node_colors = [sentiment_to_color(G.nodes[n]['sentiment'], max_abs) for n in G.nodes()]

    strengths = [G[u][v]['strength'] for u, v in G.edges()]
    max_s = max(strengths) if strengths else 1
    for (u, v) in G.edges():
        s = G[u][v]['strength']
        width = s / max_s * 3.5 + 0.3
        alpha = min(s / max_s * 0.55 + 0.1, 0.55)
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                color='#999', linewidth=width, alpha=alpha, zorder=1)

    for node, size, color in zip(G.nodes(), node_sizes, node_colors):
        ax.scatter(pos[node][0], pos[node][1], s=size,
                   color=color, edgecolors='white', linewidths=1.8, zorder=3)

    for node in G.nodes():
        sent = G.nodes[node]['sentiment']
        t = G.nodes[node]['tfidf']
        fs = 12 if t > np.mean(tfidfs) else 10
        fw = 'bold' if abs(sent) > 0.15 else 'normal'
        ax.text(pos[node][0], pos[node][1], node, ha='center', va='center',
                fontsize=fs, fontweight=fw, color='#1a1a2e', zorder=4)
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.axis('off')


def legend(fig):
    elements = [
        mpatches.Patch(facecolor=(0.12, 0.47, 0.71, 0.9), label='강한 긍정'),
        mpatches.Patch(facecolor=(0.12, 0.47, 0.71, 0.55), label='약한 긍정'),
        mpatches.Patch(facecolor=(0.6, 0.6, 0.6, 0.55), label='중립'),
        mpatches.Patch(facecolor=(0.89, 0.10, 0.11, 0.55), label='약한 부정'),
        mpatches.Patch(facecolor=(0.89, 0.10, 0.11, 0.9), label='강한 부정'),
    ]
    fig.legend(handles=elements, loc='lower center', ncol=5,
               fontsize=11, frameon=False, bbox_to_anchor=(0.5, -0.01))


# ============================================================
print('=== Rebuilding Phase 4 Discourse Map with KoBERT Sentiment ===')

# Load
corpus_df = pd.read_csv(DATA_PROCESSED_DIR / 'corpus_all.csv')
corpus_df = corpus_df.dropna(subset=['tokens_joined', 'phase', 'body'])
phase4_df = corpus_df[corpus_df['phase'] == 'Phase 4: AI Agent 시대'].reset_index(drop=True)

kobert_df = pd.read_csv(DATA_PROCESSED_DIR / 'phase4_kobert_sentiment.csv')
print(f'Phase 4 articles: {len(phase4_df)}, KoBERT scores: {len(kobert_df)}')

# Align by date + title (they should match by order)
assert len(phase4_df) == len(kobert_df), f'Length mismatch: {len(phase4_df)} vs {len(kobert_df)}'
doc_sentiments = kobert_df['kobert_sentiment'].values

print(f'\nDocument sentiment stats:')
print(f'  Mean: {doc_sentiments.mean():+.3f}')
print(f'  Std: {doc_sentiments.std():.3f}')
print(f'  Positive (>0.2): {(doc_sentiments > 0.2).mean()*100:.1f}%')
print(f'  Negative (<-0.2): {(doc_sentiments < -0.2).mean()*100:.1f}%')

# Overall Phase 4 map
print('\n=== Phase 4 Full Map (KoBERT) ===')
fig, ax = plt.subplots(figsize=(18, 14))
G4 = build_kobert_network(phase4_df, doc_sentiments, top_n=45)
draw_map(G4, ax, 'Phase 4: AI Agent 시대 담론지도 (KoBERT 기반, 2025.07~2026.04)')
pn = sum(1 for n in G4.nodes() if G4.nodes[n]['sentiment'] > 0.1)
nn = sum(1 for n in G4.nodes() if G4.nodes[n]['sentiment'] < -0.1)
print(f'Nodes: {len(G4.nodes())}, Edges: {len(G4.edges())}, +{pn}/-{nn}')

items = sorted([(n, G4.nodes[n]['sentiment'], G4.nodes[n]['tfidf']) for n in G4.nodes()],
               key=lambda x: x[1])
print(f'Top negative: {[(t, round(s,3)) for t, s, _ in items[:8]]}')
print(f'Top positive: {[(t, round(s,3)) for t, s, _ in items[-8:][::-1]]}')

legend(fig)
plt.tight_layout()
fig.savefig(FIGURES_DIR / 'discourse_map_phase4_kobert.png', dpi=250, bbox_inches='tight')
plt.close()
print('Saved: discourse_map_phase4_kobert.png')

# Save data
p4_data = [{'term': n, 'sentiment': G4.nodes[n]['sentiment'],
            'tfidf': G4.nodes[n]['tfidf'], 'freq': G4.nodes[n]['freq'],
            'degree': G4.degree(n)} for n in G4.nodes()]
pd.DataFrame(p4_data).sort_values('sentiment').to_csv(
    TABLES_DIR / 'discourse_map_phase4_kobert.csv', index=False, encoding='utf-8-sig')

# Sector-level maps for Phase 4
print('\n=== Phase 4 Sector Maps (KoBERT) ===')
fig, axes = plt.subplots(1, 3, figsize=(26, 10))
sector_names = {'public': '공공', 'manufacturing': '제조업', 'it': 'IT'}
for ax, sector in zip(axes, ['public', 'manufacturing', 'it']):
    smask = phase4_df['sector'] == sector
    sdf = phase4_df[smask].reset_index(drop=True)
    sdocs = doc_sentiments[smask.values]
    G = build_kobert_network(sdf, sdocs, top_n=32)
    draw_map(G, ax, f'{sector_names[sector]} 부문 (Phase 4, KoBERT)')
    print(f'  {sector_names[sector]}: {len(G.nodes())} nodes, '
          f'mean_sent={sdocs.mean():+.3f}')

fig.suptitle('Phase 4 부문별 담론지도 (KoBERT, 파랑=긍정, 빨강=부정)',
             fontsize=16, fontweight='bold', y=1.02)
legend(fig)
plt.tight_layout()
fig.savefig(FIGURES_DIR / 'discourse_map_phase4_sector_kobert.png', dpi=250, bbox_inches='tight')
plt.close()
print('Saved: discourse_map_phase4_sector_kobert.png')

print('\nDone!')
