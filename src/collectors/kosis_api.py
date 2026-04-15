"""KOSIS (Korean Statistical Information Service) API collector.

API Docs: https://kosis.kr/openapi/
Provides employment statistics by industry (KSIC codes).
"""

from datetime import datetime

import pandas as pd

from src.collectors.base import BaseCollector
from src.config import RESEARCH_PERIOD, SECTORS, validate_api_key

BASE_URL = "https://kosis.kr/openapi/Param/statisticsParameterData.do"


class KOSISCollector(BaseCollector):
    """Collects employment statistics from KOSIS REST API."""

    source_name = "KOSIS"
    source_url = "https://kosis.kr"

    def __init__(self):
        super().__init__()
        self._api_key = validate_api_key("KOSIS_API_KEY")

    def get_stat_data(
        self,
        org_id: str,
        tbl_id: str,
        obj_l1: str = "",
        obj_l2: str = "",
        itm_id: str = "",
        prd_se: str = "M",
        start_prd: str = "",
        end_prd: str = "",
    ) -> pd.DataFrame:
        """Fetch statistical data from KOSIS API.

        Args:
            org_id: Organization ID (e.g., "101" for 통계청).
            tbl_id: Table ID.
            obj_l1: Classification level 1 code.
            obj_l2: Classification level 2 code.
            itm_id: Item ID.
            prd_se: Period type ("M"=monthly, "Q"=quarterly, "A"=annual).
            start_prd: Start period (e.g., "202001" for monthly).
            end_prd: End period.
        """
        if not start_prd:
            start_prd = RESEARCH_PERIOD["start"].replace("-", "")[:6]
        if not end_prd:
            end_prd = RESEARCH_PERIOD["end"].replace("-", "")[:6]

        params = {
            "method": "getList",
            "apiKey": self._api_key,
            "itmId": itm_id,
            "objL1": obj_l1,
            "objL2": obj_l2,
            "format": "json",
            "jsonVD": "Y",
            "prdSe": prd_se,
            "startPrdDe": start_prd,
            "endPrdDe": end_prd,
            "orgId": org_id,
            "tblId": tbl_id,
        }

        # Remove empty params
        params = {k: v for k, v in params.items() if v}

        response = self._request_with_retry(BASE_URL, params=params)
        data = response.json()

        if isinstance(data, dict) and "err" in data:
            raise ValueError(f"KOSIS API error: {data}")

        if not data:
            return pd.DataFrame()

        df = pd.DataFrame(data)
        return df

    def get_employment_by_industry(self) -> pd.DataFrame:
        """Fetch monthly employed persons by industry (경제활동인구조사).

        Table: DT_1D07010 (산업별 취업자)
        Org: 101 (통계청)
        """
        df = self.get_stat_data(
            org_id="101",
            tbl_id="DT_1D07010",
            prd_se="M",
        )

        if not df.empty:
            filename = f"kosis_employment_{datetime.now():%Y%m%d}.json"
            self.save_raw(
                df.to_dict(orient="records"),
                filename=filename,
                subdir="kosis",
            )
            self.log_collection(
                source=self.source_name,
                query="DT_1D07010 (산업별 취업자)",
                count=len(df),
                filename=f"kosis/{filename}",
            )

        return df

    def get_establishment_survey(self) -> pd.DataFrame:
        """Fetch establishment survey data (전국사업체조사).

        Table: DT_1K52B01
        Org: 101 (통계청)
        """
        df = self.get_stat_data(
            org_id="101",
            tbl_id="DT_1K52B01",
            prd_se="A",
        )

        if not df.empty:
            filename = f"kosis_establishment_{datetime.now():%Y%m%d}.json"
            self.save_raw(
                df.to_dict(orient="records"),
                filename=filename,
                subdir="kosis",
            )
            self.log_collection(
                source=self.source_name,
                query="DT_1K52B01 (전국사업체조사)",
                count=len(df),
                filename=f"kosis/{filename}",
            )

        return df

    def filter_by_sector(self, df: pd.DataFrame, sector: str) -> pd.DataFrame:
        """Filter KOSIS data by KSIC industry code for a given sector.

        KOSIS uses various column names for industry classification.
        Common patterns: 'C1_NM' (classification name), 'ITM_NM' (item name).
        """
        ksic = SECTORS[sector]["ksic"]
        sector_name = SECTORS[sector]["name"]

        # Try common column patterns for industry filtering
        for col in ["C1_NM", "C1", "ITM_NM", "ITEM_NM"]:
            if col in df.columns:
                mask = df[col].str.contains(sector_name, na=False)
                if mask.any():
                    return df[mask].copy()

        print(f"[KOSIS] Could not filter by sector '{sector}'. "
              f"Available columns: {df.columns.tolist()}")
        return df

    def list_items(self, org_id: str, tbl_id: str) -> pd.DataFrame:
        """Discover available items for a given table (for exploration)."""
        url = "https://kosis.kr/openapi/Param/statisticsParameterItemData.do"
        params = {
            "method": "getList",
            "apiKey": self._api_key,
            "orgId": org_id,
            "tblId": tbl_id,
            "format": "json",
            "jsonVD": "Y",
        }
        response = self._request_with_retry(url, params=params)
        return pd.DataFrame(response.json())
