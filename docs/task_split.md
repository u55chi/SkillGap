# SkillGap Task Breakdown & Team Split

Team: **Darius-Andrei Schiopu** & **Maksymilian Loda**

## Branch Strategy

All feature branches were created from the initialized `main` foundation. Merge each completed feature into `main` via Pull Request after `pytest` and `ruff check` pass.

| Branch | Owner | Scope | Primary Files |
| :--- | :--- | :--- | :--- |
| `feat/adzuna-api-and-cache` | Maksymilian Loda | Adzuna Austria client, pagination, retries/timeouts, SQLite TTL cache & stale fallback | `src/skillgap/data/adzuna_client.py`, `src/skillgap/data/cache_store.py`, `tests/test_data_layer.py` |
| `feat/skill-extraction-and-ranking` | Maksymilian Loda | Curated Austrian skill dictionary, alias/regex extraction, demand ranking & salary stats | `data/skills_dictionary.json`, `src/skillgap/domain/skill_extractor.py`, `src/skillgap/domain/demand_ranker.py`, `tests/test_domain_layer.py` |
| `feat/gap-scoring-and-roadmap` | Maksymilian Loda | Proficiency-weighted gap scoring, missing/partial classification, learning recommendations & profile backup | `src/skillgap/domain/gap_analyzer.py`, `src/skillgap/data/profile_store.py`, `tests/test_domain_layer.py` |
| `feat/ui-search-and-profile` | Darius-Andrei Schiopu | Navigation shell, Role & Market Search view (filters, loading state, job cards), Personal Skill Profile editor | `src/skillgap/ui/app.py`, `src/skillgap/ui/state.py`, `src/skillgap/ui/views/search_view.py`, `src/skillgap/ui/views/profile_view.py` |
| `feat/dashboard-and-charts` | Darius-Andrei Schiopu | Insights Dashboard layout, KPI cards, interactive BarChart, Radar/Grouped coverage chart, Salary Histogram | `src/skillgap/ui/views/dashboard_view.py`, `src/skillgap/ui/components/charts.py` |
| `docs/readme-flowchart-and-tests` | Both (Darius & Maksymilian) | Final README, prompting log & lessons learned, flowchart export, end-to-end tests, ZIP & PDF deliverables | `README.md`, `docs/architecture.md`, `docs/prompting_log.md`, `tests/test_app_integration.py` |

---

## Detailed Task Checklist

### Maksymilian Loda (Data Layer & Domain Logic)
1. **Adzuna API Client (`feat/adzuna-api-and-cache`)**
   - Register free Adzuna developer credentials (`ADZUNA_APP_ID`, `ADZUNA_APP_KEY`) and test against `https://api.adzuna.com/v1/api/jobs/at/search/1`.
   - Implement exponential backoff / retry handling for timeouts, HTTP 429 rate limits, and 5xx errors.
   - Handle empty results cleanly and strip HTML snippets if returned in descriptions.
   - Write mocked HTTP unit tests (`httpx.MockTransport`) in `tests/test_data_layer.py`.
2. **SQLite Cache (`feat/adzuna-api-and-cache`)**
   - Add cache metadata (result count, age) and `allow_expired` fallback when Adzuna is unreachable.
   - Add cache invalidation / manual refresh flag (`force_refresh`) in `AnalysisService.analyze_market`.
3. **Skill Dictionary & Extraction (`feat/skill-extraction-and-ranking`)**
   - Expand `data/skills_dictionary.json` with more Austrian market terms (German/English variants, cloud/data/software tools).
   - Verify tricky tokens (`C#`, `C++`, `.NET`, `R`, `SQL`, `CI/CD`, `Power BI`) with unit tests so false positives (e.g., matching `"r"` inside normal words) never happen.
4. **Demand Ranking & Salary Stats (`feat/skill-extraction-and-ranking`)**
   - Compute posting counts, percentage demand, rank ordering, and clean salary bounds/outliers.
5. **Gap Scoring & Roadmap (`feat/gap-scoring-and-roadmap`)**
   - Refine `analyze_skill_gap` weighting across proficiency levels (1–5) and demand percentage.
   - Generate clear, role-relevant recommendations per missing/partial skill.
   - Harden `ProfileStore` against malformed JSON and support saving multiple target roles/history if desired.

### Darius-Andrei Schiopu (UI, User Flow & Visualizations)
1. **App Shell & Search Experience (`feat/ui-search-and-profile`)**
   - Polish `app.py` theme, header/status bar (showing Live vs. Cached vs. Sample mode), and smooth view switching.
   - Enhance `SearchView` with quick-pick role chips (e.g., *Data Analyst*, *Software Developer*, *ML Engineer*), Austrian city dropdown/suggestions (*Vienna, Graz, Linz, Salzburg, Innsbruck*), loading indicator, error snackbar/banner, and clickable job posting links (`redirect_url`).
2. **Personal Skill Profile View (`feat/ui-search-and-profile`)**
   - Add category filter & search box for adding skills quickly.
   - Add inline proficiency sliders/dropdowns, skill removal button, and clear visual badges for beginner vs. advanced skills.
   - Show immediate feedback when updating skills (recomputing match score live).
3. **Insights Dashboard & Charts (`feat/dashboard-and-charts`)**
   - Build responsive KPI summary cards (Match Score, Postings Analyzed, Missing Skills, Median Salary).
   - Polish `build_top_skills_bar_chart`: interactive tooltips, readable labels, category/color styling.
   - Polish `build_coverage_radar_chart` (plus grouped bar toggle or fallback when < 3 skills).
   - Polish `build_salary_histogram_chart`: clean EUR salary ranges, count tooltips, median marker/annotation.
   - Build interactive Prioritized Learning Roadmap list highlighting high-demand missing skills.

### Shared Tasks (Both Teammates — `docs/readme-flowchart-and-tests`)
1. **Prompting Log & Strategy**: Record real prompts, iterations, and AI lessons learned in `docs/prompting_log.md` and summarize them in `README.md`.
2. **Flowchart**: Export/render the "search role -> gap score" flowchart (`docs/architecture.md`) for the final PDF documentation.
3. **Integration Testing & QA**: Run full app flows with live Adzuna keys, verify offline/cached behavior, run `pytest` and `ruff check`.
4. **Final Deliverables**: Package clean source code ZIP and export final PDF documentation.
