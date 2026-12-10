"""Insights dashboard view showing gap score, roadmap, and interactive charts."""

from __future__ import annotations

import flet as ft

from skillgap.ui.components.charts import (
    build_coverage_radar_chart,
    build_salary_histogram_chart,
    build_top_skills_bar_chart,
)
from skillgap.ui.state import AppState


class DashboardView(ft.Column):
    """Display match score KPIs, prioritized learning roadmap, and market charts."""

    def __init__(self, state: AppState) -> None:
        super().__init__(expand=True, spacing=16, scroll=ft.ScrollMode.AUTO)
        self.state = state
        self.state.subscribe(self.refresh)

        self.kpi_row = ft.Row(spacing=12, wrap=True)
        self.charts_row = ft.Row(spacing=16, wrap=True)
        self.roadmap_column = ft.Column(spacing=8)

        self.controls = [
            ft.Text("Insights Dashboard", size=24, weight=ft.FontWeight.BOLD),
            self.kpi_row,
            ft.Divider(),
            self.charts_row,
            ft.Divider(),
            ft.Text("Prioritized Learning Roadmap", size=18, weight=ft.FontWeight.BOLD),
            self.roadmap_column,
        ]
        self.refresh()

    def refresh(self) -> None:
        """Rebuild KPI cards, charts, and learning roadmap from `state.last_report`.

        TODO (Darius - feature/dashboard-and-charts):
        - Polish responsive card sizing, legends, and interactive drill-down on missing skills
        - Export/share summary view if helpful for demo & documentation screenshots
        """
        self.kpi_row.controls.clear()
        self.charts_row.controls.clear()
        self.roadmap_column.controls.clear()

        report = self.state.last_report
        if report is None:
            self.kpi_row.controls.append(
                ft.Text(
                    "No market report yet. Run a search in the 'Search' tab to populate "
                    "the dashboard.",
                    italic=True,
                )
            )
            return

        gap = report.gap_analysis
        match_score = f"{gap.match_score:.1f}%" if gap else "0.0%"
        median_salary = (
            f"EUR {report.salary_stats.median_salary:,.0f}"
            if report.salary_stats.median_salary
            else "N/A"
        )
        missing_count = str(len(gap.missing_skills)) if gap else "0"

        self.kpi_row.controls.extend(
            [
                self._kpi_card("Match Score", match_score, ft.Icons.TRACK_CHANGES),
                self._kpi_card(
                    "Postings Analyzed", str(len(report.postings)), ft.Icons.WORK_OUTLINE
                ),
                self._kpi_card("Skills to Learn", missing_count, ft.Icons.SCHOOL_OUTLINED),
                self._kpi_card("Median Salary", median_salary, ft.Icons.EURO),
            ]
        )

        self.charts_row.controls.extend(
            [
                self._chart_card(
                    "Top Demanded Skills (%)",
                    build_top_skills_bar_chart(report.skill_demands),
                ),
                self._chart_card(
                    "Your Coverage vs. Market Demand",
                    build_coverage_radar_chart(gap),
                ),
                self._chart_card(
                    "Salary Distribution (EUR)",
                    build_salary_histogram_chart(report.salary_stats),
                ),
            ]
        )

        if gap and gap.learning_roadmap:
            for item in gap.learning_roadmap[:8]:
                self.roadmap_column.controls.append(
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.TRENDING_UP),
                        title=ft.Text(f"{item.skill_name} ({item.demand_percentage:.0f}% demand)"),
                        subtitle=ft.Text(item.recommendation),
                    )
                )
        else:
            self.roadmap_column.controls.append(
                ft.Text(
                    "You cover all top demanded skills for this search!",
                    color=ft.Colors.GREEN_700,
                )
            )

    @staticmethod
    def _kpi_card(title: str, value: str, icon: ft.IconData) -> ft.Card:
        return ft.Card(
            content=ft.Container(
                width=200,
                padding=14,
                content=ft.Column(
                    spacing=4,
                    controls=[
                        ft.Row([ft.Icon(icon, size=18), ft.Text(title, size=12)]),
                        ft.Text(value, size=22, weight=ft.FontWeight.BOLD),
                    ],
                ),
            )
        )

    @staticmethod
    def _chart_card(title: str, chart: ft.Control) -> ft.Card:
        return ft.Card(
            content=ft.Container(
                width=380,
                height=300,
                padding=14,
                content=ft.Column(
                    spacing=8,
                    controls=[
                        ft.Text(title, size=14, weight=ft.FontWeight.W_600),
                        ft.Container(content=chart, expand=True),
                    ],
                ),
            )
        )
