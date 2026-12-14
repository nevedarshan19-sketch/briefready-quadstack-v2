# Technical Testing Report — BriefReady Sigma

**Team:** QuadStack  
**Date:** 14 December 2026  
**Environment:** macOS (darwin), Python 3.11.17, local `.venv`, deterministic rules only (no AI key used for the measurements below)  
**Reproduce:** `.venv/bin/pytest -v` (or `python -m unittest discover -s tests -v`) and `python -m tests.measure_round3`

> All numbers in this report were produced by the running application and the scripts in `tests/`. They are not hardcoded.

## 1. Summary

| Metric | Result |
| --- | ---: |
| Automated tests | **33 / 33 passed** (+28 subtests) |
| Labelled request cases | **18 / 18 passed** |
| EvidenceLock violations (labelled + samples) | **0** |
| Public samples reviewed | **6 / 6 succeeded** |
| Findings checked for exact spans | **78** |
| Canonical ScopeRadar categories | **8** |
| Category weights | **sum to 100** |
| Clarifications preserving `original_text` | **6 / 6 samples** |
| Review latency (deterministic) | mean **6.25 ms**, median **5.53 ms**, max **19.94 ms** |

## 2. Test inventory

`tests/test_complete.py` contains 33 tests (including 28 subtests across labelled cases, project-type contexts, and the 10 required scenarios):

1. Frontend static assets served
2. Health and samples
3. Oversized and short inputs
4. Eight canonical weighted categories
5. EvidenceLock invariant on every finding
6. Labelled request suite (13 cases)
7. Conflict dual evidence + EvidenceLock
8. Generalized contradiction across sentences
9. Target users, technical, and data categories
10. Hinglish currency and negation
11. ClarifyLoop full cycle
12. ClarifyLoop batch + history payload
13. Clarify validation and legacy shape
14. Boundary max length, special characters, determinism
15. No unstated assumptions
16. Project-type context is deterministic and grounded
17. Project type survives clarification
18. AI fallback on provider error
19. AI fallback and EvidenceLock
20. AI invalid evidence only falls back
21. AI active with mocked Gemini and dedup
22. AI legacy category normalization
23. Round 1 example and question priority order
24. Round 3 mobile regression request
25. Round 3 website/exclusion negation cases
26. Round 3 answered details are not asked again
27. Round 3 uncertain deadline and contradictions
28. Round 3 missing audience and empty input
29. Round 3 duplicate answers and refresh safety
30. EvidenceLock comprehensive gate (repeated phrases, malformed/punctuation/boolean-offset AI evidence, contrast clauses, trailing negation conflicts)
31. ScopeRadar scoring, explanations, empty-category guard, and multi-gap monotonicity
32. ClarifyLoop exclusion routing, conflicting answers, question-id lookup, and bounds validation
33. Required 10 end-to-end scenarios (website, mobile app, e-commerce, personal trainer, contradictions, exclusions, missing budget/timeline, security/privacy, technical integrations, Hinglish/Indian context)

### Labelled cases (`tests/labelled_requests.json`)

1. Clear request + negation + vague terms (restaurant)
2. Ambiguous gym app with missing decisions
3. Bakery exclusions + flexible budget
4. Conflicting payments (dual evidence)
5. No unstated assumptions (`"Build an online store."`)
6. Target users + technical integration detected
7. Data/privacy requirement detected
8. Long-request generalized contradiction
9. Hinglish negation + `₹` budget
10. Invalid empty input
11. Round 3 mobile app with website/billing exclusions
12. Round 3 website exclusion does not mix scope
13. Round 3 billing out of scope
14. Round 3 basic website with named pages and Indian date (`15 March 2026`)
15. Round 3 e-commerce with product catalog, shopping cart, and Razorpay
16. Round 3 exclusions + `"For now"` / `"yoga mat"` false-negation regression guard
17. Round 3 Hinglish cash-on-delivery contrast + `₹` + `jaldi`
18. Round 3 multi-tech (`React`, `Node.js`, `Stripe`, `Zapier`, `WhatsApp`) + security (`encryption`, `2FA`, `GDPR`)

All 18 pass their assertions and the EvidenceLock invariant.

## 3. ScopeRadar measurements

