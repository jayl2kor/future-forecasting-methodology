"""Build discourse maps for all 4 phases using KoBERT sentiment."""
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
from src.config import DATA_PROCESSED_DIR, FIGURES_DIR, TABLES_DIR

matplotlib.rcParams['font.family'] = 'AppleGothic'
matplotlib.rcParams['axes.unicode_minus'] = False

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
    '코로나', '코로나19', '팬데믹', '기자', '뉴스', '연합뉴스', '특파원',
    '국민', '정부', '국가', '국내', '국외', '세계', '한국',
    '오늘', '내일', '어제', '지역', '도시', '충남도', '한국형', '파이',
}
FUTURE_SEED = {
    'AI', '인공지능', '자동화', '로봇', '인재', '교육', '전환', '혁신',
    '채용', '일자리', '인력', '고용', '스마트', '디지털', '제조', '반도체',
    '투자', '스타트업', '플랫폼', '데이터', '청년', '미래', '역량', '전문',
    '융합', '기술', '산업', '개발자', '소프트웨어', '생산', '에너지',
}
POS = {'성장','혁신','기회','발전','향상','확대','지원','협력','양성','육성','창출','활성화',
       '선도','강화','도약','진출','성과','우수','체결','협약','출시','수상','달성','돌파',
       '최고','최초','최대','긍정','개선','증대','활발','활약','성공','안정','기대','환영',
       '유망','확산','효율','효과','우위','극복','완화','구축','정상'}
NEG = {'위기','실업','감소','축소','불안','대체','위협','해고','폐업','격차','소외','갈등',
       '부족','하락','침체','우려','피해','리스크','불황','붕괴','논란','반발','문제','지연',
       '실패','부작용','악화','정체','혼란','한계','비판','갑론','사임','사퇴','파업','부진',
       '우울','폭락','쇼크','긴장','타격','취소','중단','위축','악재','공포','충격'}


def compute_relative_sentiment(tokens_list, doc_sentiments, keywords, baseline_mean, baseline_std, min_docs=15):
    result, raw = {}, {}
    for kw in keywords:
        mask = np.array([kw in tokens for tokens in tokens_list])
        count = int(mask.sum())
        if count < min_docs:
            result[kw] = 0.0
            raw[kw] = 0.0
            continue
        m = float(np.mean(doc_sentiments[mask]))
        raw[kw] = m
        result[kw] = (m - baseline_mean) / max(baseline_std, 1e-6)
    return result, raw


def sentiment_to_color(score, max_score=1.0):
    n = np.clip(score / max_score, -1, 1)
    if n > 0.08:
        i = min(abs(n), 1.0)
        return (0.12, 0.47, 0.71, 0.45 + i * 0.45)
    elif n < -0.08:
        i = min(abs(n), 1.0)
        return (0.89, 0.10, 0.11, 0.45 + i * 0.45)
    else:
        return (0.6, 0.6, 0.6, 0.55)


