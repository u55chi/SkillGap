"""Domain logic layer: skill extraction, market demand ranking, and gap scoring."""

from skillgap.domain.demand_ranker import compute_salary_stats, rank_skill_demand
from skillgap.domain.gap_analyzer import analyze_skill_gap
from skillgap.domain.skill_extractor import SkillExtractor, load_skill_dictionary

__all__ = [
    "SkillExtractor",
    "analyze_skill_gap",
    "compute_salary_stats",
    "load_skill_dictionary",
    "rank_skill_demand",
]
