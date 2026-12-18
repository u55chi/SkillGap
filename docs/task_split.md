# SkillGap — 24-Day Project Plan & Progress Tracker

**Team:** Darius-Andrei Schiopu & Maksymilian Loda  
**Timeline:** 24 Days (`Day 1` – `Day 24`, Dec 10, 2026 – Jan 2, 2027)  
**Buffer Reserved:** Days 22–24 (3 full days for PR merges, integration debugging, and final packaging)

> Check off tasks by changing `- [ ]` to `- [x]` as you complete them on your branch or in PRs.

---

## Branch Ownership Overview

| Branch | Owner | Focus | Primary Files |
| :--- | :--- | :--- | :--- |
| `feat/adzuna-api-and-cache` | Maksymilian Loda | Adzuna Austria REST client, retries/timeouts, SQLite cache & stale fallback | `src/skillgap/data/adzuna_client.py`, `src/skillgap/data/cache_store.py`, `src/skillgap/services/analysis_service.py`, `tests/test_data_layer.py` |
| `feat/skill-extraction-and-ranking` | Maksymilian Loda | Expanded Austrian skill dictionary, regex/alias extractor, demand ranking & salary stats | `data/skills_dictionary.json`, `src/skillgap/domain/skill_extractor.py`, `src/skillgap/domain/demand_ranker.py`, `tests/test_domain_layer.py` |
| `feat/gap-scoring-and-roadmap` | Maksymilian Loda | Proficiency-weighted gap scoring, prioritized recommendations & profile store hardening | `src/skillgap/domain/gap_analyzer.py`, `src/skillgap/data/profile_store.py`, `tests/test_domain_layer.py` |
| `feat/ui-search-and-profile` | Darius-Andrei Schiopu | Navigation shell, Role & Market Search view, Personal Skill Profile editor | `src/skillgap/ui/app.py`, `src/skillgap/ui/state.py`, `src/skillgap/ui/views/search_view.py`, `src/skillgap/ui/views/profile_view.py` |
| `feat/dashboard-and-charts` | Darius-Andrei Schiopu | Insights Dashboard layout, KPI cards, interactive Bar, Radar/Grouped & Salary Histogram charts | `src/skillgap/ui/views/dashboard_view.py`, `src/skillgap/ui/components/charts.py` |
| `docs/readme-flowchart-and-tests` | Both (Darius & Maksymilian) | Final README, prompting log & lessons learned, flowchart export, E2E tests, ZIP & PDF | `README.md`, `docs/architecture.md`, `docs/prompting_log.md`, `tests/test_app_integration.py` |

---

## 24-Day Schedule & Interactive Checklist

### Phase 1 — Foundation Setup & Core Data / Search Flow (Days 1–6)

