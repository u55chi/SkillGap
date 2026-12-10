"""Shared UI application state coordinating views and analysis updates."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from skillgap.models import MarketAnalysisReport, SearchQuery, UserProfile
from skillgap.services.analysis_service import AnalysisService


@dataclass
class AppState:
    """Mutable state container shared across SkillGap Flet views."""

    service: AnalysisService
    profile: UserProfile = field(init=False)
    last_query: SearchQuery | None = None
    last_report: MarketAnalysisReport | None = None
    listeners: list[Callable[[], None]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.profile = self.service.load_profile()

    def subscribe(self, callback: Callable[[], None]) -> None:
        """Register a UI callback notified when profile or report state changes."""
        self.listeners.append(callback)

    def notify(self) -> None:
        """Trigger registered UI refresh callbacks."""
        for callback in self.listeners:
            callback()

    def run_search(self, query: SearchQuery) -> MarketAnalysisReport:
        """Run market analysis for `query` and broadcast the updated report."""
        self.last_query = query
        self.last_report = self.service.analyze_market(query=query, profile=self.profile)
        self.notify()
        return self.last_report

    def update_profile(self, profile: UserProfile) -> UserProfile:
        """Persist `profile` and recompute gap analysis if a report is loaded."""
        self.profile = self.service.save_profile(profile)
        if self.last_report is not None:
            self.last_report = self.service.build_report(
                query=self.last_report.query,
                postings=self.last_report.postings,
                profile=self.profile,
                from_cache=self.last_report.from_cache,
            )
        self.notify()
        return self.profile
