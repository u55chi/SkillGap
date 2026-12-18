"""Role & Austrian job market search view."""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from skillgap.data.adzuna_client import AdzunaAPIError
from skillgap.models import JobPosting, SearchQuery
from skillgap.ui.state import AppState

QUICK_PICK_ROLES: tuple[str, ...] = (
    "Data Analyst",
    "Software Developer",
    "ML Engineer",
    "Backend Developer",
)

AUSTRIAN_CITIES: tuple[str, ...] = (
    "Vienna",
    "Graz",
    "Linz",
    "Salzburg",
    "Innsbruck",
    "All Austria",
)


class SearchView(ft.Column):
    """Search for a target job title and Austrian location, then preview postings."""

    def __init__(
        self,
        state: AppState,
        on_navigate_dashboard: Callable[[], None] | None = None,
    ) -> None:
        super().__init__(expand=True, spacing=16, scroll=ft.ScrollMode.AUTO)
        self.state = state
        self.on_navigate_dashboard = on_navigate_dashboard

        initial_location = state.profile.target_location or "Vienna"
        if initial_location not in AUSTRIAN_CITIES:
            initial_location = "Vienna"

        self.role_input = ft.TextField(
            label="Target Role",
            value=state.profile.target_role,
            hint_text="e.g., Data Analyst, Software Developer",
            expand=True,
            on_submit=self._handle_search,
        )
        self.location_dropdown = ft.Dropdown(
            label="Location (Austria)",
            value=initial_location,
            width=210,
            editable=True,
            enable_filter=True,
            options=[ft.dropdown.Option(key=city, text=city) for city in AUSTRIAN_CITIES],
        )
        self.force_refresh_switch = ft.Switch(
            label="Bypass cache",
            value=False,
        )
        self.loading_ring = ft.ProgressRing(visible=False, width=20, height=20, stroke_width=2.5)
        self.search_button = ft.FilledButton(
            content="Analyze Market",
            icon=ft.Icons.SEARCH,
            on_click=self._handle_search,
        )
        self.dashboard_button = ft.OutlinedButton(
            content="View Dashboard",
            icon=ft.Icons.INSERT_CHART_OUTLINED,
            visible=False,
            on_click=self._handle_open_dashboard,
        )

        self.banner_text = ft.Text("", size=13, expand=True)
        self.banner_icon = ft.Icon(ft.Icons.INFO_OUTLINE, size=18)
        self.alert_banner = ft.Container(
            visible=False,
            padding=12,
            border_radius=8,
            content=ft.Row(
                spacing=10,
                controls=[
                    self.banner_icon,
                    self.banner_text,
                    ft.IconButton(
                        icon=ft.Icons.CLOSE,
                        icon_size=16,
                        tooltip="Dismiss",
                        on_click=self._dismiss_banner,
                    ),
                ],
            ),
        )

        self.status_text = ft.Text(
            "Enter a target role and location to analyze current job postings.",
            color=ft.Colors.GREY_700,
        )
        self.results_column = ft.Column(spacing=10)

        role_chips = ft.Row(
            wrap=True,
            spacing=8,
            controls=[
                ft.Text("Quick picks:", size=12, color=ft.Colors.GREY_700),
                *[
                    ft.Chip(
                        label=role,
                        on_click=lambda _e, r=role: self.select_quick_role(r),
                    )
                    for role in QUICK_PICK_ROLES
                ],
            ],
        )

        self.controls = [
            ft.Text("Role & Market Search", size=24, weight=ft.FontWeight.BOLD),
            ft.Text(
                "Loads live job postings from Adzuna Austria (or local sample data when "
                "API keys are not set yet).",
                color=ft.Colors.GREY_600,
            ),
            role_chips,
            ft.Row(
                spacing=12,
                wrap=True,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    self.role_input,
                    self.location_dropdown,
                    self.search_button,
                    self.loading_ring,
                ],
            ),
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    self.force_refresh_switch,
                    self.dashboard_button,
                ],
            ),
            self.alert_banner,
            self.status_text,
            ft.Divider(),
            self.results_column,
        ]

    def select_quick_role(self, role: str) -> None:
        """Populate the target role input from a quick-pick chip and run search."""
        self.role_input.value = role
        self._run_search_flow()

    def _dismiss_banner(self, _event: ft.ControlEvent) -> None:
        self.alert_banner.visible = False
        self._safe_update()

    def _show_banner(self, message: str, is_error: bool = False) -> None:
        self.alert_banner.visible = True
        self.alert_banner.bgcolor = ft.Colors.RED_50 if is_error else ft.Colors.AMBER_50
        self.alert_banner.border = ft.Border.all(
            1, ft.Colors.RED_200 if is_error else ft.Colors.AMBER_300
        )
        self.banner_icon.name = ft.Icons.ERROR_OUTLINE if is_error else ft.Icons.WARNING_AMBER
        self.banner_icon.color = ft.Colors.RED_700 if is_error else ft.Colors.AMBER_800
        self.banner_text.value = message
        self.banner_text.color = ft.Colors.RED_900 if is_error else ft.Colors.AMBER_900

    def _hide_banner(self) -> None:
        self.alert_banner.visible = False

    def _handle_open_dashboard(self, _event: ft.ControlEvent) -> None:
        if self.on_navigate_dashboard is not None:
            self.on_navigate_dashboard()

    def _handle_search(self, _event: ft.ControlEvent) -> None:
        self._run_search_flow()

    def _resolved_location(self) -> str:
        raw = (self.location_dropdown.value or self.location_dropdown.text or "").strip()
        if not raw or raw.lower() == "all austria":
            return "Austria"
        return raw

    def _set_loading(self, loading: bool) -> None:
        self.loading_ring.visible = loading
        self.search_button.disabled = loading
        self._safe_update()

    def _run_search_flow(self) -> None:
        """Validate inputs, run market search, and render cards or friendly errors."""
        role = (self.role_input.value or "").strip()
        location = self._resolved_location()
        if not role:
            self._show_banner("Please enter a target job title before searching.", is_error=True)
            self.status_text.value = "Search needs a job title."
            self.status_text.color = ft.Colors.RED_600
            self._safe_update()
            return

        self._hide_banner()
        self._set_loading(True)

        try:
            report = self.state.run_search(
                SearchQuery(role=role, location=location),
                force_refresh=bool(self.force_refresh_switch.value),
            )
        except AdzunaAPIError as exc:
            self._show_banner(str(exc), is_error=True)
            self.status_text.value = "Could not load job postings."
            self.status_text.color = ft.Colors.RED_600
            self._notify_snackbar("Market search failed. Check error banner for details.")
            return
        except Exception as exc:
            self._show_banner(f"Unexpected error during search: {exc}", is_error=True)
            self.status_text.value = "Search failed."
            self.status_text.color = ft.Colors.RED_600
            return
        finally:
            self._set_loading(False)

        if not report.postings:
            self._show_banner(
                f"No postings found for '{role}' in {location}. Try broader keywords or "
                "'All Austria'.",
                is_error=False,
            )
            self.status_text.value = "0 postings found."
            self.status_text.color = ft.Colors.AMBER_800
            self.dashboard_button.visible = False
        else:
            score = report.gap_analysis.match_score if report.gap_analysis else 0.0
            self.status_text.value = (
                f"Analyzed {len(report.postings)} postings ({self.state.data_mode}). "
                f"Match score: {score:.1f}%."
            )
            self.status_text.color = ft.Colors.GREEN_700
            self.dashboard_button.visible = True

        self._render_postings()
        self._safe_update()

    @staticmethod
    def _format_salary(posting: JobPosting) -> str:
        """Format salary range or midpoint in EUR."""
        if posting.salary_min is not None and posting.salary_max is not None:
            if abs(posting.salary_max - posting.salary_min) < 1:
                prefix = "Est. " if posting.salary_is_predicted else ""
                return f"{prefix}EUR {posting.salary_min:,.0f}"
            prefix = "Est. " if posting.salary_is_predicted else ""
            return f"{prefix}EUR {posting.salary_min:,.0f} - {posting.salary_max:,.0f}"
        if posting.average_salary is not None:
            prefix = "Est. " if posting.salary_is_predicted else ""
            return f"{prefix}EUR {posting.average_salary:,.0f}"
        return "Salary not listed"

    def _render_postings(self) -> None:
        """Render polished posting preview cards with salary badges and external links."""
        self.results_column.controls.clear()
        report = self.state.last_report
        if report is None or not report.postings:
            self.results_column.controls.append(ft.Text("No postings loaded yet.", italic=True))
            return

        for posting in report.postings[:10]:
            salary_label = self._format_salary(posting)
            salary_badge = ft.Container(
                bgcolor=ft.Colors.TEAL_50 if posting.average_salary else ft.Colors.GREY_100,
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=12,
                content=ft.Text(
                    salary_label,
                    size=12,
                    weight=ft.FontWeight.W_600,
                    color=ft.Colors.TEAL_800 if posting.average_salary else ft.Colors.GREY_700,
                ),
            )

            footer_controls: list[ft.Control] = [salary_badge]
            if posting.redirect_url:
                footer_controls.append(
                    ft.TextButton(
                        content="Open Posting",
                        icon=ft.Icons.OPEN_IN_NEW,
                        url=posting.redirect_url,
                    )
                )

            snippet = posting.description[:220] + (
                "..." if len(posting.description) > 220 else ""
            )

            self.results_column.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=14,
                        content=ft.Column(
                            spacing=6,
                            controls=[
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=[
                                        ft.Text(
                                            posting.title,
                                            weight=ft.FontWeight.BOLD,
                                            size=15,
                                            expand=True,
                                        ),
                                        ft.Text(
                                            posting.category_label or "Job Posting",
                                            size=11,
                                            color=ft.Colors.GREY_600,
                                        ),
                                    ],
                                ),
                                ft.Text(
                                    f"{posting.company} • {posting.location}",
                                    size=12,
                                    color=ft.Colors.GREY_700,
                                ),
                                ft.Text(snippet, size=12, color=ft.Colors.GREY_800),
                                ft.Row(
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                    controls=footer_controls,
                                ),
                            ],
                        ),
                    )
                )
            )

    def _notify_snackbar(self, message: str) -> None:
        try:
            page = self.page
        except RuntimeError:
            return
        page.show_dialog(ft.SnackBar(content=ft.Text(message)))

    def _safe_update(self) -> None:
        try:
            self.update()
        except RuntimeError:
            pass
