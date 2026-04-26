# Detailed Edge Cases

This document lists detailed edge cases for the AI-powered restaurant recommendation system, based on:
- `docs/Problemstatement.md`
- `docs/phased-architecture.md`

It is designed to be implementation-ready and test-ready.

## 1) How to Read This Document

Each edge case includes:
- **Scenario:** what can go wrong
- **Impact:** why it matters
- **Expected behavior:** required system response
- **Mitigation/handling:** implementation guidance

---

## 2) Phase 0 - Scope and Foundations

### EC-0.1 Missing environment file
- **Scenario:** `.env` is absent in local/dev deployment.
- **Impact:** API keys are unavailable; LLM calls fail unexpectedly.
- **Expected behavior:** app starts with clear startup warning and disables LLM-dependent features.
- **Mitigation/handling:** validate env at boot; show actionable message listing required keys.

### EC-0.2 Secrets accidentally committed
- **Scenario:** API keys are added to tracked files.
- **Impact:** security breach and key rotation overhead.
- **Expected behavior:** commit should be blocked if possible.
- **Mitigation/handling:** use `.gitignore`, `.env.example`, and optional secret scanning pre-commit checks.

### EC-0.3 Scope creep through undocumented features
- **Scenario:** unplanned items (maps, user accounts, geolocation) get added early.
- **Impact:** delays core recommendation workflow.
- **Expected behavior:** backlog captures request as future scope, not immediate implementation.
- **Mitigation/handling:** maintain explicit non-goals in project docs and milestone checklist.

---

## 3) Phase 1 - Data Ingestion and Canonical Model

### EC-1.1 Dataset endpoint unavailable
- **Scenario:** Hugging Face dataset cannot be reached (network outage/rate limit).
- **Impact:** ingestion fails; no data for recommendations.
- **Expected behavior:** fail gracefully with retry and fallback to cached snapshot if available.
- **Mitigation/handling:** add retry with backoff; support local cache mode.

### EC-1.2 Dataset schema drift
- **Scenario:** source columns are renamed/removed/added unexpectedly.
- **Impact:** parser breaks or silently maps wrong fields.
- **Expected behavior:** ingestion halts with explicit schema mismatch error.
- **Mitigation/handling:** enforce schema contract and fail fast on unknown critical columns.

### EC-1.3 Invalid rating formats
- **Scenario:** ratings appear as `"4.2/5"`, `"NEW"`, empty, or null.
- **Impact:** filtering by min rating becomes unreliable.
- **Expected behavior:** normalized numeric rating or flagged as missing according to policy.
- **Mitigation/handling:** centralized parser with strict coercion and test fixtures.

### EC-1.4 Inconsistent cost values
- **Scenario:** mixed formats like `"₹500 for two"`, `"Low"`, `null`, or `"N/A"`.
- **Impact:** budget filters become inaccurate.
- **Expected behavior:** map to canonical budget band or mark unknown.
- **Mitigation/handling:** maintain conversion table and fallback banding rules.

### EC-1.5 Duplicate restaurant records
- **Scenario:** same restaurant appears multiple times with small text differences.
- **Impact:** duplicated candidates and biased ranking.
- **Expected behavior:** deduplicate using stable key strategy.
- **Mitigation/handling:** combine normalized name + location + cuisine fingerprint.

### EC-1.6 Unicode and text normalization issues
- **Scenario:** city/cuisine names include accent variants or inconsistent casing/spacing.
- **Impact:** false negatives in filters.
- **Expected behavior:** canonical text representation before comparisons.
- **Mitigation/handling:** apply trim, lowercasing, unicode normalization, and token cleanup.

---

## 4) Phase 2 - User Preferences and Validation

### EC-2.1 Missing required preference fields
- **Scenario:** user submits empty location or no cuisine preference when required.
- **Impact:** filter logic receives incomplete constraints.
- **Expected behavior:** validation error with specific field-level guidance.
- **Mitigation/handling:** schema validation with user-friendly error messages.

### EC-2.2 Invalid numeric range for rating
- **Scenario:** user enters min rating `<0` or `>5`.
- **Impact:** impossible filtering rules.
- **Expected behavior:** reject input and suggest valid range.
- **Mitigation/handling:** clamp or reject depending on product decision; document behavior.

