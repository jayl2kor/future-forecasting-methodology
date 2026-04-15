"""BIGKinds Excel export loader and parser.

BIGKinds (빅카인즈, https://bigkinds.or.kr) does not have a public API.
Users manually download Excel files from the web interface and place them in:
  data/raw/bigkinds/{public,manufacturing,it}/

This module parses those Excel files into standardized DataFrames.
"""

from pathlib import Path

import pandas as pd

from src.collectors.base import BaseCollector
from src.config import DATA_RAW_DIR, SECTORS

# Known BIGKinds Excel column names (may vary between export versions)
EXPECTED_COLUMNS = {
    "뉴스 식별자", "일자", "언론사", "제목", "본문", "URL", "키워드",
}

# Alternate column names observed in different export versions
COLUMN_ALIASES = {
    "뉴스식별자": "뉴스 식별자",
    "날짜": "일자",
    "언론": "언론사",
    "기사제목": "제목",
    "기사본문": "본문",
    "기사URL": "URL",
    "키워드(자동)": "키워드",
}

# Standardized output column names
OUTPUT_COLUMNS = {
    "뉴스 식별자": "id",
    "일자": "date",
    "언론사": "outlet",
    "제목": "title",
    "본문": "body",
    "URL": "url",
    "키워드": "keywords",
}


class BIGKindsLoader(BaseCollector):
    """Loads and parses BIGKinds Excel exports."""

    source_name = "BIGKinds"
    source_url = "https://bigkinds.or.kr"

    def load_excel(self, filepath: Path | str) -> pd.DataFrame:
        """Read a single BIGKinds Excel file into a standardized DataFrame."""
        filepath = Path(filepath)

        # Try UTF-8 first, then EUC-KR
        for encoding in (None, "euc-kr"):
            try:
                if encoding:
                    df = pd.read_excel(filepath, engine="openpyxl")
                else:
                    df = pd.read_excel(filepath, engine="openpyxl")
                break
            except Exception:
                continue
        else:
            raise ValueError(f"Cannot read Excel file: {filepath}")

        # Normalize column names using aliases
        df = df.rename(columns=COLUMN_ALIASES)

        # Validate expected columns
        missing = EXPECTED_COLUMNS - set(df.columns)
        if missing:
            available = sorted(df.columns.tolist())
            raise ValueError(
                f"BIGKinds Excel missing columns: {missing}. "
                f"Available columns: {available}. "
                f"File: {filepath}"
            )

        # Select and rename to standard columns
        df = df[[c for c in OUTPUT_COLUMNS if c in df.columns]]
        df = df.rename(columns=OUTPUT_COLUMNS)

        # Parse date
        df["date"] = pd.to_datetime(df["date"], format="%Y%m%d", errors="coerce")

        # Drop rows with no body text
        df = df.dropna(subset=["body"])

        # Add provenance
        df["source_name"] = self.source_name
        df["source_file"] = filepath.name

        return df

    def load_directory(self, dir_path: Path | str) -> pd.DataFrame:
        """Load all .xlsx files in a directory, concatenate, and deduplicate."""
        dir_path = Path(dir_path)
        xlsx_files = sorted(dir_path.glob("*.xlsx"))

        if not xlsx_files:
            print(f"[BIGKinds] No .xlsx files found in {dir_path}")
            return pd.DataFrame()

        frames = []
        for f in xlsx_files:
            try:
                df = self.load_excel(f)
                frames.append(df)
                print(f"[BIGKinds] Loaded {len(df)} articles from {f.name}")
            except ValueError as e:
                print(f"[BIGKinds] Warning: {e}")

        if not frames:
            return pd.DataFrame()

        combined = pd.concat(frames, ignore_index=True)

        # Deduplicate by article ID
        if "id" in combined.columns:
            before = len(combined)
            combined = combined.drop_duplicates(subset=["id"], keep="first")
            dupes = before - len(combined)
            if dupes > 0:
                print(f"[BIGKinds] Removed {dupes} duplicate articles")

        return combined

    def build_corpus(
        self, sectors: list[str] | None = None
    ) -> pd.DataFrame:
        """Load BIGKinds data from all sector directories into a unified DataFrame.

        Args:
            sectors: Sector keys to load. Defaults to all sectors.

        Returns:
            DataFrame with a 'sector' column indicating the source sector.
        """
        if sectors is None:
            sectors = list(SECTORS.keys())

        frames = []
        for sector in sectors:
            sector_dir = DATA_RAW_DIR / "bigkinds" / sector
            if not sector_dir.exists():
                print(f"[BIGKinds] Sector directory not found: {sector_dir}")
                continue

            df = self.load_directory(sector_dir)
            if not df.empty:
                df["sector"] = sector
                frames.append(df)
                self.log_collection(
                    source=self.source_name,
                    query=f"sector={sector}",
                    count=len(df),
                    filename=f"bigkinds/{sector}/",
                    note=f"{SECTORS[sector]['name']} 부문 뉴스",
                )

        if not frames:
            return pd.DataFrame()

        return pd.concat(frames, ignore_index=True)
