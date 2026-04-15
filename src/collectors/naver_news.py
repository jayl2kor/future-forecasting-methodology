"""Naver News Search API collector.

API Docs: https://developers.naver.com/docs/serviceapi/search/news/news.md
Rate limit: 25,000 calls/day, burst ~10 calls/sec.
Note: Returns title + description snippet only, not full article body.
"""

import re
from datetime import datetime

import pandas as pd

from src.collectors.base import BaseCollector
from src.config import (
    BIGKINDS_QUERIES,
    DATA_RAW_DIR,
    NAVER_CLIENT_ID,
    NAVER_CLIENT_SECRET,
    SECTORS,
    validate_api_key,
)


class NaverNewsCollector(BaseCollector):
    """Collects news articles via Naver News Search API."""

    source_name = "NaverNews"
    source_url = "https://openapi.naver.com/v1/search/news.json"

    def __init__(self):
        super().__init__()
        self._client_id = validate_api_key("NAVER_CLIENT_ID")
        self._client_secret = validate_api_key("NAVER_CLIENT_SECRET")

    def _headers(self) -> dict:
        return {
            "X-Naver-Client-Id": self._client_id,
            "X-Naver-Client-Secret": self._client_secret,
        }

    def search(
        self,
        query: str,
        display: int = 100,
        start: int = 1,
        sort: str = "date",
    ) -> dict:
        """Single search API call.

        Args:
            query: Search query string.
            display: Number of results (max 100).
            start: Start position (1-based, max 1000).
            sort: "date" (newest first) or "sim" (relevance).
        """
        params = {
            "query": query,
            "display": min(display, 100),
            "start": start,
            "sort": sort,
        }
        response = self._request_with_retry(
            self.source_url,
            params=params,
            headers=self._headers(),
            calls_per_second=10.0,
        )
        return response.json()

    def collect_all(self, query: str, max_items: int = 1000) -> pd.DataFrame:
        """Paginate through search results up to max_items.

        Naver API limits: start + display <= 1100, max start = 1000.
        """
        items = []
        start = 1
        display = 100

        while start <= min(max_items, 1000):
            data = self.search(query, display=display, start=start)
            batch = data.get("items", [])
            if not batch:
                break
            items.extend(batch)
            start += display

        if not items:
            return pd.DataFrame()

        df = pd.DataFrame(items)
        df["title"] = df["title"].apply(self._strip_html)
        df["description"] = df["description"].apply(self._strip_html)
        df["pub_date"] = pd.to_datetime(df["pubDate"], errors="coerce")
        df["source_name"] = self.source_name
        df["query"] = query

        return df[["title", "link", "description", "pub_date", "source_name", "query"]]

    def collect_by_sector(self, max_items: int = 1000) -> pd.DataFrame:
        """Collect news for all three sectors using predefined queries."""
        frames = []

        # Simplified queries for Naver (BIGKinds queries use AND/OR syntax)
        sector_queries = {
            "public": "인공지능 공공부문 고용",
            "manufacturing": "인공지능 제조업 고용",
            "it": "인공지능 IT산업 고용",
        }

        for sector, query in sector_queries.items():
            print(f"[NaverNews] Collecting {SECTORS[sector]['name']} sector...")
            df = self.collect_all(query, max_items=max_items)

            if not df.empty:
                df["sector"] = sector
                frames.append(df)

                # Save raw data
                filename = f"naver_{sector}_{datetime.now():%Y%m%d}.json"
                self.save_raw(
                    df.to_dict(orient="records"),
                    filename=filename,
                    subdir=f"naver",
                )
                self.log_collection(
                    source=self.source_name,
                    query=query,
                    count=len(df),
                    filename=f"naver/{filename}",
                    note=f"{SECTORS[sector]['name']} 부문",
                )

            print(f"[NaverNews] {SECTORS[sector]['name']}: {len(df)} articles")

        if not frames:
            return pd.DataFrame()

        return pd.concat(frames, ignore_index=True)

    @staticmethod
    def _strip_html(text: str) -> str:
        """Remove HTML tags from Naver API response text."""
        if not isinstance(text, str):
            return ""
        return re.sub(r"<[^>]+>", "", text)
