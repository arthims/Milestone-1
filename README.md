# AI-Powered Restaurant Recommendation System

Phase 0 foundation for the restaurant recommendation project described in `docs/Problemstatement.md`.

## What is included in Phase 0

- Basic project skeleton: `src`, `docs`, `tests`, `scripts`
- Starter web UI shell for collecting user preferences
- Scope and assumptions documents
- Dataset contract draft
- Environment variable template (`.env.example`)

## Project Structure

- `docs/` - planning and architecture documents
- `src/` - application source code (Phase 1 onward)
- `tests/` - unit and integration tests
- `scripts/` - utility scripts for local workflows
- `index.html`, `style.css` - Phase 0 UI shell

## Local Run (Phase 0)

1. Open a terminal in the repository root.
2. Run a static server:
   - Python: `python -m http.server 5500`
3. Open [http://localhost:5500](http://localhost:5500).

The current UI is a shell only (no backend, no dataset ingestion, no LLM calls yet).

## Environment Setup

1. Copy `.env.example` to `.env`
2. Fill in real provider values locally
3. Do not commit `.env`

## Current Scope (Phase 0)

- In scope:
  - Repository scaffolding and conventions
  - Starter input/output web shell
  - Documentation baseline for next phases
- Out of scope:
  - Real dataset ingestion
  - Live recommendation logic
  - User authentication/accounts
  - Maps and geolocation

## Phase 1 (Implemented)

Phase 1 is implemented in a separate folder:
- `src/phase1/ingestion/`

Included:
- canonical `Restaurant` model
- normalization for name, location, cuisines, rating, and cost
- de-duplication by normalized `(name, location)`
- reusable loader APIs:
  - `iter_restaurants(...)`
  - `load_restaurants(...)`
- ingestion smoke script:
  - `python scripts/phase1/ingest_smoke.py --source local --local-path <path-to-json-or-csv>`

## Run Phase 1 Tests

If `pytest` is available:
- `pytest tests/phase1/test_ingestion.py`