def build_network(df, doc_sents, top_n=40, min_cooccur_ratio=0.008,
                  baseline_mean=None, baseline_std=None):
    docs_tokens = df['tokens_joined'].fillna('').tolist()
    tokens_list = [set(t.split()) if isinstance(t, str) else set() for t in docs_tokens]

    if baseline_mean is None:
        baseline_mean = float(np.mean(doc_sents))
    if baseline_std is None:
        baseline_std = float(np.std(doc_sents))

    # TF-IDF
    vec = TfidfVectorizer(max_features=800, min_df=max(len(docs_tokens)//300, 5),
                          max_df=0.85, ngram_range=(1, 1), sublinear_tf=True)
    tfidf_matrix = vec.fit_transform([d for d in docs_tokens])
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

    rel, raw = compute_relative_sentiment(tokens_list, doc_sents, top_terms,
                                          baseline_mean, baseline_std)

    # Co-occurrence
    cooccur = Counter()
    doc_count = Counter()
    top_set = set(top_terms)
    for tokens in tokens_list:
        common = tokens & top_set
        for t in common: doc_count[t] += 1
        for w1, w2 in combinations(sorted(common), 2):
            cooccur[(w1, w2)] += 1

    min_cooccur = max(int(len(docs_tokens) * min_cooccur_ratio), 5)
    G = nx.Graph()
    for term in top_terms:
        G.add_node(term, sentiment=rel.get(term, 0),
                   raw_sentiment=raw.get(term, 0),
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
    node_sizes = [max(t / max_t * 2800, 400) for t in tfidfs]

    sentiments = [G.nodes[n]['sentiment'] for n in G.nodes()]
    max_abs = max(max(abs(s) for s in sentiments) if sentiments else 1, 0.5)
    node_colors = [sentiment_to_color(G.nodes[n]['sentiment'], max_abs) for n in G.nodes()]

    strengths = [G[u][v]['strength'] for u, v in G.edges()]
    max_s = max(strengths) if strengths else 1
    for (u, v) in G.edges():
        s = G[u][v]['strength']
        w = s / max_s * 3.0 + 0.3
        a = min(s / max_s * 0.5 + 0.1, 0.5)
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                color='#999', linewidth=w, alpha=a, zorder=1)

    for node, size, color in zip(G.nodes(), node_sizes, node_colors):
        ax.scatter(pos[node][0], pos[node][1], s=size,
                   color=color, edgecolors='white', linewidths=1.5, zorder=3)
    for node in G.nodes():
        sent = G.nodes[node]['sentiment']
        t = G.nodes[node]['tfidf']
        fs = 11 if t > np.mean(tfidfs) else 9
        fw = 'bold' if abs(sent) > 0.5 else 'normal'
        ax.text(pos[node][0], pos[node][1], node, ha='center', va='center',
                fontsize=fs, fontweight=fw, color='#1a1a2e', zorder=4)
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.axis('off')


def legend(fig):
    elements = [
        mpatches.Patch(facecolor=(0.12, 0.47, 0.71, 0.9), label='강한 긍정 (평균 대비)'),
        mpatches.Patch(facecolor=(0.12, 0.47, 0.71, 0.55), label='약한 긍정'),
        mpatches.Patch(facecolor=(0.6, 0.6, 0.6, 0.55), label='평균 수준'),
        mpatches.Patch(facecolor=(0.89, 0.10, 0.11, 0.55), label='약한 부정'),
        mpatches.Patch(facecolor=(0.89, 0.10, 0.11, 0.9), label='강한 부정 (평균 대비)'),
    ]
    fig.legend(handles=elements, loc='lower center', ncol=5,
               fontsize=11, frameon=False, bbox_to_anchor=(0.5, -0.01))


# Load
print('=== Loading data ===')
corpus_df = pd.read_csv(DATA_PROCESSED_DIR / 'corpus_all.csv')
corpus_df = corpus_df.dropna(subset=['tokens_joined', 'phase', 'body']).reset_index(drop=True)
kobert_df = pd.read_csv(DATA_PROCESSED_DIR / 'kobert_all_phases.csv')
print(f'Corpus: {len(corpus_df)}, KoBERT: {len(kobert_df)}')
assert len(corpus_df) == len(kobert_df)

corpus_df['kobert_sentiment'] = kobert_df['kobert_sentiment'].values
doc_sent_all = corpus_df['kobert_sentiment'].values

# Global baseline across all phases
global_mean = float(np.mean(doc_sent_all))
global_std = float(np.std(doc_sent_all))
print(f'Global baseline: mean={global_mean:+.3f}, std={global_std:.3f}')

PHASES = ['Phase 1: AI 이전', 'Phase 2: 생성형 AI 등장',
          'Phase 3: AI 도입 초기', 'Phase 4: AI Agent 시대']
PHASE_SHORT = ['P1: AI 이전 (2020~2022)', 'P2: 생성형 AI (2022~2023)',
               'P3: AI 도입 (2024~2025)', 'P4: AI Agent (2025~2026)']

# Per-phase baselines
print('\n=== Per-phase baselines ===')
phase_stats = []
for phase in PHASES:
    mask = (corpus_df['phase'] == phase).values
    s = doc_sent_all[mask]
    m = float(np.mean(s))
    sd = float(np.std(s))
    pos_pct = (s > 0.2).mean() * 100
    neg_pct = (s < -0.2).mean() * 100
    phase_stats.append({'phase': phase, 'mean': m, 'std': sd,
                        'pos_pct': pos_pct, 'neg_pct': neg_pct, 'n': int(mask.sum())})
    print(f'  {phase}: n={mask.sum():,}, mean={m:+.3f}, pos={pos_pct:.1f}%, neg={neg_pct:.1f}%')

pd.DataFrame(phase_stats).to_csv(TABLES_DIR / 'kobert_phase_stats.csv', index=False, encoding='utf-8-sig')

# ============================================================
# 1. 4-Phase grid with GLOBAL baseline (compares phases directly)
# ============================================================
print('\n=== 1. 4-Phase grid (global baseline) ===')
fig, axes = plt.subplots(2, 2, figsize=(22, 20))
for idx, (phase, ps) in enumerate(zip(PHASES, PHASE_SHORT)):
    ax = axes[idx // 2][idx % 2]
    mask = (corpus_df['phase'] == phase).values
    pdf = corpus_df[mask].reset_index(drop=True)
    psents = doc_sent_all[mask]
    G = build_network(pdf, psents, top_n=35,
                      baseline_mean=global_mean, baseline_std=global_std)
    phase_mean = np.mean(psents)
    draw_map(G, ax, f'{ps}\n(평균 감성: {phase_mean:+.3f}, 전체 평균 대비)')
    pn = sum(1 for n in G.nodes() if G.nodes[n]['sentiment'] > 0.1)
    nn = sum(1 for n in G.nodes() if G.nodes[n]['sentiment'] < -0.1)
    print(f'  {ps}: +{pn}/-{nn}')

fig.suptitle('Phase별 AI-고용 담론지도 (KoBERT, 전체 평균 대비)',
             fontsize=16, fontweight='bold', y=1.01)
legend(fig)
plt.tight_layout()
fig.savefig(FIGURES_DIR / 'discourse_map_all_phases_kobert_global.png', dpi=250, bbox_inches='tight')
plt.close()
print('  Saved: discourse_map_all_phases_kobert_global.png')

# ============================================================
# 2. 4-Phase grid with PHASE-LOCAL baseline (intra-phase comparison)
# ============================================================
print('\n=== 2. 4-Phase grid (phase-local baseline) ===')
fig, axes = plt.subplots(2, 2, figsize=(22, 20))
for idx, (phase, ps) in enumerate(zip(PHASES, PHASE_SHORT)):
    ax = axes[idx // 2][idx % 2]
    mask = (corpus_df['phase'] == phase).values
    pdf = corpus_df[mask].reset_index(drop=True)
    psents = doc_sent_all[mask]
    G = build_network(pdf, psents, top_n=35)  # local baseline
    draw_map(G, ax, f'{ps}\n(Phase 내 평균 대비 상대 감성)')
    pn = sum(1 for n in G.nodes() if G.nodes[n]['sentiment'] > 0.1)
    nn = sum(1 for n in G.nodes() if G.nodes[n]['sentiment'] < -0.1)
    print(f'  {ps}: +{pn}/-{nn}')

fig.suptitle('Phase별 AI-고용 담론지도 (KoBERT, Phase 내부 기준)',
             fontsize=16, fontweight='bold', y=1.01)
legend(fig)
plt.tight_layout()
fig.savefig(FIGURES_DIR / 'discourse_map_all_phases_kobert_local.png', dpi=250, bbox_inches='tight')
plt.close()
print('  Saved: discourse_map_all_phases_kobert_local.png')

# ============================================================
# 3. Save per-phase keyword data (with relative sentiment vs global)
# ============================================================
print('\n=== 3. Saving keyword data per phase ===')
all_phase_data = []
for phase in PHASES:
    mask = (corpus_df['phase'] == phase).values
    pdf = corpus_df[mask].reset_index(drop=True)
    psents = doc_sent_all[mask]
    G = build_network(pdf, psents, top_n=50,
                      baseline_mean=global_mean, baseline_std=global_std)
    for n in G.nodes():
        all_phase_data.append({
            'phase': phase,
            'term': n,
            'rel_sentiment_z': G.nodes[n]['sentiment'],
            'raw_sentiment': G.nodes[n]['raw_sentiment'],
            'tfidf': G.nodes[n]['tfidf'],
            'freq': G.nodes[n]['freq'],
            'degree': G.degree(n),
        })
pd.DataFrame(all_phase_data).to_csv(
    TABLES_DIR / 'discourse_map_all_phases_kobert.csv', index=False, encoding='utf-8-sig'
)
print('  Saved: discourse_map_all_phases_kobert.csv')

print('\nDone!')
