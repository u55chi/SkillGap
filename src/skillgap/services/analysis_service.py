"""Orchestration service connecting data stores, domain logic, and the Flet UI."""

from __future__ import annotations

from datetime import UTC, datetime

from skillgap.config import AppSettings, load_settings
from skillgap.data.adzuna_client import AdzunaAPIError, AdzunaClient
from skillgap.data.cache_store import CacheStore
from skillgap.data.profile_store import ProfileStore
from skillgap.domain.demand_ranker import compute_salary_stats, rank_skill_demand
from skillgap.domain.gap_analyzer import analyze_skill_gap
from skillgap.domain.skill_extractor import SkillExtractor, load_skill_dictionary
from skillgap.models import (
    JobPosting,
    MarketAnalysisReport,
    SearchQuery,
    SkillDefinition,
    UserProfile,
)


class AnalysisService:
    """High-level application facade for market search, caching, and gap scoring."""

    def __init__(self, settings: AppSettings | None = None) -> None:
        self.settings = settings or load_settings()
        self.skill_catalog: list[SkillDefinition] = load_skill_dictionary(
            self.settings.skills_dictionary_path
        )
        self.extractor = SkillExtractor(self.skill_catalog)
        self.cache = CacheStore(
            db_path=self.settings.db_path,
            ttl_hours=self.settings.cache_ttl_hours,
        )
        self.profile_store = ProfileStore(self.settings.profile_path)
        self.client = AdzunaClient(
            app_id=self.settings.adzuna_app_id,
            app_key=self.settings.adzuna_app_key,
            timeout_seconds=self.settings.request_timeout_seconds,
            max_retries=self.settings.max_retries,
        )

    def load_profile(self) -> UserProfile:
        """Load the locally saved user skill profile."""
        return self.profile_store.load()

    def save_profile(self, profile: UserProfile) -> UserProfile:
        """Persist changes to the user skill profile."""
        return self.profile_store.save(profile)

    def analyze_market(
        self,
        query: SearchQuery,
        profile: UserProfile | None = None,
        use_sample_if_unconfigured: bool = True,
        force_refresh: bool = False,
    ) -> MarketAnalysisReport:
        """Execute the end-to-end 'search role -> extract -> rank -> gap score' workflow."""
        active_profile = profile or self.load_profile()
        cached_postings = None if force_refresh else self.cache.get(query)
        from_cache = cached_postings is not None

        if cached_postings is not None:
            postings = cached_postings
        elif self.settings.has_adzuna_credentials:
            try:
                postings = self.client.search_jobs(query)
                if postings:
                    self.cache.set(query, postings)
            except Exception as exc:
                stale = self.cache.get(query, allow_expired=True)
                if stale is not None:
                    postings = stale
                    from_cache = True
                else:
                    raise AdzunaAPIError(f"Adzuna lookup failed: {exc}") from exc
        elif use_sample_if_unconfigured:
            postings = self._sample_postings(query)
        else:
            raise AdzunaAPIError(
                "Adzuna API credentials are missing and sample fallback is disabled."
            )

        return self.build_report(
            query=query,
            postings=postings,
            profile=active_profile,
            from_cache=from_cache,
        )

    def build_report(
        self,
        query: SearchQuery,
        postings: list[JobPosting],
        profile: UserProfile,
        from_cache: bool = False,
    ) -> MarketAnalysisReport:
        """Run domain analysis over an already-fetched list of postings."""
        demands = rank_skill_demand(postings, self.extractor, self.skill_catalog)
        salary_stats = compute_salary_stats(postings)
        gap_analysis = analyze_skill_gap(demands, profile)
        return MarketAnalysisReport(
            query=query,
            postings=postings,
            skill_demands=demands,
            salary_stats=salary_stats,
            gap_analysis=gap_analysis,
            from_cache=from_cache,
            generated_at=datetime.now(UTC),
        )

    @staticmethod
    def _sample_postings(query: SearchQuery) -> list[JobPosting]:
        """Return realistic Austrian sample postings when Adzuna keys are not configured."""
        role = query.role.strip()
        location = query.location.strip() or "Vienna"
        return [
            JobPosting(
                id="sample-1",
                title=f"Junior {role}",
                company="Alpine Analytics GmbH",
                location=location,
                description=(
                    "Looking for Python, SQL, Pandas, Power BI, and Excel skills. "
                    "Git and German/English communication are a plus."
                ),
                salary_min=42000,
                salary_max=50000,
            ),
            JobPosting(
                id="sample-2",
                title=f"{role} (f/m/d)",
                company="Danube Tech AG",
                location=location,
                description=(
                    "Build ETL data pipelines with Python, SQL, Docker, and AWS. "
                    "Experience with Tableau or Power BI dashboards and Agile Scrum."
                ),
                salary_min=48000,
                salary_max=60000,
            ),
            JobPosting(
                id="sample-3",
                title=f"Working Student {role}",
                company="Vienna FinTech Studio",
                location=location,
                description=(
                    "Support reporting using SQL, Excel, Python, Statistics, and "
                    "Data Visualization. Strong English required."
                ),
                salary_min=36000,
                salary_max=43000,
            ),
            JobPosting(
                id="sample-4",
                title=f"Mid-Level {role}",
                company="Styria Cloud Systems",
                location=location,
                description=(
                    "Work with Python, FastAPI, REST APIs, PostgreSQL, Docker, CI/CD, "
                    "and pytest automated testing."
                ),
                salary_min=52000,
                salary_max=65000,
            ),
        ]
