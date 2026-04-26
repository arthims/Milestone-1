# Phase-Wise Architecture

This document defines the implementation architecture for the AI-powered restaurant recommendation system described in `docs/Problemstatement.md`.

## 1) Architecture Overview

The runtime design follows a layered flow:

`Data Source -> Ingestion -> Preference Validation -> Deterministic Filtering -> LLM Ranking -> Presentation`

Core design principles:
- Deterministic rules run before LLM calls
- LLM is grounded to shortlisted candidates only
- Structured outputs are validated before rendering
- User-facing failures degrade gracefully

## 2) Phase Plan

### Phase 0 - Scope and Foundations
**Goal:** establish boundaries, conventions, and runnability.

**Components**
- Project skeleton (`src`, `docs`, `tests`, `scripts`)
- Environment setup (`.env.example`, key-loading policy)
- Basic web UI shell for input/output
- Initial README and developer setup guide

**Deliverables**
- Scope notes (in-scope, out-of-scope)
- Tooling choices (runtime, package manager, testing approach)
- Dataset contract draft (column mapping plan)

**Exit Criteria**
- Repository runs locally with a starter UI
- Team-aligned scope and assumptions are documented

---

### Phase 1 - Data Ingestion and Canonical Model
**Goal:** convert raw dataset rows into clean internal records.

**Components**
- Dataset loader (Hugging Face source)
- Normalization pipeline
- Canonical `Restaurant` entity/model
- Basic data quality checks

**Processing Responsibilities**
- Parse raw rows and coerce types
- Normalize city names, cuisines, cost, and ratings
- Handle missing/invalid values with explicit policy
- De-duplicate records where needed

**Deliverables**
- `ingestion` module/package
- Reusable load API (e.g., load-all / iterator)
- Unit tests for parsing and normalization

**Exit Criteria**
- System can reliably load typed restaurant records
- Sample validation tests pass

---

### Phase 2 - User Preferences and Validation
**Goal:** standardize user inputs before filtering.

**Components**
- Preference schema/model
- Validation and coercion layer
- Error formatter for UI/API responses

**Input Fields**
- `location`
- `budget` (band or numeric range)
- `cuisines` (one or more)
- `min_rating`
- `additional_preferences` (optional free text)

**Deliverables**
- Preferences parsing API
- Clear validation errors and fallback behavior
- Tests for valid and invalid input combinations

**Exit Criteria**
- Every request is transformed into a validated preference object

---

### Phase 3 - Integration Layer (Filtering + Prompt Assembly)
**Goal:** bridge rule-based retrieval with model-ready context.

**Components**
- Deterministic filter engine
- Candidate scorer/sorter
- Prompt assembly service

**Filtering Sequence**
1. Location filter
2. Minimum rating filter
3. Budget compatibility filter
4. Cuisine overlap filter
5. Candidate cap (top N)

**Prompt Construction Rules**
- Include user preferences in structured form
- Include candidate list in machine-readable format
- Instruct model to recommend only from provided candidates
- Define strict response schema

**Deliverables**
- Stable shortlist API (`candidates[]`)
- Prompt payload builder (`messages` or equivalent structure)
- Edge-case tests (empty shortlist, oversized shortlist)

**Exit Criteria**
- Given data + preferences, system produces deterministic shortlist and prompt payload

---

### Phase 4 - Recommendation Engine (LLM)
**Goal:** produce explainable ranked results from shortlisted candidates.

**Components**
- LLM client abstraction
- Response parser/validator
- Retry and fallback controller

**Model Controls**
- Timeout
- Max tokens
- Temperature
- Provider key via environment variables

**Reliability Strategy**
- Retry transient provider failures
- Reject malformed model outputs
- Fallback to deterministic ranking template when LLM fails

**Deliverables**
- LLM invocation service
- Structured response contract
- Parsing and validation tests with mock responses

**Exit Criteria**
- Ranked recommendations return in expected structure with valid explanations

---

### Phase 5 - Output and User Experience
**Goal:** present recommendations clearly and helpfully.

**Components**
- Result rendering UI
- Empty/error state handling
- Lightweight telemetry hooks

**Output Requirements**
Each recommendation card shows:
- Restaurant name
- Cuisine
- Rating
- Estimated cost
- AI explanation

**Deliverables**
- UI result page/components
- Distinct empty states:
  - No restaurants match filters
  - LLM unavailable or response invalid
- Basic runtime metrics (latency, candidate count, optional token usage)

**Exit Criteria**
- User can complete one full search journey with readable results

---

### Phase 6 - Hardening and Handoff
**Goal:** improve maintainability, reliability, and onboarding.

**Components**
- Automated test suite expansion
- Documentation hardening
- Cost and performance review

**Deliverables**
- Integration tests across ingestion -> filter -> LLM parse -> UI render
- Runbook for setup, deployment assumptions, and limitations
- Optimization notes (candidate caps, caching opportunities, model tiering)

**Exit Criteria**
- New contributor can run, test, and extend the system with minimal hand-holding

## 3) Cross-Phase Dependencies

- Phase 0 enables all downstream work.
- Phase 1 and Phase 2 can proceed in parallel after phase 0.
- Phase 3 depends on completed ingestion and preference schemas.
- Phase 4 depends on stable prompt payloads from phase 3.
- Phase 5 depends on structured outputs from phase 4.
- Phase 6 hardens all prior phases.

## 4) Edge Cases to Design For

- Dataset fields missing or malformed
- No candidates after deterministic filtering
- Too many candidates for model context window
- LLM returns non-JSON or schema-invalid response
- Provider timeout/rate limits
- User enters unknown location or unsupported budget format

## 5) Traceability to Problem Statement

- Data ingestion -> Phase 1  
- User input -> Phase 2  
- Integration layer -> Phase 3  
- Recommendation engine -> Phase 4  
- Output display -> Phase 5  

This phase plan keeps architecture implementation-focused while maintaining full alignment with the problem statement.
