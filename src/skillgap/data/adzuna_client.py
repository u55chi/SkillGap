"""HTTP client for retrieving live Austrian job postings from the Adzuna REST API."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import httpx

from skillgap.models import JobPosting, SearchQuery


class AdzunaAPIError(Exception):
    """Raised when an Adzuna API request fails or credentials are missing."""


class AdzunaClient:
    """Client for the Adzuna v1 job search API targeting Austria (`at`)."""

    BASE_URL = "https://api.adzuna.com/v1/api/jobs"

    def __init__(
        self,
        app_id: str,
        app_key: str,
        timeout_seconds: float = 10.0,
        max_retries: int = 3,
    ) -> None:
        self.app_id = app_id
        self.app_key = app_key
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries

    def search_jobs(self, query: SearchQuery) -> list[JobPosting]:
        """Fetch and normalize job postings matching `query`.

        TODO (Maksymilian - feature/adzuna-client-and-cache):
        - Implement paginated fetching up to `query.max_pages`
        - Handle HTTP timeouts, rate limits (429), and transient 5xx retries with backoff
        - Raise `AdzunaAPIError` with actionable messages for missing credentials / empty results
        """
        if not self.app_id or not self.app_key:
            raise AdzunaAPIError(
                "Missing Adzuna credentials. Set ADZUNA_APP_ID and ADZUNA_APP_KEY in `.env`."
            )

        postings: list[JobPosting] = []
        with httpx.Client(timeout=self.timeout_seconds) as client:
            for page in range(1, query.max_pages + 1):
                url = f"{self.BASE_URL}/{query.country}/search/{page}"
                params = {
                    "app_id": self.app_id,
                    "app_key": self.app_key,
                    "what": query.role,
                    "where": query.location,
                    "results_per_page": query.results_per_page,
                    "content-type": "application/json",
                }
                response = client.get(url, params=params)
                response.raise_for_status()
                payload = response.json()
                raw_results = payload.get("results", [])
                if not raw_results:
                    break
                postings.extend(self._parse_posting(item) for item in raw_results)

        return postings

    @staticmethod
    def _parse_posting(raw: dict[str, Any]) -> JobPosting:
        """Convert a raw Adzuna JSON result dict into a `JobPosting`."""
        created_raw = raw.get("created")
        created_at = None
        if isinstance(created_raw, str):
            try:
                created_at = datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
            except ValueError:
                created_at = None

        company_obj = raw.get("company") or {}
        location_obj = raw.get("location") or {}
        category_obj = raw.get("category") or {}

        return JobPosting(
            id=str(raw.get("id", "")),
            title=str(raw.get("title", "Untitled Role")),
            company=str(company_obj.get("display_name", "Unknown")),
            location=str(location_obj.get("display_name", "Austria")),
            description=str(raw.get("description", "")),
            salary_min=raw.get("salary_min"),
            salary_max=raw.get("salary_max"),
            salary_is_predicted=bool(raw.get("salary_is_predicted", False)),
            redirect_url=str(raw.get("redirect_url", "")),
            created_at=created_at,
            category_label=str(category_obj.get("label", "")),
        )
