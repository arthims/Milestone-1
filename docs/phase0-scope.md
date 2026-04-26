# Phase 0 Scope and Foundations

This document defines the agreed scope, assumptions, and guardrails for Phase 0.

## Goals

- Establish a clean repository foundation
- Define conventions for upcoming implementation phases
- Deliver a runnable starter web UI shell for user input and result display

## In Scope

- Project skeleton (`src`, `docs`, `tests`, `scripts`)
- Basic local run workflow for the UI shell
- Environment variable template and key-handling policy
- Initial documentation for scope and dataset contract

## Out of Scope

- Dataset ingestion and preprocessing
- Recommendation filtering and ranking logic
- LLM integration
- User accounts, authentication, and personalization history
- External maps/location APIs

## Technical Assumptions

- Initial UI is static HTML/CSS for rapid iteration
- API/provider keys are loaded from `.env` in future phases
- Deterministic filters will be implemented before LLM calls

## Conventions

- Keep secrets in `.env` only
- Never commit keys or provider credentials
- Keep business rules in deterministic layers (not hidden in prompts)

## Phase 0 Exit Criteria

- Repository runs locally with starter UI
- Team has documented scope and non-goals
- Dataset mapping assumptions are captured in `docs/dataset-contract.md`
