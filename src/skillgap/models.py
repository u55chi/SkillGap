"""Typed domain and data transfer models shared across SkillGap layers."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import IntEnum

from pydantic import BaseModel, Field


class ProficiencyLevel(IntEnum):
    """User proficiency scale for a skill (1 = Beginner, 5 = Expert)."""

    BEGINNER = 1
    ELEMENTARY = 2
    INTERMEDIATE = 3
    ADVANCED = 4
    EXPERT = 5


class SkillDefinition(BaseModel):
    """Canonical skill entry loaded from the skill dictionary."""

    id: str
    name: str
    category: str
    aliases: list[str] = Field(default_factory=list)


class JobPosting(BaseModel):
    """Normalized representation of a job posting retrieved from Adzuna or cache."""

    id: str
    title: str
    company: str = "Unknown"
    location: str = "Austria"
    description: str = ""
    salary_min: float | None = None
    salary_max: float | None = None
    salary_is_predicted: bool = False
    redirect_url: str = ""
    created_at: datetime | None = None
    category_label: str = ""

    @property
    def average_salary(self) -> float | None:
        """Compute midpoint salary if min and/or max bounds are available."""
        if self.salary_min is not None and self.salary_max is not None:
            return (self.salary_min + self.salary_max) / 2.0
        return self.salary_min if self.salary_min is not None else self.salary_max


class SearchQuery(BaseModel):
    """Parameters defining a role and market search in Austria."""

    role: str = Field(min_length=1)
    location: str = "Vienna"
    country: str = "at"
    max_pages: int = Field(default=2, ge=1, le=5)
    results_per_page: int = Field(default=25, ge=5, le=50)


class UserSkill(BaseModel):
    """Skill and self-assessed proficiency belonging to the user's profile."""

    skill_id: str
    skill_name: str
    proficiency: ProficiencyLevel = ProficiencyLevel.INTERMEDIATE


class UserProfile(BaseModel):
    """Locally persisted user skill profile."""

    name: str = "Candidate"
    target_role: str = "Data Analyst"
    target_location: str = "Vienna"
    skills: list[UserSkill] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SkillDemand(BaseModel):
    """Aggregated market demand metrics for a single skill across postings."""

    skill_id: str
    skill_name: str
    category: str
    posting_count: int = Field(ge=0)
    total_postings: int = Field(ge=0)
    demand_percentage: float = Field(ge=0.0, le=100.0)
    rank: int = Field(ge=1)


class SkillGapItem(BaseModel):
    """Comparison between market demand and user proficiency for one skill."""

    skill_id: str
    skill_name: str
    category: str
    demand_percentage: float = Field(ge=0.0, le=100.0)
    posting_count: int = Field(ge=0)
    user_proficiency: int = Field(default=0, ge=0, le=5)
    status: str = "missing"  # "matched", "partial", "missing"
    priority_score: float = Field(default=0.0, ge=0.0)
    recommendation: str = ""


class SalaryStats(BaseModel):
    """Summary salary metrics and histogram buckets for a role search."""

    sample_size: int = 0
    min_salary: float | None = None
    max_salary: float | None = None
    median_salary: float | None = None
    mean_salary: float | None = None
    salaries: list[float] = Field(default_factory=list)


class GapAnalysisResult(BaseModel):
    """Complete gap analysis output comparing a user profile to market demand."""

    match_score: float = Field(ge=0.0, le=100.0)
    matched_skills: list[SkillGapItem] = Field(default_factory=list)
    missing_skills: list[SkillGapItem] = Field(default_factory=list)
    all_items: list[SkillGapItem] = Field(default_factory=list)
    learning_roadmap: list[SkillGapItem] = Field(default_factory=list)


class MarketAnalysisReport(BaseModel):
    """End-to-end payload returned by the analysis service to the Flet UI."""

    query: SearchQuery
    postings: list[JobPosting] = Field(default_factory=list)
    skill_demands: list[SkillDemand] = Field(default_factory=list)
    salary_stats: SalaryStats = Field(default_factory=SalaryStats)
    gap_analysis: GapAnalysisResult | None = None
    from_cache: bool = False
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
