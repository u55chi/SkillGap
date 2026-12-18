"""Personal skill profile and proficiency management view."""

from __future__ import annotations

import flet as ft

from skillgap.models import ProficiencyLevel, SkillDefinition, UserSkill
from skillgap.ui.state import AppState


def _proficiency_badge_colors(level: ProficiencyLevel) -> tuple[str, str]:
    """Return background and text colors for proficiency badges."""
    if int(level) >= 4:
        return ft.Colors.GREEN_50, ft.Colors.GREEN_800
    if int(level) == 3:
        return ft.Colors.BLUE_50, ft.Colors.BLUE_800
    return ft.Colors.AMBER_50, ft.Colors.AMBER_900


class ProfileView(ft.Column):
    """Allow the user to manage candidate info, filter skills, and rate proficiencies."""

    def __init__(self, state: AppState) -> None:
        super().__init__(expand=True, spacing=16, scroll=ft.ScrollMode.AUTO)
        self.state = state
        self.state.subscribe(self._sync_match_badge)

        categories = sorted({skill.category for skill in state.service.skill_catalog})

        self.name_input = ft.TextField(
            label="Candidate Name",
            value=state.profile.name,
            width=220,
        )
        self.target_role_input = ft.TextField(
            label="Default Target Role",
            value=state.profile.target_role,
            width=240,
        )
        self.target_location_input = ft.TextField(
            label="Default Location (Austria)",
            value=state.profile.target_location,
            width=200,
        )

        self.skill_search_input = ft.TextField(
            label="Filter Skill Catalog",
            hint_text="Type e.g. Python, SQL, Docker...",
            width=240,
            on_change=self._handle_filter_change,
        )
        self.category_dropdown = ft.Dropdown(
            label="Category",
            width=220,
            value="All",
            on_select=self._handle_filter_change,
            options=[
                ft.dropdown.Option(key="All", text="All Categories"),
                *[ft.dropdown.Option(key=cat, text=cat) for cat in categories],
            ],
        )

        self.skill_dropdown = ft.Dropdown(
            label="Select Skill",
            width=280,
            options=[],
        )
        self.level_dropdown = ft.Dropdown(
            label="Proficiency (1-5)",
            width=190,
            value="3",
            options=[
                ft.dropdown.Option(
                    key=str(int(level)),
                    text=f"{int(level)} - {level.name.title()}",
                )
                for level in ProficiencyLevel
            ],
        )

        self.match_badge_text = ft.Text(
            "Match Score: Run a search to calculate",
            size=13,
            weight=ft.FontWeight.W_600,
            color=ft.Colors.INDIGO_800,
        )
        self.match_badge = ft.Container(
            bgcolor=ft.Colors.INDIGO_50,
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            border_radius=12,
            content=self.match_badge_text,
        )

        self.feedback_text = ft.Text("", color=ft.Colors.GREEN_700)
        self.skills_count_text = ft.Text("", size=13, color=ft.Colors.GREY_700)
        self.skills_list = ft.Column(spacing=8)

        self._refresh_catalog_options()
        self._sync_match_badge()
        self._render_skills()

        self.controls = [
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                wrap=True,
                controls=[
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text("My Skill Profile", size=24, weight=ft.FontWeight.BOLD),
                            ft.Text(
                                "Manage your target role and rate your skills (1 = Beginner, "
                                "5 = Expert). Saved locally.",
                                color=ft.Colors.GREY_600,
                            ),
                        ],
                    ),
                    self.match_badge,
                ],
            ),
            ft.Card(
                content=ft.Container(
                    padding=14,
                    content=ft.Column(
                        spacing=10,
                        controls=[
                            ft.Text("Candidate Settings", weight=ft.FontWeight.W_600, size=14),
                            ft.Row(
                                wrap=True,
                                spacing=12,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    self.name_input,
                                    self.target_role_input,
                                    self.target_location_input,
                                    ft.OutlinedButton(
                                        content="Save Profile Info",
                                        icon=ft.Icons.SAVE_OUTLINED,
                                        on_click=self._handle_save_metadata,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            ),
            ft.Card(
                content=ft.Container(
                    padding=14,
                    content=ft.Column(
                        spacing=12,
                        controls=[
                            ft.Text("Add Skill from Catalog", weight=ft.FontWeight.W_600, size=14),
                            ft.Row(
                                wrap=True,
                                spacing=12,
                                controls=[
                                    self.skill_search_input,
                                    self.category_dropdown,
                                ],
                            ),
                            ft.Row(
                                wrap=True,
                                spacing=12,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    self.skill_dropdown,
                                    self.level_dropdown,
                                    ft.FilledButton(
                                        content="Add / Update Skill",
                                        icon=ft.Icons.ADD,
                                        on_click=self._handle_add_skill,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
            ),
            self.feedback_text,
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text("Saved Skills", size=18, weight=ft.FontWeight.BOLD),
                    self.skills_count_text,
                ],
            ),
            self.skills_list,
        ]

    def filtered_catalog(self) -> list[SkillDefinition]:
        """Return skills matching the active search text and category filter."""
        search = (self.skill_search_input.value or "").strip().lower()
        category = self.category_dropdown.value or "All"

        matches: list[SkillDefinition] = []
        for skill in self.state.service.skill_catalog:
            if category != "All" and skill.category != category:
                continue
            if search:
                haystack = f"{skill.name} {skill.category} {' '.join(skill.aliases)}".lower()
                if search not in haystack:
                    continue
            matches.append(skill)
        return matches

    def _refresh_catalog_options(self) -> None:
        filtered = self.filtered_catalog()
        self.skill_dropdown.options = [
            ft.dropdown.Option(key=skill.id, text=f"{skill.name} ({skill.category})")
            for skill in filtered
        ]
        valid_ids = {skill.id for skill in filtered}
        if self.skill_dropdown.value not in valid_ids:
            self.skill_dropdown.value = filtered[0].id if filtered else None

    def _handle_filter_change(self, _event: ft.ControlEvent) -> None:
        self._refresh_catalog_options()
        self._safe_update()

    def _sync_match_badge(self) -> None:
        report = self.state.last_report
        if report is not None and report.gap_analysis is not None:
            score = report.gap_analysis.match_score
            self.match_badge_text.value = (
                f"Live Match Score: {score:.1f}% ({report.query.role})"
            )
        else:
            self.match_badge_text.value = "Match Score: Run a search to calculate"

    def _handle_save_metadata(self, _event: ft.ControlEvent) -> None:
        """Persist candidate name, default target role, and location."""
        name = (self.name_input.value or "").strip() or "Candidate"
        role = (self.target_role_input.value or "").strip() or "Data Analyst"
        location = (self.target_location_input.value or "").strip() or "Vienna"

        updated = self.state.profile.model_copy(
            update={
                "name": name,
                "target_role": role,
                "target_location": location,
            }
        )
        self.state.update_profile(updated)
        self.feedback_text.value = f"Saved profile settings for {name} ({role} in {location})."
        self.feedback_text.color = ft.Colors.GREEN_700
        self._safe_update()

    def _handle_add_skill(self, _event: ft.ControlEvent) -> None:
        """Add or update a skill in the local profile."""
        skill_id = self.skill_dropdown.value
        if not skill_id:
            self.feedback_text.value = "Select a skill from the catalog first."
            self.feedback_text.color = ft.Colors.RED_600
            self._safe_update()
            return

        level = ProficiencyLevel(int(self.level_dropdown.value or "3"))
        self.upsert_skill(skill_id, level)

    def upsert_skill(self, skill_id: str, level: ProficiencyLevel) -> None:
        """Add or update a skill's proficiency and persist the profile."""
        catalog_map = {s.id: s for s in self.state.service.skill_catalog}
        selected = catalog_map[skill_id]

        updated_skills = [s for s in self.state.profile.skills if s.skill_id != skill_id]
        updated_skills.append(
            UserSkill(skill_id=selected.id, skill_name=selected.name, proficiency=level)
        )
        new_profile = self.state.profile.model_copy(update={"skills": updated_skills})
        self.state.update_profile(new_profile)

        self.feedback_text.value = self._feedback_with_score(
            f"Saved {selected.name} at level {int(level)} ({level.name.title()})."
        )
        self.feedback_text.color = ft.Colors.GREEN_700
        self._render_skills()
        self._safe_update()

    def remove_skill(self, skill_id: str) -> None:
        """Remove a skill from the user's profile and recompute match score."""
        removed = next((s for s in self.state.profile.skills if s.skill_id == skill_id), None)
        updated_skills = [s for s in self.state.profile.skills if s.skill_id != skill_id]
        new_profile = self.state.profile.model_copy(update={"skills": updated_skills})
        self.state.update_profile(new_profile)

        label = removed.skill_name if removed else skill_id
        self.feedback_text.value = self._feedback_with_score(f"Removed {label} from profile.")
        self.feedback_text.color = ft.Colors.AMBER_900
        self._render_skills()
        self._safe_update()

    def _feedback_with_score(self, base_message: str) -> str:
        if self.state.last_report and self.state.last_report.gap_analysis is not None:
            score = self.state.last_report.gap_analysis.match_score
            return f"{base_message} Updated match score: {score:.1f}%."
        return base_message

    def _render_skills(self) -> None:
        """Render saved skills with category badge, inline slider, and remove button."""
        self.skills_list.controls.clear()
        skills = sorted(self.state.profile.skills, key=lambda s: s.skill_name.lower())
        self.skills_count_text.value = f"{len(skills)} skill(s)"

        if not skills:
            self.skills_list.controls.append(
                ft.Text("No skills added yet. Add your first skill above.", italic=True)
            )
            return

        catalog_map = {s.id: s for s in self.state.service.skill_catalog}

        for user_skill in skills:
            catalog_entry = catalog_map.get(user_skill.skill_id)
            category = catalog_entry.category if catalog_entry else "General"
            bg, fg = _proficiency_badge_colors(user_skill.proficiency)

            level_badge = ft.Container(
                bgcolor=bg,
                padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                border_radius=12,
                content=ft.Text(
                    f"{int(user_skill.proficiency)}/5 • {user_skill.proficiency.name.title()}",
                    size=12,
                    weight=ft.FontWeight.W_600,
                    color=fg,
                ),
            )

            slider = ft.Slider(
                min=1,
                max=5,
                divisions=4,
                value=int(user_skill.proficiency),
                label="{value}",
                width=180,
                on_change_end=lambda e, sid=user_skill.skill_id: self.upsert_skill(
                    sid, ProficiencyLevel(round(float(e.control.value or 3)))
                ),
            )

            self.skills_list.controls.append(
                ft.Card(
                    content=ft.Container(
                        padding=12,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            wrap=True,
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            controls=[
                                ft.Column(
                                    spacing=2,
                                    width=220,
                                    controls=[
                                        ft.Text(
                                            user_skill.skill_name,
                                            weight=ft.FontWeight.BOLD,
                                            size=15,
                                        ),
                                        ft.Text(category, size=12, color=ft.Colors.GREY_600),
                                    ],
                                ),
                                ft.Row(
                                    spacing=8,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                    controls=[
                                        level_badge,
                                        slider,
                                        ft.IconButton(
                                            icon=ft.Icons.DELETE_OUTLINE,
                                            icon_color=ft.Colors.RED_600,
                                            tooltip=f"Remove {user_skill.skill_name}",
                                            on_click=lambda _e, sid=user_skill.skill_id: (
                                                self.remove_skill(sid)
                                            ),
                                        ),
                                    ],
                                ),
                            ],
                        ),
                    )
                )
            )

    def _safe_update(self) -> None:
        try:
            self.update()
        except RuntimeError:
            pass
