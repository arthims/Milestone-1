# Problem Statement: AI-Powered Restaurant Recommendation System

## Overview
Build an AI-powered restaurant recommendation application inspired by Zomato.  
The system combines structured restaurant data with a Large Language Model (LLM) to generate personalized, human-friendly recommendations.

## Objective
Design and implement an application that:
- Collects user preferences such as location, budget, cuisine, and minimum rating
- Uses a real-world restaurant dataset
- Applies deterministic filtering before LLM reasoning
- Generates ranked recommendations with clear explanations
- Presents output in a clean and user-friendly format

## Data Source
Primary dataset: [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)

Core fields expected in v1:
- Restaurant name
- Location / city
- Cuisine(s)
- Estimated cost
- Rating

## Functional Workflow
1. **Data ingestion**
   - Load and preprocess dataset records
   - Normalize types, clean missing values, and map raw columns to internal schema
2. **User input**
   - Collect location, budget, cuisine preferences, minimum rating, and optional free-text preferences
3. **Integration layer**
   - Apply deterministic filters to shortlist relevant restaurants
   - Build structured prompt input for the LLM from shortlisted candidates
4. **Recommendation engine**
   - Rank restaurants using LLM reasoning
   - Provide concise explanations for each recommendation
5. **Output display**
   - Show top recommendations with required details and readable formatting

## Expected Output Format
Each recommendation should include:
- Restaurant Name
- Cuisine
- Rating
- Estimated Cost
- AI-generated explanation

## Phase-Wise Architecture

### Phase 0 - Scope and Foundations
**Goal:** define boundaries and bootstrap the project.

Deliverables:
- Tech stack and runtime decisions
- Secrets strategy (`.env`, never commit keys)
- Dataset field contract (raw-to-internal mapping)
- Non-goals to avoid scope creep
- Basic web UI identified as the primary input/output surface for milestone 1

Exit criteria:
- Clear scope document and local run path for end-to-end execution in upcoming phases

### Phase 1 - Data Ingestion and Canonical Model
**Goal:** create a reliable, reusable data pipeline.

Responsibilities:
- Download/stream dataset
- Normalize and validate records
- Define canonical `Restaurant` model

Exit criteria:
- One module/package loads dataset into typed records
- Basic parsing tests for sample rows

### Phase 2 - User Preferences and Validation
**Goal:** transform raw user input into validated preference objects.

Responsibilities:
- Define preference schema (`location`, `budget`, `cuisines`, `min_rating`, optional notes)
- Validate and surface user-friendly errors

Exit criteria:
- Input from UI/API/CLI is converted into one validated preference object used downstream

### Phase 3 - Integration Layer (Filtering + Prompt Assembly)
**Goal:** connect deterministic retrieval with LLM-ready context.

Responsibilities:
- Apply hard filters first (location, rating, budget, cuisine match)
- Cap candidate set for context safety
- Build structured prompt payload with candidate list and strict instructions

Exit criteria:
- Stable candidate output and prompt payload without invoking the LLM
- Edge-case tests (no matches, too many matches)

### Phase 4 - Recommendation Engine (LLM)
**Goal:** generate grounded and parseable recommendations.

Responsibilities:
- Call model with controlled parameters (timeout, token limits, temperature)
- Force grounding to candidate list only
- Request structured output (JSON/strict schema)
- Retry transient failures and provide deterministic fallback when LLM fails

Exit criteria:
- End-to-end recommendations with valid structure and graceful error handling

### Phase 5 - Output and User Experience
**Goal:** deliver readable and actionable recommendations.

Responsibilities:
- Render name, cuisine, rating, cost, and explanation
- Handle empty states clearly (`no matches` vs `LLM unavailable`)
- Add lightweight observability (latency, candidate count, token usage if available)

Exit criteria:
- Smooth demo flow from input to result presentation in one run

### Phase 6 - Hardening and Handoff (Recommended)
**Goal:** production readiness baseline.

Responsibilities:
- Automated tests for filters, prompt shape, and response parsing
- Documentation for setup, run, and known limitations
- Cost and latency notes (candidate cap, model choice, caching opportunities)

Exit criteria:
- New developer can run, test, and understand limitations without additional guidance

## Phase Dependencies
- Phases 0-2 may progress in parallel where practical.
- Phase 3 should be completed before deep LLM work.
- Phase 4 must not own business rules that belong in deterministic filtering.
- Phase 5 depends on stable outputs from phases 3 and 4.

## Traceability Matrix
- **Data ingestion** -> Phase 1  
- **User input** -> Phase 2  
- **Integration layer** -> Phase 3  
- **Recommendation engine** -> Phase 4  
- **Output display** -> Phase 5

## Success Criteria
The project is successful when:
- User preferences can be captured and validated reliably
- Relevant candidates are filtered deterministically from the dataset
- LLM recommendations are grounded, explainable, and structured
- Final output is clear, useful, and resilient to edge cases
