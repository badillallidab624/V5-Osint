# Provider Certification Report Template

Use one copy per provider and reviewed version. The certification status
vocabulary is **Placeholder**, **Candidate**, **Not eligible**, and
**Certified**. Do not change a provider from **Candidate** to **Certified**
until Phases 1–10 and the separate Live Validation Gate have passed with
recorded evidence and the reviewer has approved the Phase 11 decision.
Placeholder and mock providers remain **Placeholder** regardless of test
completion.

**Promotion path:** Complete Phases 1–10, then the [Live Validation
Gate](#live-validation-gate), then Phase 11. Candidate-to-Certified promotion
requires every applicable gate stage to pass.

Record a result for each checklist criterion and map it to an evidence ID and
artifact location. A test name or general suite result is not sufficient unless
the recorded test actually supports the criterion. Use `Not recorded` for
unknown metadata; do not infer missing documents or evidence. `N/A` requires a
reason and reviewer approval. A required item that is failed or lacks evidence
blocks certification.

## Provider metadata

| Field | Value |
|---|---|
| Provider name | `[provider]` |
| Provider implementation/version | `[class, version, or revision]` |
| Integration type | `[Placeholder / offline fixture / provider-level live transport / end-to-end live collection]` |
| Provider status | `[Placeholder / Candidate / Not eligible / Certified]` |
| Provider version/revision | `[value or Not recorded]` |
| Review date | `[date or Not recorded]` |
| Reviewer | `[name or Not recorded]` |
| Evidence location | `[path/artifact IDs or Not recorded]` |
| Transport boundary | `[injected transport and its owner; no secrets, or Not recorded]` |

## Verification summary

| Command/check | Result | Evidence |
|---|---|---|
| `[focused offline test command]` | `[observed result, including skipped tests]` | `[evidence ID and output]` |
| `[full offline test command]` | `[observed result, including skipped tests]` | `[evidence ID and output]` |
| `git diff --check` | `[observed result]` | `[evidence ID and output]` |
| Live calls made | `[yes/no; scope, or no live request]` | `[evidence ID or N/A with reason]` |

## Certification phase results

For each phase, record `PASS`, `PARTIAL`, `FAIL`, `NOT CERTIFIED`, or `N/A`.
Use `PARTIAL` when some criteria have evidence but others are unverified;
`NOT CERTIFIED` means the phase has not been demonstrated for this provider.
A phase without sufficient provider-specific evidence is not `PASS`, even if
general repository tests pass. For each phase, map every checklist criterion
to its evidence ID, exact test or artifact, and observed result.

Provider-certification phase numbering is independent of the V5 implementation
phases in `v5_evidence_first_design.md`; Phase 5 here is Traceability and
provenance, and the Live Validation Gate is separate.

| Phase | Result | Test names and observed results | Evidence/artifacts | Remaining requirements |
|---|---|---|---|---|
| 1. Provider implementation review | `[result]` | `[exact names and results]` | `[source review, boundary checks]` | `[items]` |
| 2. Result normalization | `[result]` | `[exact names and results]` | `[fixtures, normalized outputs]` | `[items]` |
| 3. Failure handling | `[result]` | `[exact names and results]` | `[typed errors, failure events, integrity checks]` | `[items]` |
| 4. Orchestrator compatibility | `[result]` | `[exact names and results]` | `[registry, selection, substitution tests]` | `[items]` |
| 5. Traceability and provenance | `[result]` | `[exact names and results]` | `[query/event/evidence links]` | `[items]` |
| 6. Evidence integrity and append-only behavior | `[result]` | `[exact names and results]` | `[event-log and evidence-integrity output]` | `[items]` |
| 7. Projection consistency | `[result]` | `[exact names and results]` | `[report/timeline/network comparisons]` | `[items]` |
| 8. Projection determinism | `[result]` | `[exact names and results]` | `[repeat-run outputs or hashes]` | `[items]` |
| 9. Query isolation | `[result]` | `[exact names and results]` | `[multi-query isolation tests]` | `[items]` |
| 10. Reproducibility | `[result]` | `[exact names and results]` | `[fixture/version/configuration records]` | `[items]` |
| 11. Final promotion decision | `[result]` | `[review/sign-off record]` | `[decision evidence ID]` | `[items]` |

## Live Validation Gate

This named gate is separate from Phases 1–11; in particular, Phase 5 remains
**Traceability and provenance**. Record stages separately. Offline fixture
success does not establish a live transport, end-to-end live collection, or
operational validation. Phase 11 reviews the gate results; an unpassed
required stage blocks Candidate-to-Certified promotion.

| Stage | Result | Exact evidence and observed result | Remaining requirements |
|---|---|---|---|
| Offline fixture validation | `[PASS / PARTIAL / FAIL / N/A]` | `[fixture revisions, commands, results, skip state]` | `[items]` |
| Provider-level live transport validation | `[NOT RUN / PASS / PARTIAL / FAIL / N/A]` | `[sanitized transport/configuration artifacts; no secrets]` | `[items]` |
| End-to-end live collection | `[NOT RUN / PASS / PARTIAL / FAIL / N/A]` | `[run, query/event/evidence IDs, integrity/projection evidence]` | `[items]` |
| Operational validation | `[NOT RUN / PASS / PARTIAL / FAIL / N/A]` | `[environment, service/configuration version, health/timeout evidence]` | `[items]` |

Any `N/A` in a required phase or gate stage needs a written rationale and
reviewer approval. An unrun live stage is not `N/A` and cannot satisfy the
Candidate-to-Certified promotion gate.

## Blockers and promotion requirements

- **Failed or incomplete checks:** `[phase/item and reason]`
- **Outstanding requirements:** `[specific work needed before certification]`
- **Approved N/A items and rationale:** `[none or details]`
- **Risks/limitations:** `[known limitations; do not imply unverified behavior]`
- **Missing documentation:** `[document and verified absence, or None; do not infer its contents]`

## Reviewer decision

- **Decision:** `[Remain Placeholder / Remain Candidate / Not eligible / Certified]`
- **Rationale:** `[evidence-based decision]`
- **Reviewer:** `[name]`
- **Approval date:** `[date]`

Certification is blocked by any required check that is failed, incomplete, or
unsupported by evidence. Only an approved Phase 11 decision may change status
from **Candidate** to **Certified**. Do not treat a fixture-backed test as
proof that a live service, transport, end-to-end collection, or operational
health check has been verified.
