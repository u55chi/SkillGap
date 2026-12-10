"""Personal skill profile and proficiency management view."""

from __future__ import annotations

import flet as ft

from skillgap.models import ProficiencyLevel, UserSkill
from skillgap.ui.state import AppState


class ProfileView(ft.Column):
    """Allow the user to add, rate, and persist their personal skill profile."""

    def __init__(self, state: AppState) -> None:
        super().__init__(expand=True, spacing=16, scroll=ft.ScrollMode.AUTO)
        self.state = state

        self.skill_dropdown = ft.Dropdown(
            label="Add Skill",
            width=280,
            options=[
                ft.dropdown.Option(key=skill.id, text=f"{skill.name} ({skill.category})")
                for skill in state.service.skill_catalog
            ],
        )
        self.level_dropdown = ft.Dropdown(
            label="Proficiency (1-5)",
            width=180,
            value="3",
            options=[
                ft.dropdown.Option(key=str(int(level)), text=f"{int(level)} - {level.name.title()}")
                for level in ProficiencyLevel
            ],
        )
        self.feedback_text = ft.Text("", color=ft.Colors.GREEN_700)
        self.skills_list = ft.Column(spacing=8)

        self.controls = [
            ft.Text("My Skill Profile", size=24, weight=ft.FontWeight.BOLD),
            ft.Text(
                "Add the skills you already know and rate your proficiency from 1 (Beginner) "
                "to 5 (Expert). Your profile is saved locally.",
                color=ft.Colors.GREY_600,
            ),
            ft.Row(
                [
                    self.skill_dropdown,
                    self.level_dropdown,
                    ft.FilledButton(
                        content="Add / Update Skill",
                        icon=ft.Icons.ADD,
                        on_click=self._handle_add_skill,
                    ),
                ]
            ),
            self.feedback_text,
            ft.Divider(),
            self.skills_list,
        ]
        self._render_skills()

    def _handle_add_skill(self, _event: ft.ControlEvent) -> None:
        """Add or update a skill in the local profile.

        TODO (Darius - feature/profile-management):
        - Add search/filter by skill category and inline proficiency slider
        - Add remove button per skill chip/row and profile reset confirmation
        """
        skill_id = self.skill_dropdown.value
        if not skill_id:
            self.feedback_text.value = "Select a skill first."
            self.feedback_text.color = ft.Colors.RED_600
            self.update()
            return

        catalog_map = {s.id: s for s in self.state.service.skill_catalog}
        selected = catalog_map[skill_id]
        level = ProficiencyLevel(int(self.level_dropdown.value or "3"))

        updated_skills = [s for s in self.state.profile.skills if s.skill_id != skill_id]
        updated_skills.append(
            UserSkill(skill_id=selected.id, skill_name=selected.name, proficiency=level)
        )
        new_profile = self.state.profile.model_copy(update={"skills": updated_skills})
        self.state.update_profile(new_profile)

        self.feedback_text.value = f"Saved {selected.name} at level {int(level)}."
        self.feedback_text.color = ft.Colors.GREEN_700
        self._render_skills()
        self.update()

    def _render_skills(self) -> None:
        """Render the user's current skill rows."""
        self.skills_list.controls.clear()
        if not self.state.profile.skills:
            self.skills_list.controls.append(
                ft.Text("No skills added yet. Add your first skill above.", italic=True)
            )
            return

        for user_skill in sorted(self.state.profile.skills, key=lambda s: s.skill_name):
            self.skills_list.controls.append(
                ft.ListTile(
                    leading=ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE),
                    title=ft.Text(user_skill.skill_name),
                    subtitle=ft.Text(
                        f"Proficiency: {int(user_skill.proficiency)}/5 "
                        f"({user_skill.proficiency.name.title()})"
                    ),
                )
            )
