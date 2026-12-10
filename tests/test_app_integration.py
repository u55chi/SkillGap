"""Tests for AnalysisService orchestration and Flet UI component builders."""

from __future__ import annotations

from skillgap.config import AppSettings
from skillgap.models import SearchQuery
from skillgap.services.analysis_service import AnalysisService
from skillgap.ui.components.charts import (
    build_coverage_radar_chart,
    build_salary_histogram_chart,
    build_top_skills_bar_chart,
)
from skillgap.ui.state import AppState
from skillgap.ui.views.dashboard_view import DashboardView
from skillgap.ui.views.profile_view import ProfileView
from skillgap.ui.views.search_view import SearchView


def test_analysis_service_sample_workflow(test_settings: AppSettings) -> None:
    service = AnalysisService(settings=test_settings)
    report = service.analyze_market(SearchQuery(role="Data Analyst", location="Vienna"))

    assert len(report.postings) > 0
    assert len(report.skill_demands) > 0
    assert report.gap_analysis is not None
    assert report.salary_stats.sample_size > 0


def test_ui_views_and_charts_construct(test_settings: AppSettings) -> None:
    state = AppState(service=AnalysisService(settings=test_settings))
    report = state.run_search(SearchQuery(role="Data Analyst", location="Vienna"))

    search_view = SearchView(state)
    profile_view = ProfileView(state)
    dashboard_view = DashboardView(state)

    assert len(search_view.controls) > 0
    assert len(profile_view.controls) > 0
    assert len(dashboard_view.controls) > 0

    assert build_top_skills_bar_chart(report.skill_demands) is not None
    assert build_coverage_radar_chart(report.gap_analysis) is not None
    assert build_salary_histogram_chart(report.salary_stats) is not None
