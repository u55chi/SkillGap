"""Aggregation of postings into ranked skill demand and salary statistics."""

from __future__ import annotations

import statistics
from collections import Counter

from skillgap.domain.skill_extractor import SkillExtractor
from skillgap.models import JobPosting, SalaryStats, SkillDefinition, SkillDemand


def rank_skill_demand(
    postings: list[JobPosting],
    extractor: SkillExtractor,
    skill_catalog: list[SkillDefinition],
) -> list[SkillDemand]:
    """Count and rank skills by how many job postings request them.

    TODO (Maksymilian - feature/skill-extraction-and-ranking):
    - Add category filtering and optional weighting for title vs. description hits
    """
    total = len(postings)
    if total == 0:
        return []

    counts: Counter[str] = Counter()
    for posting in postings:
        for skill_id in extractor.extract_from_posting(posting):
            counts[skill_id] += 1

    catalog_by_id = {skill.id: skill for skill in skill_catalog}
    ranked_pairs = sorted(
        counts.items(),
        key=lambda item: (-item[1], catalog_by_id[item[0]].name.lower()),
    )

    results: list[SkillDemand] = []
    for idx, (skill_id, count) in enumerate(ranked_pairs, start=1):
        skill = catalog_by_id[skill_id]
        pct = round((count / total) * 100.0, 1)
        results.append(
            SkillDemand(
                skill_id=skill.id,
                skill_name=skill.name,
                category=skill.category,
                posting_count=count,
                total_postings=total,
                demand_percentage=pct,
                rank=idx,
            )
        )
    return results


def compute_salary_stats(postings: list[JobPosting]) -> SalaryStats:
    """Compute descriptive salary statistics across postings with salary data."""
    salaries = [
        posting.average_salary
        for posting in postings
        if posting.average_salary is not None and posting.average_salary > 0
    ]
    if not salaries:
        return SalaryStats()

    return SalaryStats(
        sample_size=len(salaries),
        min_salary=round(min(salaries), 2),
        max_salary=round(max(salaries), 2),
        median_salary=round(statistics.median(salaries), 2),
        mean_salary=round(statistics.mean(salaries), 2),
        salaries=sorted(salaries),
    )
