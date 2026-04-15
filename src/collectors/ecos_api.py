"""ECOS (Economic Statistics System, Bank of Korea) API collector.

API Docs: https://ecos.bok.or.kr/api/#/
Provides GDP by industry, labor productivity, and other macroeconomic data.

ECOS uses a path-parameter style URL (not query parameters):
  /api/StatisticSearch/{apiKey}/{format}/{lang}/{startCount}/{endCount}/
  {statCode}/{cycle}/{startDate}/{endDate}/{itemCode1}/{itemCode2}/...
"""

from datetime import datetime

import pandas as pd

from src.collectors.base import BaseCollector
from src.config import RESEARCH_PERIOD, validate_api_key

BASE_URL = "https://ecos.bok.or.kr/api"


class ECOSCollector(BaseCollector):
    """Collects economic statistics from Bank of Korea ECOS API."""

    source_name = "ECOS"
    source_url = "https://ecos.bok.or.kr"

    def __init__(self):
        super().__init__()
        self._api_key = validate_api_key("ECOS_API_KEY")

    def get_stat_data(
        self,
        stat_code: str,
        cycle: str = "A",
        start_date: str = "",
        end_date: str = "",
        item_code1: str = "",
        item_code2: str = "",
        start_count: int = 1,
        end_count: int = 1000,
    ) -> pd.DataFrame:
        """Fetch statistical data from ECOS API.

        Args:
            stat_code: Statistic code (e.g., "200Y003" for GDP by industry).
            cycle: "A"=annual, "Q"=quarterly, "M"=monthly.
            start_date: Start date (format depends on cycle: "2020" for A, "20201" for Q).
            end_date: End date.
            item_code1: Item code level 1.
            item_code2: Item code level 2.
        """
        if not start_date:
            start_date = RESEARCH_PERIOD["start"][:4]
        if not end_date:
            end_date = RESEARCH_PERIOD["end"][:4]

        # Build path-style URL
        parts = [
            BASE_URL,
            "StatisticSearch",
            self._api_key,
            "json",
            "kr",
            str(start_count),
            str(end_count),
            stat_code,
            cycle,
            start_date,
            end_date,
        ]

        if item_code1:
            parts.append(item_code1)
        if item_code2:
            parts.append(item_code2)

        url = "/".join(parts)
        response = self._request_with_retry(url)
        data = response.json()

        # ECOS wraps results in StatisticSearch.row
        result = data.get("StatisticSearch", {})

        if "row" not in result:
            error_msg = result.get("RESULT", {}).get("MESSAGE", "Unknown error")
            print(f"[ECOS] API response: {error_msg}")
            return pd.DataFrame()

        return pd.DataFrame(result["row"])

    def get_gdp_by_industry(self) -> pd.DataFrame:
        """Fetch GDP by industry (경제활동별 국내총생산).

        Stat code: 200Y003
        """
        df = self.get_stat_data(stat_code="200Y003", cycle="A")

        if not df.empty:
            filename = f"ecos_gdp_{datetime.now():%Y%m%d}.json"
            self.save_raw(
                df.to_dict(orient="records"),
                filename=filename,
                subdir="ecos",
            )
            self.log_collection(
                source=self.source_name,
                query="200Y003 (경제활동별 GDP)",
                count=len(df),
                filename=f"ecos/{filename}",
            )

        return df

    def get_labor_productivity(self) -> pd.DataFrame:
        """Fetch labor productivity index (노동생산성지수).

        Stat code: 403Y002
        """
        df = self.get_stat_data(stat_code="403Y002", cycle="A")

        if not df.empty:
            filename = f"ecos_productivity_{datetime.now():%Y%m%d}.json"
            self.save_raw(
                df.to_dict(orient="records"),
                filename=filename,
                subdir="ecos",
            )
            self.log_collection(
                source=self.source_name,
                query="403Y002 (노동생산성지수)",
                count=len(df),
                filename=f"ecos/{filename}",
            )

        return df

    def list_stat_items(self, stat_code: str) -> pd.DataFrame:
        """Discover available items for a stat code (for exploration).

        Uses StatisticItemList endpoint.
        """
        url = "/".join([
            BASE_URL,
            "StatisticItemList",
            self._api_key,
            "json",
            "kr",
            "1",
            "500",
            stat_code,
        ])
        response = self._request_with_retry(url)
        data = response.json()
        result = data.get("StatisticItemList", {})
        return pd.DataFrame(result.get("row", []))