Every review returns exactly 8 categories, and the weights sum to 100. The overall score equals `round(Σ(score × weight) / 100)`, asserted directly in test 4.

Measured sample scores (deterministic rules):

| Sample | Score | Findings | Checklist | Questions |
| --- | ---: | ---: | ---: | ---: |
| `restaurant_website` | 36 | 13 | 2 | 9 |
| `gym_app` | 32 | 15 | 1 | 12 |
| `bakery_branding` | 48 | 12 | 3 | 7 |
| `conflict_store` | 25 | 12 | 2 | 10 |
| `tech_and_privacy` | 70 | 13 | 2 | 4 |
| `long_contradiction` | 32 | 13 | 2 | 10 |

The scores differ by design: more business categories are covered when the request states users, stack/integrations, privacy, budget, and timeline.

## 4. ClarifyLoop measurements

For each sample, the first priority question was answered with `"Confirmed by client"` and posted to `/api/clarify`.

| Sample | Score before | Score after | Δ | Questions resolved | Original text unchanged |
| --- | ---: | ---: | ---: | ---: | --- |
| `restaurant_website` | 36 | 42 | +6 | 1 | yes |
| `gym_app` | 32 | 36 | +4 | 1 | yes |
| `bakery_branding` | 48 | 52 | +4 | 1 | yes |
| `conflict_store` | 25 | 30 | +5 | 1 | yes |
| `tech_and_privacy` | 70 | 81 | +11 | 1 | yes |
| `long_contradiction` | 32 | 35 | +3 | 1 | yes |

Across all 6 samples: `original_text_unchanged = true`, a change log was returned, and every sample showed a strictly positive coverage increase.

## 5. EvidenceLock verification

The measurement script checks, for every finding:

- `original_text[start:end] == quote` for `evidence` and `additional_evidence`.
- `Confirmed` / `Unclear` findings have evidence.
- `Missing` findings have no evidence.

Result: **0 violations** across 18 labelled cases and 6 samples (78 findings checked).

## 6. Conflict and contradiction verification

- Specific conflict: `"Include payments. Remove payments."` → one Unclear finding with two exact spans containing the contrasting directives.
- Generalized contradiction: `"supports user profiles"` vs `"should not have profiles"` in different sentences → Unclear finding about `profile` with dual evidence.
- Negation binding avoids a false positive on the subject: in `"Patients should not have profiles"`, the negation binds to `profiles`, not to `patients`.

## 7. Validation and error handling

- Empty text → `422 VALIDATION_ERROR`.
- Text under 5 characters → `400 INPUT_TOO_SHORT`.
- Text over 10,000 characters → `413 INPUT_TOO_LARGE`.
- Clarify with no answers → `400 NO_CLARIFICATIONS`.
- Clarify blank answer → `400 EMPTY_ANSWER`.
- Clarify answer over 2,000 chars → `413 ANSWER_TOO_LARGE`.
- More than 50 answers → `413 TOO_MANY_CLARIFICATIONS`.

## 8. Determinism and safety

- The same request returns byte-identical JSON on repeated calls (asserted).
- HTML/script input is preserved as text and rendered safely.
- Deliberate repetition (`"Need online booking again"`) is deduplicated in the checklist.

## 9. What was not measured (and why)

To avoid unsupported claims, this report does **not** publish:

- A live AI accuracy percentage. The AI path is validated structurally with mocked providers (exact-quote gate, dedup, fallback, legacy-category normalization). A measured model-accuracy figure would require a labelled AI corpus and repeated live calls, which is outside this round's deterministic test scope.
- Load or concurrency performance. All latency numbers are local, single-process, deterministic rule runs.
- Live Render latency. The live service is verified separately with the deployment checklist; free-instance cold starts (30–60 s) make latency comparisons noisy.

## 10. Round 2 → Round 3 comparison

| Metric | Round 2 | Round 3 |
| --- | ---: | ---: |
| Automated tests | 11 | **33** |
| Labelled cases | 6 | **18** |
| ScopeRadar categories | 8 product | **8 business, weighted** |
| ClarifyLoop | echo only | **full re-evaluation + change log + history** |
| Contradiction scope | fixed features | **generalized cross-sentence** |
| Measured metrics script | none | **`tests/measure_round3.py`** |

Raw data: [`round3_metrics.json`](round3_metrics.json).
