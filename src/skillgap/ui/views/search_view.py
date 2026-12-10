"""Role & Austrian job market search view."""

from __future__ import annotations

import flet as ft

from skillgap.models import SearchQuery
from skillgap.ui.state import AppState


class SearchView(ft.Column):
    """Search for a target job title and Austrian location, then preview postings."""

    def __init__(self, state: AppState, on_navigate_dashboard: callable | None = None) -> None:
        super().__init__(expand=True, spacing=16, scroll=ft.ScrollMode.AUTO)
        self.state = state
        self.on_navigate_dashboard = on_navigate_dashboard

        self.role_input = ft.TextField(
            label="Target Role",
            value=state.profile.target_role,
            hint_text="e.g., Data Analyst, Software Developer",
            expand=True,
        )
        self.location_input = ft.TextField(
            label="Location (Austria)",
            value=state.profile.target_location,
            hint_text="e.g., Vienna, Graz, Linz",
            width=220,
        )
        self.status_text = ft.Text(
            "Enter a target role and location to analyze current job postings.",
            color=ft.Colors.GREY_700,
        )
        self.results_column = ft.Column(spacing=10)

        self.controls = [
            ft.Text("Role & Market Search", size=24, weight=ft.FontWeight.BOLD),
            ft.Text(
                "Loads live job postings from Adzuna Austria (or local sample data when "
                "API keys are not set yet).",
                color=ft.Colors.GREY_600,
            ),
            ft.Row(
                [
                    self.role_input,
                    self.location_input,
                    ft.FilledButton(
                        content="Analyze Market",
                        icon=ft.Icons.SEARCH,
                        on_click=self._handle_search,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            self.status_text,
            ft.Divider(),
            self.results_column,
        ]

    def _handle_search(self, _event: ft.ControlEvent) -> None:
        """Execute market search and render posting previews.

        TODO (Darius - feature/ui-navigation-and-search):
        - Add loading spinner / progress ring and friendly error banner
        - Add quick-pick role chips (Data Analyst, Software Developer, ML Engineer)
        - Add link/button to jump directly to the Insights Dashboard
        """
        role = (self.role_input.value or "").strip()
        location = (self.location_input.value or "").strip() or "Vienna"
        if not role:
            self.status_text.value = "Please enter a job title first."
            self.status_text.color = ft.Colors.RED_600
            self.update()
            return

        report = self.state.run_search(SearchQuery(role=role, location=location))
        source = "cached" if report.from_cache else "live/sample"
        self.status_text.value = (
            f"Analyzed {len(report.postings)} postings ({source}). "
            f"Match score: {report.gap_analysis.match_score if report.gap_analysis else 0.0:.1f}%."
        )
        self.status_text.color = ft.Colors.GREEN_700
        self._render_postings()
        self.update()

    def _render_postings(self) -> None:
        """Render a summary list of fetched job postings."""
        self.results_column.controls.clear()
        report = self.state.last_report
        if report is None or not report.postings:
            self.results_column.controls.append(ft.Text("No postings loaded yet."))
            return

        for posting in report.postings[:10]:
            salary_label = (
                f"Est. EUR {posting.average_salary:,.0f}"
                if posting.average_salary
                else "Salary not listed"
            )
            self.results_column.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=12,
                        content=ft.Column(
                            spacing=4,
                            controls=[
                                ft.Text(posting.title, weight=ft.FontWeight.BOLD, size=15),
                                ft.Text(
                                    f"{posting.company} • {posting.location} • {salary_label}",
                                    size=12,
                                    color=ft.Colors.GREY_700,
                                ),
                                ft.Text(
                                    posting.description[:220]
                                    + ("..." if len(posting.description) > 220 else ""),
                                    size=12,
                                ),
                            ],
                        ),
                    )
                )
            )
