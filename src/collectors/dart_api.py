"""OpenDART (금융감독원 전자공시) API collector.

Uses OpenDartReader library to access corporate filings.
API Docs: https://opendart.fss.or.kr/
"""

import re
from datetime import datetime

import pandas as pd

from src.collectors.base import BaseCollector
from src.config import DART_COMPANIES, RESEARCH_PERIOD, validate_api_key

AI_KEYWORDS = [
    "인공지능", "AI", "머신러닝", "딥러닝", "machine learning",
    "deep learning", "자동화", "로봇", "RPA", "챗봇",
    "자연어처리", "NLP", "컴퓨터비전", "자율주행",
    "스마트팩토리", "빅데이터", "생성형",
]


class DARTCollector(BaseCollector):
    """Collects AI-related information from DART corporate filings."""

    source_name = "OpenDART"
    source_url = "https://opendart.fss.or.kr"

    def __init__(self):
        super().__init__()
        self._api_key = validate_api_key("DART_API_KEY")
        self._dart = self._init_dart_reader()

    def _init_dart_reader(self):
        """Initialize OpenDartReader."""
        try:
            import OpenDartReader
            return OpenDartReader.OpenDartReader(self._api_key)
        except ImportError:
            raise ImportError(
                "OpenDartReader is required. Install with: pip install OpenDartReader"
            )

    def get_company_info(self, corp_name: str) -> dict:
        """Get basic company information from DART."""
        try:
            info = self._dart.company(corp_name)
            return info if isinstance(info, dict) else {}
        except Exception as e:
            print(f"[DART] Failed to get info for {corp_name}: {e}")
            return {}

    def search_annual_report(
        self,
        corp_name: str,
        year: int,
    ) -> pd.DataFrame:
        """Search for annual reports (사업보고서) of a company for a given year.

        Args:
            corp_name: Company name in Korean.
            year: Fiscal year.
        """
        try:
            reports = self._dart.list(
                corp=corp_name,
                start=f"{year}-01-01",
                end=f"{year}-12-31",
                kind="A",  # A = 정기보고서
            )
            if reports is None or reports.empty:
                return pd.DataFrame()
            return reports
        except Exception as e:
            print(f"[DART] Failed to search reports for {corp_name} ({year}): {e}")
            return pd.DataFrame()

    def extract_ai_mentions(
        self,
        corp_name: str,
        year: int,
    ) -> list[dict]:
        """Extract AI-related mentions from a company's annual report.

        Searches report text sections for AI keywords.
        """
        reports = self.search_annual_report(corp_name, year)
        if reports.empty:
            return []

        mentions = []

        # Filter for 사업보고서 (annual business report)
        annual = reports[
            reports["report_nm"].str.contains("사업보고서", na=False)
        ]

        if annual.empty:
            return []

        # Get the first (most recent) annual report
        rcept_no = annual.iloc[0]["rcept_no"]

        try:
            # Get report sub-documents
            sub_docs = self._dart.sub_docs(rcept_no)
            if sub_docs is None or sub_docs.empty:
                return []

            # Search key sections for AI keywords
            target_sections = [
                "사업의 내용",
                "주요 제품",
                "연구개발",
                "경영상의 주요 계약",
                "기타 참고사항",
            ]

            for _, row in sub_docs.iterrows():
                section_title = row.get("title", "")
                if not any(t in section_title for t in target_sections):
                    continue

                try:
                    url = row.get("url", "")
                    if not url:
                        continue
                    text = self._dart.attach_doc(rcept_no, url)
                    if not text:
                        continue

                    # Search for AI keywords
                    found_keywords = []
                    for kw in AI_KEYWORDS:
                        if kw.lower() in text.lower():
                            found_keywords.append(kw)

                    if found_keywords:
                        # Extract sentences containing AI keywords
                        sentences = self._extract_ai_sentences(text, found_keywords)
                        mentions.append({
                            "corp_name": corp_name,
                            "year": year,
                            "rcept_no": rcept_no,
                            "section_title": section_title,
                            "keywords_found": found_keywords,
                            "keyword_count": len(found_keywords),
                            "sentences": sentences[:10],  # Limit to 10 sentences
                            "source_name": self.source_name,
                        })

                except Exception as e:
                    print(f"[DART] Error reading section '{section_title}': {e}")

        except Exception as e:
            print(f"[DART] Error processing report {rcept_no}: {e}")

        return mentions

    def collect_all_companies(
        self,
        year_start: int = 2020,
        year_end: int = 2026,
    ) -> pd.DataFrame:
        """Collect AI mentions from all target companies across years."""
        all_mentions = []

        for corp_name in DART_COMPANIES:
            for year in range(year_start, year_end + 1):
                print(f"[DART] Searching {corp_name} ({year})...")
                mentions = self.extract_ai_mentions(corp_name, year)
                all_mentions.extend(mentions)

        if not all_mentions:
            return pd.DataFrame()

        df = pd.DataFrame(all_mentions)

        # Save raw data
        filename = f"dart_ai_mentions_{datetime.now():%Y%m%d}.json"
        self.save_raw(
            all_mentions,
            filename=filename,
            subdir="dart",
        )
        self.log_collection(
            source=self.source_name,
            query=f"AI mentions in {list(DART_COMPANIES.keys())}",
            count=len(df),
            filename=f"dart/{filename}",
        )

        return df

    @staticmethod
    def _extract_ai_sentences(text: str, keywords: list[str]) -> list[str]:
        """Extract sentences containing any of the given keywords."""
        sentences = re.split(r"[.!?]\s+", text)
        pattern = "|".join(re.escape(kw) for kw in keywords)
        return [
            s.strip()
            for s in sentences
            if re.search(pattern, s, re.IGNORECASE) and len(s.strip()) > 20
        ]
