"""Interactive Flet chart builders for the SkillGap Insights Dashboard."""

from __future__ import annotations

import flet as ft
import flet_charts as fch

from skillgap.models import GapAnalysisResult, SalaryStats, SkillDemand


def build_top_skills_bar_chart(
    demands: list[SkillDemand],
    limit: int = 8,
) -> ft.Control:
    """Build a bar chart displaying the most in-demand skills by posting percentage.

    TODO (Darius - feature/dashboard-and-charts):
    - Add interactive tooltips, responsive label truncation, and color coding by category
    """
    top = demands[:limit]
    if not top:
        return ft.Text("Run a role search to view top demanded skills.", italic=True)

    groups = [
        fch.BarChartGroup(
            x=idx,
            rods=[
                fch.BarChartRod(
                    from_y=0,
                    to_y=item.demand_percentage,
                    width=22,
                    color=ft.Colors.BLUE_600,
                    border_radius=4,
                    tooltip=f"{item.skill_name}: {item.demand_percentage:.1f}%",
                )
            ],
        )
        for idx, item in enumerate(top)
    ]

    labels = [
        fch.ChartAxisLabel(value=idx, label=ft.Text(item.skill_name[:10], size=11))
        for idx, item in enumerate(top)
    ]

    return fch.BarChart(
        expand=True,
        interactive=True,
        min_y=0,
        max_y=100,
        groups=groups,
        left_axis=fch.ChartAxis(label_size=36, title=ft.Text("% Postings"), title_size=24),
        bottom_axis=fch.ChartAxis(labels=labels, label_size=28),
        horizontal_grid_lines=fch.ChartGridLines(
            color=ft.Colors.GREY_300, width=1, dash_pattern=[3, 3]
        ),
    )


def build_coverage_radar_chart(
    gap_analysis: GapAnalysisResult | None,
    limit: int = 6,
) -> ft.Control:
    """Build a radar chart comparing market demand vs. user skill coverage.

    TODO (Darius - feature/dashboard-and-charts):
    - Refine legend, hover styling, and fallback to grouped BarChart when < 3 skills
    """
    if gap_analysis is None or len(gap_analysis.all_items) < 3:
        return ft.Text(
            "Need at least 3 ranked skills to render the coverage radar chart.",
            italic=True,
        )

    items = gap_analysis.all_items[:limit]
    market_entries = [fch.RadarDataSetEntry(value=item.demand_percentage) for item in items]
    user_entries = [
        fch.RadarDataSetEntry(value=min(100.0, (item.user_proficiency / 5.0) * 100.0))
        for item in items
    ]

    return fch.RadarChart(
        expand=True,
        tick_count=4,
        data_sets=[
            fch.RadarDataSet(
                entries=market_entries,
                border_color=ft.Colors.BLUE_600,
                fill_color=ft.Colors.with_opacity(0.25, ft.Colors.BLUE_600),
            ),
            fch.RadarDataSet(
                entries=user_entries,
                border_color=ft.Colors.GREEN_600,
                fill_color=ft.Colors.with_opacity(0.30, ft.Colors.GREEN_600),
            ),
        ],
        titles=[fch.RadarChartTitle(text=item.skill_name) for item in items],
    )


def build_salary_histogram_chart(
    salary_stats: SalaryStats,
    bins: int = 5,
) -> ft.Control:
    """Build a salary distribution histogram from available posting salaries.

    TODO (Darius - feature/dashboard-and-charts):
    - Compute adaptive EUR salary buckets (e.g., 35k-45k, 45k-55k) and render as BarChart
    - Show median/mean callout badges and handle single-value edge cases
    """
    if salary_stats.sample_size == 0 or not salary_stats.salaries:
        return ft.Text("No salary data available for this search.", italic=True)

    low = min(salary_stats.salaries)
    high = max(salary_stats.salaries)
    step = max((high - low) / bins, 1.0)

    bucket_counts = [0] * bins
    for salary in salary_stats.salaries:
        index = min(int((salary - low) / step), bins - 1)
        bucket_counts[index] += 1

    max_count = max(bucket_counts) if bucket_counts else 1
    groups = [
        fch.BarChartGroup(
            x=idx,
            rods=[
                fch.BarChartRod(
                    from_y=0,
                    to_y=count,
                    width=26,
                    color=ft.Colors.TEAL_600,
                    border_radius=4,
                )
            ],
        )
        for idx, count in enumerate(bucket_counts)
    ]
    labels = [
        fch.ChartAxisLabel(
            value=idx,
            label=ft.Text(f"{int((low + idx * step) / 1000)}k", size=11),
        )
        for idx in range(bins)
    ]

    return fch.BarChart(
        expand=True,
        interactive=True,
        min_y=0,
        max_y=max(max_count + 1, 2),
        groups=groups,
        left_axis=fch.ChartAxis(label_size=32, title=ft.Text("Postings"), title_size=22),
        bottom_axis=fch.ChartAxis(labels=labels, label_size=28),
    )
