"""Base collector with provenance tracking, retry logic, and rate limiting."""

import csv
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import requests

from src.config import DATA_RAW_DIR


class BaseCollector:
    """Base class for all data collectors with shared provenance and API utilities."""

    source_name: str = "unknown"
    source_url: str = ""

    def __init__(self):
        self._last_call_time = 0.0

    def save_raw(self, data: Any, filename: str, subdir: str) -> Path:
        """Save raw data with companion metadata file."""
        output_dir = DATA_RAW_DIR / subdir
        output_dir.mkdir(parents=True, exist_ok=True)

        filepath = output_dir / filename
        meta_path = output_dir / f"{Path(filename).stem}.meta.json"

        # Save data
        if isinstance(data, str):
            filepath.write_text(data, encoding="utf-8")
        elif isinstance(data, (dict, list)):
            filepath.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        else:
            filepath.write_text(str(data), encoding="utf-8")

        # Save provenance metadata
        metadata = {
            "source_name": self.source_name,
            "source_url": self.source_url,
            "collection_date": datetime.now().isoformat(),
            "filename": filename,
        }
        meta_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
        )

        return filepath

    def log_collection(
        self, source: str, query: str, count: int, filename: str, note: str = ""
    ) -> None:
        """Append an entry to the collection log CSV."""
        log_path = DATA_RAW_DIR / "collection_log.csv"
        file_exists = log_path.exists()

        with open(log_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["날짜", "소스", "쿼리/조건", "건수", "파일명", "비고"])
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d"),
                source,
                query,
                count,
                filename,
                note,
            ])

    def _throttle(self, calls_per_second: float = 2.0) -> None:
        """Rate limiter — blocks until enough time has elapsed since last call."""
        min_interval = 1.0 / calls_per_second
        elapsed = time.time() - self._last_call_time
        if elapsed < min_interval:
            time.sleep(min_interval - elapsed)
        self._last_call_time = time.time()

    def _request_with_retry(
        self,
        url: str,
        params: dict | None = None,
        headers: dict | None = None,
        max_retries: int = 3,
        calls_per_second: float = 2.0,
    ) -> requests.Response:
        """HTTP GET with exponential backoff retry and rate limiting."""
        self._throttle(calls_per_second)

        for attempt in range(max_retries):
            try:
                response = requests.get(
                    url, params=params, headers=headers, timeout=30
                )
                response.raise_for_status()
                return response
            except requests.RequestException as e:
                if attempt == max_retries - 1:
                    raise
                wait_time = 2**attempt
                print(f"[{self.source_name}] Retry {attempt + 1}/{max_retries} "
                      f"after {wait_time}s: {e}")
                time.sleep(wait_time)

        raise RuntimeError("Unreachable")
