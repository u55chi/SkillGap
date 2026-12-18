"""Main Flet application shell and entry point for SkillGap."""

from __future__ import annotations

import flet as ft

from skillgap.services.analysis_service import AnalysisService
from skillgap.ui.state import AppState
from skillgap.ui.views.dashboard_view import DashboardView
from skillgap.ui.views.profile_view import ProfileView
from skillgap.ui.views.search_view import SearchView


def _mode_colors(mode: str) -> tuple[str, str]:
    """Return background and foreground colors for a data mode badge."""
    if mode == "Live API":
        return ft.Colors.GREEN_50, ft.Colors.GREEN_800
    if mode == "Cached":
        return ft.Colors.AMBER_50, ft.Colors.AMBER_900
    return ft.Colors.BLUE_50, ft.Colors.BLUE_800


def main(page: ft.Page) -> None:
    """Configure the Flet window, header bar, navigation rail, and active views."""
    page.title = "SkillGap — Austrian Job Market Skill Analyzer"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.width = 1220
    page.window.height = 800
    page.padding = 0

    state = AppState(service=AnalysisService())

    role_badge_text = ft.Text(
        f"Target: {state.current_role_label}",
        size=13,
        color=ft.Colors.GREY_800,
    )
    mode_badge_text = ft.Text(state.data_mode, size=12, weight=ft.FontWeight.W_600)
    mode_badge = ft.Container(
        content=mode_badge_text,
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        border_radius=12,
    )
    match_badge_text = ft.Text("Match: --", size=12, weight=ft.FontWeight.W_600)
    match_badge = ft.Container(
        content=match_badge_text,
        bgcolor=ft.Colors.INDIGO_50,
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
        border_radius=12,
    )

    def sync_header() -> None:
        bg, fg = _mode_colors(state.data_mode)
        mode_badge.bgcolor = bg
        mode_badge_text.value = state.data_mode
        mode_badge_text.color = fg
        role_badge_text.value = f"Target: {state.current_role_label}"
        if state.last_report and state.last_report.gap_analysis is not None:
            score = state.last_report.gap_analysis.match_score
            match_badge_text.value = f"Match: {score:.1f}%"
            match_badge_text.color = ft.Colors.INDIGO_800
        else:
            match_badge_text.value = "Match: --"
            match_badge_text.color = ft.Colors.GREY_700

    sync_header()
    state.subscribe(sync_header)

    content_area = ft.Container(expand=True, padding=24)

    def switch_tab(index: int) -> None:
        rail.selected_index = index
        content_area.content = views[index]
        if index == 2:
            dashboard_view.refresh()
        sync_header()
        page.update()

    search_view = SearchView(state, on_navigate_dashboard=lambda: switch_tab(2))
    profile_view = ProfileView(state)
    dashboard_view = DashboardView(state)
    views: list[ft.Control] = [search_view, profile_view, dashboard_view]
    content_area.content = views[0]

    def handle_nav_change(event: ft.ControlEvent) -> None:
        switch_tab(event.control.selected_index or 0)

    rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=92,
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

    header_bar = ft.Container(
        padding=ft.Padding.symmetric(horizontal=24, vertical=12),
        bgcolor=ft.Colors.GREY_50,
        border=ft.Border.only(bottom=ft.BorderSide(1, ft.Colors.GREY_300)),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Icon(ft.Icons.AUTO_GRAPH, color=ft.Colors.BLUE_700),
                        ft.Text("SkillGap", size=18, weight=ft.FontWeight.BOLD),
                        ft.Text(
                            "Austria Job Market Analyzer",
                            size=13,
                            color=ft.Colors.GREY_600,
                        ),
                    ],
                ),
                ft.Row(
                    spacing=10,
                    controls=[role_badge_text, match_badge, mode_badge],
                ),
            ],
        ),
    )

    page.add(
        ft.Column(
            expand=True,
            spacing=0,
            controls=[
                header_bar,
                ft.Row(
                    expand=True,
                    spacing=0,
                    controls=[
                        rail,
                        ft.VerticalDivider(width=1),
                        content_area,
                    ],
                ),
            ],
        )
    )


def run_app() -> None:
    """Launch the SkillGap desktop/web Flet app."""
    ft.run(main)


if __name__ == "__main__":
    run_app()
