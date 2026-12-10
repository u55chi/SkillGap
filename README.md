# SkillGap

**Find Out What Skills the Job Market Wants From You**

A Python + Flet application that analyzes live job postings in Austria (`at`) via the Adzuna REST API and shows which in-demand skills you already have, which you are missing, and what to learn first.

- **Team:** Darius-Andrei Schiopu & Maksymilian Loda

---

## Core Features

1. **Role & Market Search:** Search target job titles and Austrian locations (`Vienna`, `Graz`, `Linz`, etc.) via the Adzuna API with local SQLite caching and sample fallback when offline/unconfigured.
2. **Skill Extraction & Demand Ranking:** Detect canonical skills and aliases from job descriptions using `data/skills_dictionary.json` and rank them by posting frequency.
3. **Personal Skill Profile & Gap Analysis:** Maintain your personal skill list and proficiency levels (1–5) locally, compute a weighted match score, and generate a prioritized learning roadmap.
4. **Insights Dashboard:** Interactive `flet-charts` visualizations for top demanded skills (bar chart), skill coverage vs. market demand (radar chart), and salary distribution (histogram).

---

## Project Structure

```text
SkillGap/
├── main.py                      # Entry point launching the Flet app
├── pyproject.toml               # Package metadata, dependencies, pytest & ruff config
├── requirements.txt             # Pinned Python dependencies
├── .env.example                 # Environment variable template (Adzuna credentials)
├── data/
│   └── skills_dictionary.json   # Curated skill catalog and aliases
├── docs/
│   ├── architecture.md          # Layer boundaries & "search role -> gap score" flowchart
│   ├── prompting_log.md         # AI-assisted ("vibe") coding log & lessons learned
│   └── task_split.md            # Feature branches & Darius / Maksymilian task split
├── src/skillgap/
│   ├── config.py                # AppSettings & .env loader
│   ├── models.py                # Shared Pydantic data contracts
│   ├── data/                    # Adzuna API client, SQLite cache, local profile JSON store
│   ├── domain/                  # Skill extraction, demand ranking, salary stats & gap analyzer
│   ├── services/                # AnalysisService orchestrating the end-to-end flow
│   └── ui/                      # Flet views, state management & chart components
└── tests/                       # Unit and integration tests (pytest)
```

---

## Setup & Running Locally

### 1. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
pip install -e .
```

### 3. Configure Adzuna API keys (optional for initial UI work)

Copy `.env.example` to `.env` and add your Adzuna credentials from [developer.adzuna.com](https://developer.adzuna.com/):

```powershell
Copy-Item .env.example .env
```

If `.env` keys are not set yet, SkillGap automatically falls back to realistic sample Austrian postings so UI and chart work can proceed immediately.

### 4. Run the app

```powershell
python main.py
```

### 5. Run tests & linter

```powershell
pytest
ruff check src tests
```

---

## Team Workflow & Branches

See [docs/task_split.md](docs/task_split.md) for the full division of work and branch ownership:

- **Maksymilian Loda:** `feat/adzuna-api-and-cache`, `feat/skill-extraction-and-ranking`, `feat/gap-scoring-and-roadmap`
- **Darius-Andrei Schiopu:** `feat/ui-search-and-profile`, `feat/dashboard-and-charts`
- **Both:** `docs/readme-flowchart-and-tests`

---

## AI-Assisted Development & Lessons Learned

Our prompting strategy, iterations, and lessons learned are tracked in [docs/prompting_log.md](docs/prompting_log.md) and will be summarized here for the final project submission.