### EC-2.3 Unsupported location names
- **Scenario:** typo or unknown city (e.g., `"Banglore"`).
- **Impact:** no match results despite likely intent.
- **Expected behavior:** suggest nearest known city names.
- **Mitigation/handling:** fuzzy matching and did-you-mean responses.

### EC-2.4 Budget semantics ambiguity
- **Scenario:** user enters `"cheap"` while system expects `"low"`.
- **Impact:** parser rejects valid intent.
- **Expected behavior:** map common synonyms to canonical budget levels.
- **Mitigation/handling:** maintain synonym dictionary and locale-aware parsing.

### EC-2.5 Additional preferences are adversarial
- **Scenario:** free-text includes prompt-injection style content.
- **Impact:** model behavior can deviate from constraints.
- **Expected behavior:** free-text treated as plain user preference, not as instruction override.
- **Mitigation/handling:** sanitize and isolate free-text in prompt with strict system instruction precedence.

---

## 5) Phase 3 - Integration Layer (Filtering + Prompt Assembly)

### EC-3.1 No candidates after hard filters
- **Scenario:** filters are too restrictive.
- **Impact:** LLM cannot provide grounded recommendations.
- **Expected behavior:** skip LLM call; return meaningful no-match response with relaxation suggestions.
- **Mitigation/handling:** include fallback hints like widening budget or lowering rating.

### EC-3.2 Candidate explosion
- **Scenario:** too many matches (thousands) for broad query.
- **Impact:** high latency and LLM context overflow.
- **Expected behavior:** deterministic pre-ranking and top-N cap before prompt assembly.
- **Mitigation/handling:** configurable candidate cap and pagination strategy.

### EC-3.3 Hard filter order changes outcomes unexpectedly
- **Scenario:** applying budget before location produces biased shortlist.
- **Impact:** inconsistent and hard-to-debug results.
- **Expected behavior:** fixed, documented filter order.
- **Mitigation/handling:** enforce sequence and unit-test deterministic ordering.

### EC-3.4 Empty or malformed candidate payload in prompt
- **Scenario:** prompt builder emits invalid structure.
- **Impact:** model hallucinates or parser fails.
- **Expected behavior:** validate prompt payload before model invocation.
- **Mitigation/handling:** schema-check prompt object and fail early.

### EC-3.5 Prompt exceeds token budget
- **Scenario:** candidate descriptions + instructions are too long.
- **Impact:** truncated context and low-quality ranking.
- **Expected behavior:** apply token-aware truncation with stable policy.
- **Mitigation/handling:** remove non-essential fields first; keep IDs and core ranking features.

---

## 6) Phase 4 - Recommendation Engine (LLM)

### EC-4.1 Provider timeout
- **Scenario:** model API response exceeds timeout threshold.
- **Impact:** blocked user request.
- **Expected behavior:** retry within limits, then fallback response.
- **Mitigation/handling:** bounded retries, circuit breaker, deterministic backup ranking.

### EC-4.2 Provider rate limit / quota exceeded
- **Scenario:** API returns `429` or quota error.
- **Impact:** recommendation unavailable at peak times.
- **Expected behavior:** friendly error and fallback recommendations where possible.
- **Mitigation/handling:** retry with jitter/backoff; monitor usage and throttle requests.

### EC-4.3 Non-JSON or schema-invalid model output
- **Scenario:** model returns prose instead of required structured format.
- **Impact:** downstream parser crash or incorrect UI rendering.
- **Expected behavior:** validate response; attempt repair parse once; fallback if invalid.
- **Mitigation/handling:** strict output schema and robust parser with guarded defaults.

### EC-4.4 Hallucinated restaurant names
- **Scenario:** model recommends restaurants not present in shortlist.
- **Impact:** trust and grounding violation.
- **Expected behavior:** reject hallucinated entries and regenerate/fallback.
- **Mitigation/handling:** enforce candidate ID references and post-LLM whitelist check.

### EC-4.5 Duplicate or conflicting ranks
- **Scenario:** model outputs repeated restaurant IDs or missing rank numbers.
- **Impact:** UI sorting ambiguity.
- **Expected behavior:** normalize rank list and enforce uniqueness.
- **Mitigation/handling:** canonical post-processor that deduplicates and reindexes ranks.

