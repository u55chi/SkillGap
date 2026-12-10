# AI-Assisted ("Vibe") Coding Log & Lessons Learned

Use this log throughout development so both team members can easily compile the final README and PDF documentation deliverables.

## Entry Template

- **Date:** YYYY-MM-DD
- **Author:** Darius / Maksymilian
- **Branch / Feature:** e.g. `feat/adzuna-api-and-cache`
- **Goal:** What we wanted to build or fix
- **Prompt Summary:** Key constraints, context, or examples given to the AI assistant
- **What Worked:** Useful output, pattern, or speedup
- **What Needed Correction:** Bugs, outdated API assumptions (e.g., Flet 0.x vs Flet 1.x), or edge cases we caught via tests
- **Lesson Learned:** Takeaway for future prompts

---

## Log Entries

### 2026-12-10 — Project Foundation & Architecture Scaffold
- **Author:** Team Setup
- **Branch / Feature:** `main`
- **Goal:** Establish a clean layered Python + Flet 1.x foundation, dependency manifests, shared Pydantic contracts, starter skill dictionary, tests, and team branches.
- **What Worked:** Inspecting installed `flet==1.1.4` and `flet-charts==1.1.4` class signatures up front caught breaking changes from older Flet 0.x snippets (`ft.run`, `ft.Button` / `ft.FilledButton`, `RadarDataSet`, `RadarDataSetEntry`).
- **Lesson Learned:** Always verify library versions and method signatures in the active `.venv` before generating UI or chart code.