#### Day 1–2: Environment, Adzuna Credentials & App Smoke Run (Both)
- [x] Initialize project structure, `.venv`, dependencies, and task branches (`main`)
- [x] Clone/pull latest `main`, activate `.venv`, run `pytest` and `python main.py` locally (Darius verified; Maksymilian pending)
- [ ] Register free Adzuna developer account at [developer.adzuna.com](https://developer.adzuna.com/) and create local `.env` with `ADZUNA_APP_ID` and `ADZUNA_APP_KEY` (Maksymilian, share test keys privately with Darius)
- [ ] Verify one live Adzuna `at` (Austria) API response in Python and inspect real posting descriptions/salaries (Maksymilian)

#### Days 3–6: Parallel Feature Sprint 1
**Maksymilian — Branch: `feat/adzuna-api-and-cache`**
- [ ] Implement retry with exponential backoff in `AdzunaClient.search_jobs` for timeouts, HTTP `429`, and transient `5xx` errors
- [ ] Handle empty results (`count == 0`), missing salary fields, and malformed JSON fields safely without crashing
- [ ] Strip HTML tags/entities from Adzuna posting titles and descriptions during normalization
- [ ] Enhance `CacheStore`: add cache age / entry count metadata, `prune_expired()`, and `allow_expired=True` fallback when offline
- [ ] Add `force_refresh: bool = False` option to `AnalysisService.analyze_market`
- [ ] Write unit tests with `httpx.MockTransport` covering success, pagination, timeouts, 429/5xx retries, and stale-cache fallback in `tests/test_data_layer.py`

**Darius — Branch: `feat/ui-search-and-profile`**
- [x] Polish `app.py` shell: clean header bar showing active data mode (`Live API` / `Cached` / `Sample Mode`) and target role
- [x] Upgrade `SearchView`: add quick-pick role chips (*Data Analyst*, *Software Developer*, *ML Engineer*, *Backend Developer*) and Austrian city dropdown/suggestions (*Vienna*, *Graz*, *Linz*, *Salzburg*, *Innsbruck*, *All Austria*)
- [x] Add `force_refresh` toggle ("Bypass cache") and loading indicator (`ProgressRing`) during searches
- [x] Display user-friendly error banner/snackbar on `AdzunaAPIError` or empty results
- [x] Polish posting cards in `SearchView` with company, location, formatted EUR salary badge, and clickable `redirect_url` button to open the full Adzuna posting

---

### Phase 2 — Domain Logic & Personal Profile Flow (Days 7–13)

#### Days 7–10: Parallel Feature Sprint 2
**Maksymilian — Branch: `feat/skill-extraction-and-ranking`**
- [ ] Expand `data/skills_dictionary.json` to 45–60+ curated skills covering Data, Software Engineering, Cloud/DevOps, and Austrian market languages (German/English variants)
- [ ] Test and harden `SkillExtractor` regex/token matching for edge-case symbols (`C#`, `C++`, `.NET`, `R`, `CI/CD`, `Power BI`, `Node.js`) so substring false positives never occur
- [ ] Add optional title-match awareness or category filtering in `rank_skill_demand`
- [ ] Handle salary edge cases in `compute_salary_stats` (hourly/monthly vs. annual outliers, missing min or max, `sample_size == 0`)
- [ ] Add comprehensive unit tests in `tests/test_domain_layer.py` using realistic German + English Austrian job snippets

**Darius — Branch: `feat/ui-search-and-profile` (continued)**
- [x] Upgrade `ProfileView`: add search input & category filter dropdown to quickly find skills from the catalog
- [x] Add inline proficiency controls (slider or 1–5 segmented selector) and a Delete/Remove button for each saved skill
- [x] Allow editing candidate name, default target role, and default Austrian location in `ProfileView`
- [x] Show immediate feedback banner + live updated Match Score badge whenever skills are added, updated, or removed
- [x] Verify profile persistence across app restarts (`local_data/user_profile.json`)
- [ ] Open PR & merge `feat/ui-search-and-profile` into `main` once `pytest` & `ruff check` pass (target: Day 11)

#### Days 11–13: Parallel Feature Sprint 3
**Maksymilian — Branch: `feat/gap-scoring-and-roadmap`**
- [ ] Refine `analyze_skill_gap` formula: calibrate weights for `matched` (level >= 3), `partial` (level 1–2), and `missing` (level 0)
- [ ] Generate tailored, actionable learning recommendations per skill (e.g., priority rank, demand %, target proficiency jump)
- [ ] Harden `ProfileStore` against corrupted/empty JSON files (safe backup + clean fallback) and add optional saved-role history
- [ ] Add unit tests for 0% match, 100% match, partial proficiency weighting, and empty postings in `tests/test_domain_layer.py`
- [ ] Open PR & merge `feat/adzuna-api-and-cache` and `feat/skill-extraction-and-ranking` into `main` (target: Day 13)

**Darius — Branch: `feat/dashboard-and-charts`**
- [ ] Design responsive `DashboardView` layout: top KPI row (Match Score %, Postings Analyzed, Matched vs. Missing Skills, Median Salary EUR)
- [ ] Polish `build_top_skills_bar_chart` in `src/skillgap/ui/components/charts.py`: clean horizontal/vertical labels, hover tooltips with exact count & %, color coding by matched vs. missing status
- [ ] Polish `build_coverage_radar_chart`: clear legend (*Market Demand* vs. *Your Coverage*), clean scaling, and automatic grouped `BarChart` fallback when `< 3` skills are present

---

### Phase 3 — Dashboard Polish, Documentation & Early Testing (Days 14–21)

#### Days 14–17: Parallel Feature Sprint 4
**Darius — Branch: `feat/dashboard-and-charts` (continued)**
- [ ] Polish `build_salary_histogram_chart`: adaptive EUR salary buckets (`30k–40k`, `40k–50k`, etc.), posting counts on hover, and median/mean summary badges
- [ ] Add chart view toggle or category filter on `DashboardView` (e.g., show Top 8 vs. Top 15 skills, Radar vs. Grouped Bar view)
- [ ] Build interactive Prioritized Learning Roadmap section showing priority badge, current vs. target proficiency, and concrete recommendation text
- [ ] Write UI/chart construction tests covering edge cases (0 postings, < 3 skills, no salary data, single salary value) in `tests/test_app_integration.py`
- [ ] Open PR & merge `feat/dashboard-and-charts` into `main` (target: Day 17)

**Maksymilian — Branch: `feat/gap-scoring-and-roadmap` + Integration**
- [ ] Open PR & merge `feat/gap-scoring-and-roadmap` into `main` (target: Day 15)
- [ ] Test end-to-end live Adzuna searches for multiple Austrian roles (*Data Analyst*, *Software Developer*, *DevOps Engineer*) and tune `skills_dictionary.json` aliases based on real missed skills
- [ ] Log extraction tuning prompts and fixes in `docs/prompting_log.md`

#### Days 18–21: Documentation, Flowchart & Pre-Buffer QA
**Both — Branch: `docs/readme-flowchart-and-tests`**
- [ ] Update `docs/prompting_log.md` with all key prompts, iterations, bugs caught, and AI-assisted ("vibe" coding) lessons learned (Both)
- [ ] Summarize prompting strategy and lessons learned in `README.md` (Both)
- [ ] Verify and polish the `"search role -> gap score"` flowchart in `docs/architecture.md` and export a crisp diagram/image for the PDF documentation (Both)
- [ ] Add end-to-end integration tests in `tests/test_app_integration.py` covering cached vs. live vs. fallback runs and full `AppState` transitions (Both)
- [ ] Capture clean UI screenshots of Search, Profile, and Dashboard views for `README.md` / PDF report (Darius)

---

### Phase 4 — Merging, Debugging & Final Deliverables (Days 22–24 — Reserved Buffer)

#### Day 22: Final Merges & Conflict Resolution
- [ ] Merge `docs/readme-flowchart-and-tests` and any remaining feature PRs into `main`
- [ ] Delete/clean up stale temporary files and confirm `.gitignore` keeps `.env`, `.venv/`, and `local_data/` untracked
- [ ] Pull clean `main` on both teammates' machines and run `pip install -r requirements.txt` + `pip install -e .`

#### Day 23: Full End-to-End Testing & Bug Fixing
- [ ] Run `pytest -v` and verify **100% passing** with zero skipped/broken tests
- [ ] Run `ruff check src tests main.py` and fix all typing/docstring/lint issues
- [ ] Manual QA walkthrough on fresh environment:
  - [ ] Search with live Adzuna API keys -> verify postings, cache creation, and second-search cache hit
  - [ ] Simulate offline / invalid key -> verify friendly error message or stale-cache fallback
  - [ ] Add/edit/remove skills in `ProfileView` -> restart app -> verify local persistence
  - [ ] Verify all 3 charts (`BarChart`, `RadarChart`/grouped bar, `Salary Histogram`) and KPI cards render cleanly on resize

#### Day 24: Packaging Deliverables & Submission Check
- [ ] Generate final documentation **PDF** containing: `README`, prompting strategy & lessons learned, and the `"search role -> gap score"` flowchart
- [ ] Create clean source code **ZIP** archive (excluding `.venv/`, `__pycache__/`, `.env`, `local_data/`, `.git/`)
- [ ] Final dry-run from the extracted ZIP folder in a fresh `.venv` to confirm it launches (`python main.py`) and passes `pytest`
- [ ] Submit ZIP + PDF deliverables!
