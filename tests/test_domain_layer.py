"""Tests for skill extraction, market demand ranking, and gap scoring."""

from __future__ import annotations

from skillgap.domain.demand_ranker import compute_salary_stats, rank_skill_demand
from skillgap.domain.gap_analyzer import analyze_skill_gap
from skillgap.domain.skill_extractor import SkillExtractor, load_skill_dictionary
from skillgap.models import JobPosting, SkillDefinition, UserProfile


def test_load_starter_skill_dictionary(project_root) -> None:
    skills = load_skill_dictionary(project_root / "data" / "skills_dictionary.json")
    assert len(skills) >= 20
    assert any(skill.id == "python" for skill in skills)


def test_skill_extraction_and_ranking(
    sample_catalog: list[SkillDefinition],
    sample_postings: list[JobPosting],
) -> None:
    extractor = SkillExtractor(sample_catalog)
    demands = rank_skill_demand(sample_postings, extractor, sample_catalog)

    assert demands[0].skill_id == "sql"
    assert demands[0].posting_count == 3
    assert demands[0].demand_percentage == 100.0


def test_gap_analysis_prioritizes_missing_skills(
    sample_catalog: list[SkillDefinition],
    sample_postings: list[JobPosting],
    sample_profile: UserProfile,
) -> None:
    extractor = SkillExtractor(sample_catalog)
    demands = rank_skill_demand(sample_postings, extractor, sample_catalog)
    result = analyze_skill_gap(demands, sample_profile)

    assert 0.0 < result.match_score < 100.0
    assert any(item.skill_id == "power_bi" for item in result.learning_roadmap)
    assert any(item.skill_id == "python" for item in result.matched_skills)


def test_salary_stats(sample_postings: list[JobPosting]) -> None:
    stats = compute_salary_stats(sample_postings)
    assert stats.sample_size == 3
    assert stats.min_salary == 45000.0
    assert stats.median_salary == 50000.0
    assert stats.max_salary == 60000.0
