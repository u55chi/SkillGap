"""Keyword and phrase extraction of skills from job postings."""

from __future__ import annotations

import json
import re
from pathlib import Path

from skillgap.models import JobPosting, SkillDefinition


def load_skill_dictionary(path: Path) -> list[SkillDefinition]:
    """Load canonical skill definitions and aliases from JSON."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [SkillDefinition.model_validate(item) for item in payload.get("skills", [])]


class SkillExtractor:
    """Match job titles and descriptions against a curated skill dictionary."""

    def __init__(self, skills: list[SkillDefinition]) -> None:
        self.skills = skills
        self._patterns: dict[str, re.Pattern[str]] = {
            skill.id: self._compile_pattern(skill) for skill in skills
        }

    @staticmethod
    def _compile_pattern(skill: SkillDefinition) -> re.Pattern[str]:
        """Compile a case-insensitive boundary-aware regex for all skill aliases."""
        terms = sorted({skill.name, *skill.aliases}, key=len, reverse=True)
        escaped = [re.escape(term) for term in terms if term.strip()]
        joined = "|".join(escaped)
        return re.compile(rf"(?<![\w+#.])(?:{joined})(?![\w+#.])", re.IGNORECASE)

    def extract_from_text(self, text: str) -> set[str]:
        """Return the set of canonical `skill_id` values detected in `text`.

        TODO (Maksymilian - feature/skill-extraction-and-ranking):
        - Improve handling of punctuation/special tech names (e.g., C#, C++, .NET, R)
        - Support German/English compound terms and HTML tag stripping from snippets
        """
        if not text:
            return set()
        return {
            skill_id for skill_id, pattern in self._patterns.items() if pattern.search(text)
        }

    def extract_from_posting(self, posting: JobPosting) -> set[str]:
        """Extract canonical skills from both a posting's title and description."""
        combined = f"{posting.title}\n{posting.description}"
        return self.extract_from_text(combined)