### EC-4.6 Unsafe model content
- **Scenario:** generated explanation includes offensive or irrelevant text.
- **Impact:** poor user experience and safety risk.
- **Expected behavior:** filter or replace unsafe explanation text.
- **Mitigation/handling:** lightweight moderation and fallback templated explanation.

---

## 7) Phase 5 - Output and User Experience

### EC-5.1 Partial recommendation fields
- **Scenario:** explanation exists but cost/rating missing for some items.
- **Impact:** incomplete cards and inconsistent UI.
- **Expected behavior:** display placeholders (`Not available`) while preserving ranking.
- **Mitigation/handling:** UI-safe defaults and required field checks before rendering.

### EC-5.2 Empty states are ambiguous
- **Scenario:** user sees generic "No results" for both no-match and LLM failure.
- **Impact:** confusion and poor remediation.
- **Expected behavior:** distinct messages for data/filter mismatch vs model/service failure.
- **Mitigation/handling:** use explicit status codes from backend layers.

### EC-5.3 Slow response perception
- **Scenario:** ingestion/filter/LLM chain takes too long.
- **Impact:** user abandons flow.
- **Expected behavior:** show progressive loading state and expected wait messaging.
- **Mitigation/handling:** async UI updates and timeout-aware feedback.

### EC-5.4 UI injection via explanation text
- **Scenario:** model output includes HTML/script-like payload.
- **Impact:** rendering or security risk if unsanitized.
- **Expected behavior:** render explanations as escaped text.
- **Mitigation/handling:** strict output encoding and no unsafe HTML rendering.

---

## 8) Phase 6 - Hardening and Operational Edge Cases

### EC-6.1 Flaky tests around external dependencies
- **Scenario:** tests directly call external model/provider and fail intermittently.
- **Impact:** unstable CI pipeline.
- **Expected behavior:** deterministic test suite with mocked provider responses.
- **Mitigation/handling:** isolate integration tests and gate behind opt-in flag.

### EC-6.2 Regression in normalization rules
- **Scenario:** parser update breaks old behavior silently.
- **Impact:** recommendation quality drops over time.
- **Expected behavior:** snapshot/contract tests detect behavior drift.
- **Mitigation/handling:** maintain golden test fixtures across dataset variants.

### EC-6.3 Cost spike under high traffic
- **Scenario:** too many LLM calls per request/user retry.
- **Impact:** budget overrun.
- **Expected behavior:** enforce per-request and per-user call limits.
- **Mitigation/handling:** caching, candidate cap, and model tier fallback.

### EC-6.4 Observability blind spots
- **Scenario:** failures occur without actionable logs.
- **Impact:** debugging and incident resolution delay.
- **Expected behavior:** structured logs for each stage with correlation IDs.
- **Mitigation/handling:** standard telemetry events for ingestion, filtering, prompting, and parsing.

---

## 9) End-to-End Critical Scenarios

### EC-E2E.1 Happy path with constrained preferences
- **Expected:** deterministic shortlist, valid LLM ranking, complete output cards.

### EC-E2E.2 No-match path
- **Expected:** no LLM call, clear no-match message, preference-relax suggestions.

### EC-E2E.3 LLM failure path
- **Expected:** deterministic fallback ranking with template explanations.

### EC-E2E.4 Malformed LLM response path
- **Expected:** parser catches issue, repair attempt/fallback, system remains stable.

### EC-E2E.5 High-load path
- **Expected:** bounded latency, rate-limit handling, graceful degradation.

---

## 10) Test Prioritization Matrix

**Priority P0 (must-have)**
- Schema drift detection
- Input validation failures
- Empty shortlist handling
- Hallucination rejection
- Non-JSON response handling
- Timeout/rate-limit fallback

**Priority P1 (should-have)**
- Synonym and fuzzy location matching
- Token overflow handling
- Duplicate ranking cleanup
- Partial-field rendering defaults

**Priority P2 (nice-to-have)**
- Advanced caching strategies
- Cost-optimization heuristics
- Fine-grained personalization quality tests

---

## 11) Definition of Done for Edge-Case Coverage

Edge-case handling is considered complete when:
- P0 scenarios have automated tests
- P1 scenarios are at least covered in integration tests or documented manual QA scripts
- User-facing fallback messages are implemented for all failure classes
- Logs/metrics allow quick diagnosis for each major stage
