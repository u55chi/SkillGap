# SkillGap Architecture & Core Flow

## Layered Architecture

SkillGap separates responsibilities into four layers under `src/skillgap/`:

1. **Models & Config (`config.py`, `models.py`)**
   - Shared Pydantic data contracts (`SearchQuery`, `JobPosting`, `UserProfile`, `SkillDemand`, `GapAnalysisResult`, `SalaryStats`, `MarketAnalysisReport`).
   - Environment-driven `AppSettings` loaded from `.env` via `python-dotenv`.
2. **Data Layer (`src/skillgap/data/`)**
   - `adzuna_client.py`: Queries the Adzuna v1 REST API (`at` / Austria) with timeout/retry handling and normalizes raw JSON into `JobPosting`.
   - `cache_store.py`: Persists normalized search results in SQLite (`local_data/skillgap_cache.db`) with configurable TTL and stale-cache fallback.
   - `profile_store.py`: Persists `UserProfile` to `local_data/user_profile.json`.
3. **Domain Layer (`src/skillgap/domain/`)**
   - `skill_extractor.py`: Matches posting titles and descriptions against `data/skills_dictionary.json`.
   - `demand_ranker.py`: Aggregates skill frequencies, computes percentage demand & ranks, and derives salary summary statistics.
   - `gap_analyzer.py`: Compares market demand against user proficiencies to compute `match_score` and the prioritized `learning_roadmap`.
4. **Service & UI Layers (`src/skillgap/services/`, `src/skillgap/ui/`)**
   - `analysis_service.py`: Coordinates cache -> Adzuna API -> extraction -> ranking -> gap scoring.
   - `ui/`: Flet 1.x navigation shell (`app.py`), shared `AppState` (`state.py`), views (`search_view.py`, `profile_view.py`, `dashboard_view.py`), and `flet-charts` visualizations (`components/charts.py`).

## Flow Chart: "Search Role -> Gap Score"

```mermaid
flowchart TD
    A["User enters Role + Location in SearchView"] --> B["AppState.run_search(SearchQuery)"]
    B --> C{"Fresh entry in SQLite CacheStore?"}
    C -- Yes --> D["Load cached JobPostings"]
    C -- No --> E{"Adzuna API credentials configured?"}
    E -- Yes --> F["AdzunaClient.search_jobs(query)"]
    F -- Success --> G["Save JobPostings to CacheStore"]
    F -- Error / Timeout --> H{"Stale cache available?"}
    H -- Yes --> D
    H -- No --> I["Raise AdzunaAPIError & show UI alert"]
    E -- No --> J["Load local sample postings (dev fallback)"]
    D --> K["SkillExtractor matches skills_dictionary.json"]
    G --> K
    J --> K
    K --> L["rank_skill_demand + compute_salary_stats"]
    L --> M["Load UserProfile from ProfileStore"]
    M --> N["analyze_skill_gap(demands, profile)"]
    N --> O["Build MarketAnalysisReport"]
    O --> P["Update SearchView, Dashboard KPIs, Charts & Roadmap"]
```
