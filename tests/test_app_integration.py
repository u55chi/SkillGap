"""Tests for AnalysisService orchestration, UI state, views, and chart builders."""

from __future__ import annotations

import pytest

from skillgap.config import AppSettings
from skillgap.data.adzuna_client import AdzunaAPIError
from skillgap.models import JobPosting, ProficiencyLevel, SearchQuery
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


def test_analysis_service_force_refresh_bypasses_cache(test_settings: AppSettings) -> None:
    service = AnalysisService(settings=test_settings)
    query = SearchQuery(role="Data Analyst", location="Vienna")
    cached_posting = JobPosting(id="cached-1", title="Cached Role", description="Python")
    service.cache.set(query, [cached_posting])

    from_cache = service.analyze_market(query, force_refresh=False)
    assert from_cache.from_cache is True
    assert [p.id for p in from_cache.postings] == ["cached-1"]

    refreshed = service.analyze_market(query, force_refresh=True)
    assert refreshed.from_cache is False
    assert refreshed.postings[0].id.startswith("sample-")


def test_ui_views_and_charts_construct(test_settings: AppSettings) -> None:
    state = AppState(service=AnalysisService(settings=test_settings))
    assert state.data_mode == "Sample Mode"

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


def test_search_view_quick_pick_and_validation(test_settings: AppSettings) -> None:
    state = AppState(service=AnalysisService(settings=test_settings))
    navigated = False

    def on_nav() -> None:
        nonlocal navigated
        navigated = True

    search_view = SearchView(state, on_navigate_dashboard=on_nav)

    # Empty role shows validation banner without crashing
    search_view.role_input.value = "   "
    search_view._handle_search(None)  # type: ignore[arg-type]
    assert search_view.alert_banner.visible is True
    assert state.last_report is None

    # Quick-pick role populates field, runs search, and unlocks dashboard button
    search_view.location_dropdown.value = "All Austria"
    search_view.select_quick_role("ML Engineer")
    assert search_view.alert_banner.visible is False
    assert state.last_query is not None
    assert state.last_query.role == "ML Engineer"
    assert state.last_query.location == "Austria"
    assert search_view.dashboard_button.visible is True
    assert len(search_view.results_column.controls) > 0

    search_view._handle_open_dashboard(None)  # type: ignore[arg-type]
    assert navigated is True


def test_search_view_error_banner_when_unconfigured_and_no_sample(
    test_settings: AppSettings,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service = AnalysisService(settings=test_settings)
    query = SearchQuery(role="Data Analyst", location="Vienna")
    with pytest.raises(AdzunaAPIError):
        service.analyze_market(query, use_sample_if_unconfigured=False)

    state = AppState(service=service)
    search_view = SearchView(state)

    def raise_api_error(*_args: object, **_kwargs: object) -> None:
        raise AdzunaAPIError("Missing Adzuna credentials")

    monkeypatch.setattr(state, "run_search", raise_api_error)
    search_view.role_input.value = "Data Analyst"
    search_view._handle_search(None)  # type: ignore[arg-type]
    assert search_view.alert_banner.visible is True
    assert "Missing Adzuna credentials" in str(search_view.banner_text.value)
    assert search_view.search_button.disabled is False


def test_profile_view_filtering_editing_and_persistence(test_settings: AppSettings) -> None:
    state = AppState(service=AnalysisService(settings=test_settings))
    state.run_search(SearchQuery(role="Data Analyst", location="Vienna"))
    profile_view = ProfileView(state)

    # Filter catalog by category and search term
    profile_view.category_dropdown.value = "Databases"
    profile_view.skill_search_input.value = "sql"
    filtered = profile_view.filtered_catalog()
    assert [s.id for s in filtered] == ["sql"]

    # Add skill and confirm live match score updates
    initial_score = state.last_report.gap_analysis.match_score  # type: ignore[union-attr]
    profile_view.upsert_skill("python", ProficiencyLevel.EXPERT)
    assert any(s.skill_id == "python" for s in state.profile.skills)
    updated_score = state.last_report.gap_analysis.match_score  # type: ignore[union-attr]
    assert updated_score > initial_score
    assert "Live Match Score:" in profile_view.match_badge_text.value

    # Update metadata and remove skill
    profile_view.name_input.value = "Darius"
    profile_view.target_role_input.value = "Backend Developer"
    profile_view.target_location_input.value = "Graz"
    profile_view._handle_save_metadata(None)  # type: ignore[arg-type]
    assert state.profile.name == "Darius"
    assert state.profile.target_location == "Graz"

    # Reload from disk in a fresh AppState to verify persistence
    reloaded_state = AppState(service=AnalysisService(settings=test_settings))
    assert reloaded_state.profile.name == "Darius"
    assert any(s.skill_id == "python" for s in reloaded_state.profile.skills)

    profile_view.remove_skill("python")
    assert all(s.skill_id != "python" for s in state.profile.skills)
