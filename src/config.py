"""Centralized configuration for the KAIST AI Employment Research project."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# --- Paths ---
PROJECT_ROOT = Path(__file__).parent.parent
DATA_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"
TABLES_DIR = OUTPUTS_DIR / "tables"

# --- Research Parameters ---
RESEARCH_PERIOD = {
    "start": "2020-01-01",
    "end": "2026-04-08",
}

SECTORS = {
    "public": {"name": "공공", "ksic": "O", "color": "Blues"},
    "manufacturing": {"name": "제조업", "ksic": "C", "color": "Oranges"},
    "it": {"name": "IT", "ksic": "J", "color": "Greens"},
}

# --- DART Target Companies ---
DART_COMPANIES = {
    "삼성전자": "00126380",
    "현대자동차": "00164779",
    "포스코홀딩스": "00117631",
    "네이버": "00266961",
    "카카오": "00258801",
    "크래프톤": "01011824",
}

# --- BIGKinds Search Queries ---
BIGKINDS_QUERIES = {
    "public": '"인공지능" AND "공공" AND ("고용" OR "일자리" OR "인력")',
    "manufacturing": '("인공지능" OR "AI" OR "스마트팩토리") AND "제조" AND ("고용" OR "일자리" OR "인력")',
    "it": '("인공지능" OR "AI") AND ("IT" OR "소프트웨어" OR "개발자") AND ("고용" OR "일자리" OR "채용")',
}

# --- API Keys ---
KOSIS_API_KEY = os.getenv("KOSIS_API_KEY", "")
ECOS_API_KEY = os.getenv("ECOS_API_KEY", "")
DART_API_KEY = os.getenv("DART_API_KEY", "")
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "")


def validate_api_key(key_name: str) -> str:
    """Validate that an API key is set, raise ValueError if missing."""
    value = os.getenv(key_name, "")
    if not value or value.startswith("your_"):
        raise ValueError(
            f"{key_name} is not configured. "
            f"Copy .env.example to .env and set your API key."
        )
    return value
