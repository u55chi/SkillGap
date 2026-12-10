"""Compute user-to-market match score, missing skills, and learning roadmap."""

from __future__ import annotations

from skillgap.models import GapAnalysisResult, SkillDemand, SkillGapItem, UserProfile


def analyze_skill_gap(
    demands: list[SkillDemand],
    profile: UserProfile,
    top_n: int = 15,
) -> GapAnalysisResult:
    """Compare ranked market demand against the user's skill profile.

    TODO (Maksymilian - feature/gap-scoring-and-roadmap):
    - Refine proficiency weighting and target-threshold calibration
    - Generate actionable, skill-specific learning recommendations
    """
    if not demands:
        return GapAnalysisResult(match_score=0.0)

    user_proficiencies = {skill.skill_id: int(skill.proficiency) for skill in profile.skills}
    relevant_demands = demands[:top_n]

    total_weight = sum(item.demand_percentage for item in relevant_demands) or 1.0
    earned_weight = 0.0

    all_items: list[SkillGapItem] = []
    matched_skills: list[SkillGapItem] = []
    missing_skills: list[SkillGapItem] = []

    for demand in relevant_demands:
        proficiency = user_proficiencies.get(demand.skill_id, 0)
        if proficiency >= 3:
            status = "matched"
            coverage_ratio = 1.0
            recommendation = f"Strong coverage in {demand.skill_name}; highlight in your CV."
        elif proficiency > 0:
            status = "partial"
            coverage_ratio = proficiency / 3.0
            recommendation = f"Deepen {demand.skill_name} from level {proficiency} to 3+."
        else:
            status = "missing"
            coverage_ratio = 0.0
            recommendation = (
                f"High-impact gap: requested in {demand.demand_percentage:.0f}% of postings."
            )

        earned_weight += demand.demand_percentage * coverage_ratio
        priority_score = round(demand.demand_percentage * (1.0 - coverage_ratio), 1)

        item = SkillGapItem(
            skill_id=demand.skill_id,
            skill_name=demand.skill_name,
            category=demand.category,
            demand_percentage=demand.demand_percentage,
            posting_count=demand.posting_count,
            user_proficiency=proficiency,
            status=status,
            priority_score=priority_score,
            recommendation=recommendation,
        )
        all_items.append(item)
        if status == "matched":
            matched_skills.append(item)
        else:
            missing_skills.append(item)

    match_score = round((earned_weight / total_weight) * 100.0, 1)
    roadmap = sorted(missing_skills, key=lambda item: (-item.priority_score, item.skill_name))

    return GapAnalysisResult(
        match_score=match_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        all_items=all_items,
        learning_roadmap=roadmap,
    )
