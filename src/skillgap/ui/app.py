"""Main Flet application shell and entry point for SkillGap."""

from __future__ import annotations

import flet as ft

from skillgap.services.analysis_service import AnalysisService
from skillgap.ui.state import AppState
from skillgap.ui.views.dashboard_view import DashboardView
from skillgap.ui.views.profile_view import ProfileView
from skillgap.ui.views.search_view import SearchView


def main(page: ft.Page) -> None:
    """Configure the Flet window, theme, navigation rail, and active views."""
    page.title = "SkillGap — Austrian Job Market Skill Analyzer"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.width = 1180
    page.window.height = 780
    page.padding = 0

    state = AppState(service=AnalysisService())
    search_view = SearchView(state)
    profile_view = ProfileView(state)
    dashboard_view = DashboardView(state)
    views: list[ft.Control] = [search_view, profile_view, dashboard_view]

    content_area = ft.Container(content=views[0], expand=True, padding=24)

    def handle_nav_change(event: ft.ControlEvent) -> None:
        index = event.control.selected_index or 0
        content_area.content = views[index]
        if index == 2:
            dashboard_view.refresh()
        page.update()

    rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=88,
        on_change=handle_nav_change,
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.SEARCH,
                selected_icon=ft.Icons.SEARCH,
                label="Search",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.PERSON_OUTLINE,
                selected_icon=ft.Icons.PERSON,
                label="My Skills",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.INSERT_CHART_OUTLINED,
                selected_icon=ft.Icons.INSERT_CHART,
                label="Dashboard",
            ),
        ],
    )

    page.add(
        ft.Row(
            expand=True,
            controls=[
                rail,
                ft.VerticalDivider(width=1),
                content_area,
            ],
        )
    )


def run_app() -> None:
    """Launch the SkillGap desktop/web Flet app."""
    ft.run(main)


if __name__ == "__main__":
    run_app()
