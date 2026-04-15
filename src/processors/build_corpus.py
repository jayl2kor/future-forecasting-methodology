"""Data processing pipeline: raw data → processed corpora.

Orchestrates loading, merging, preprocessing, and saving of all data.
"""

import pandas as pd

from src.analysis.preprocessor import KoreanPreprocessor
from src.collectors.bigkinds import BIGKindsLoader
from src.config import DATA_PROCESSED_DIR, DATA_RAW_DIR, SECTORS


def build_text_corpus(
    include_naver: bool = True,
    analyzer: str = "auto",
) -> pd.DataFrame:
    """Build the unified text corpus from all text sources.

    Steps:
    1. Load BIGKinds data (primary source)
    2. Optionally load Naver News data (supplementary)
    3. Deduplicate
    4. Preprocess with Korean NLP
    5. Save sector-specific and combined corpora

    Returns:
        Combined preprocessed DataFrame.
    """
    print("=" * 60)
    print("Building text corpus...")
    print("=" * 60)

    # 1. Load BIGKinds
    print("\n[1/4] Loading BIGKinds data...")
    loader = BIGKindsLoader()
    bigkinds_df = loader.build_corpus()

    if bigkinds_df.empty:
        print("  No BIGKinds data found. Place .xlsx files in:")
        for sector in SECTORS:
            print(f"    data/raw/bigkinds/{sector}/")
        print("  Download from: https://bigkinds.or.kr")
    else:
        print(f"  BIGKinds: {len(bigkinds_df)} articles loaded")

    # 2. Load Naver News (if available)
    naver_df = pd.DataFrame()
    if include_naver:
        print("\n[2/4] Loading Naver News data...")
        naver_dir = DATA_RAW_DIR / "naver"
        if naver_dir.exists():
            json_files = list(naver_dir.glob("*.json"))
            if json_files:
                frames = [pd.read_json(f) for f in json_files]
                naver_df = pd.concat(frames, ignore_index=True)
                # Rename description to body for consistent text column
                if "description" in naver_df.columns and "body" not in naver_df.columns:
                    naver_df = naver_df.rename(columns={"description": "body"})
                print(f"  Naver News: {len(naver_df)} articles loaded")
            else:
                print("  No Naver News data found")
        else:
            print("  Naver News directory not found")

    # 3. Merge and deduplicate
    print("\n[3/4] Merging and deduplicating...")
    frames = [df for df in [bigkinds_df, naver_df] if not df.empty]

    if not frames:
        print("  No text data available. Exiting.")
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)

    # Deduplicate by title + date
    if "title" in combined.columns and "date" in combined.columns:
        before = len(combined)
        combined = combined.drop_duplicates(subset=["title", "date"], keep="first")
        deduped = before - len(combined)
        if deduped > 0:
            print(f"  Removed {deduped} duplicates")

    print(f"  Total: {len(combined)} articles")
    for sector in SECTORS:
        count = len(combined[combined["sector"] == sector])
        print(f"    {SECTORS[sector]['name']}: {count}")

    # 4. Preprocess
    print("\n[4/4] Preprocessing Korean text...")
    preprocessor = KoreanPreprocessor(analyzer=analyzer)
    processed = preprocessor.preprocess_corpus(combined, text_column="body")

    # Save
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # Save sector-specific corpora
    for sector in SECTORS:
        sector_df = processed[processed["sector"] == sector]
        if not sector_df.empty:
            path = DATA_PROCESSED_DIR / f"corpus_{sector}.csv"
            sector_df.to_csv(path, index=False, encoding="utf-8-sig")
            print(f"  Saved: {path.name} ({len(sector_df)} docs)")

    # Save combined corpus
    combined_path = DATA_PROCESSED_DIR / "corpus_all.csv"
    processed.to_csv(combined_path, index=False, encoding="utf-8-sig")
    print(f"  Saved: {combined_path.name} ({len(processed)} docs)")

    return processed


def build_employment_stats() -> pd.DataFrame:
    """Build unified employment statistics from KOSIS and ECOS data.

    Loads raw JSON files saved by collectors, merges into a unified DataFrame.
    """
    print("=" * 60)
    print("Building employment statistics...")
    print("=" * 60)

    frames = []

    # Load KOSIS data
    kosis_dir = DATA_RAW_DIR / "kosis"
    for f in sorted(kosis_dir.glob("*.json")):
        if f.stem.endswith(".meta"):
            continue
        try:
            df = pd.read_json(f)
            df["data_source"] = "KOSIS"
            df["source_file"] = f.name
            frames.append(df)
            print(f"  Loaded: {f.name} ({len(df)} rows)")
        except Exception as e:
            print(f"  Error loading {f.name}: {e}")

    # Load ECOS data
    ecos_dir = DATA_RAW_DIR / "ecos"
    for f in sorted(ecos_dir.glob("*.json")):
        if f.stem.endswith(".meta"):
            continue
        try:
            df = pd.read_json(f)
            df["data_source"] = "ECOS"
            df["source_file"] = f.name
            frames.append(df)
            print(f"  Loaded: {f.name} ({len(df)} rows)")
        except Exception as e:
            print(f"  Error loading {f.name}: {e}")

    if not frames:
        print("  No statistics data found")
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)

    # Save
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_PROCESSED_DIR / "employment_stats.csv"
    combined.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"  Saved: {path.name} ({len(combined)} rows)")

    return combined


def build_dart_corpus() -> pd.DataFrame:
    """Build DART AI mentions corpus from raw extracts."""
    print("=" * 60)
    print("Building DART AI mentions corpus...")
    print("=" * 60)

    dart_dir = DATA_RAW_DIR / "dart"
    frames = []

    for f in sorted(dart_dir.glob("*.json")):
        if f.stem.endswith(".meta"):
            continue
        try:
            df = pd.read_json(f)
            frames.append(df)
            print(f"  Loaded: {f.name} ({len(df)} rows)")
        except Exception as e:
            print(f"  Error loading {f.name}: {e}")

    if not frames:
        print("  No DART data found")
        return pd.DataFrame()

    combined = pd.concat(frames, ignore_index=True)

    # Save
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_PROCESSED_DIR / "dart_ai_mentions.csv"
    combined.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"  Saved: {path.name} ({len(combined)} rows)")

    return combined


def build_all(analyzer: str = "auto") -> dict[str, pd.DataFrame]:
    """Run the complete data processing pipeline."""
    return {
        "text_corpus": build_text_corpus(analyzer=analyzer),
        "employment_stats": build_employment_stats(),
        "dart_mentions": build_dart_corpus(),
    }
