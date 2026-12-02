# SearXNG Provider Certification Report

## Provider metadata

| Field | Value |
|---|---|
| Provider | SearXNG |
| Implementation | `orchestration.providers.searxng.SearXNGProvider` |
| Integration type | Fixture-backed adapter using an injected transport |
| Status | Candidate |
| Provider version/revision | Not recorded |
| Review date | Not recorded |
| Reviewer | Not recorded |
| Evidence location | `test_searxng_provider.py`, `fixtures/searxng_search_response.json`, and this report |
| Live requests | None; all provider tests used a recorded JSON fixture and fake transport |
| Transport | Required for search; no built-in HTTP client, endpoint, or credentials |
| Live test support | Configured in `.env.example` and `test_searxng_live.py`; skipped with the live flag false; Status remains Candidate |
| Missing documentation | `LIVE_PROVIDER_VALIDATION.md` is absent from the reviewed worktree; its contents are unknown and are not inferred |

**Promotion path:** Phases 1–10 → [Live Validation Gate](#live-validation-gate)
→ Phase 11. The gate is a precondition to certification; no required live
stage has been completed.

## Verification summary

| Command/check | Observed result |
|---|---|
| `$env:SEARXNG_LIVE_TESTS='false'; $env:PYTHONDONTWRITEBYTECODE='1'; python -m unittest test_searxng_config test_searxng_live` | 8 tests, OK; 1 skipped |
| `python -m unittest discover -s .` under the same environment settings | 58 tests, OK; 1 skipped |
| `git diff --check` | Passed |

### Live-test configuration verification

The live flag was explicitly false. `test_live_search_returns_normalized_results`
was skipped; no live request was made.

## Live Validation Gate

The certification checklist defines this as a separate pre-promotion gate, not
a numbered certification phase. Phase 5 remains **Traceability and
provenance**.

The Phase 11 final promotion decision must review these gate results. No
Candidate-to-Certified promotion is supported until every applicable stage
passes.

| Stage | Status | Evidence |
|---|---|---|
| Offline fixture validation | PASS | The focused provider tests listed below and the 8-test config/live run passed; live test skipped with the flag false. |
| Provider-level live transport validation | NOT RUN | No live request or production-owned live transport was exercised. |
| End-to-end live collection | NOT RUN | No live-provider collection was run through the orchestrator. |
| Operational validation | NOT RUN | No deployed health, timeout, authentication, rate-limit, or operational behavior was verified. |

### SearXNG-specific tests (earlier focused provider run)

All tests below passed in the earlier focused provider run:

- `test_contract_and_normalization_from_recorded_fixture`
- `test_empty_results_and_limit_are_handled`
- `test_unconfigured_provider_never_makes_a_request`
- `test_transport_statuses_map_to_typed_provider_errors`
- `test_transport_exceptions_map_to_typed_provider_errors`
- `test_malformed_json_and_result_metadata_are_rejected`
- `test_provider_has_no_repository_analysis_reporting_or_network_imports`
- `test_registry_and_orchestrator_accept_injected_provider`
- `test_provider_failure_is_typed_and_leaves_repository_consistent`
- `test_non_provider_transport_errors_are_wrapped_without_detail_leakage`

## Certification phase results

### Phase 1 — Provider implementation review: PARTIAL

`SearXNGProvider` inherits the search-only `SearchProvider` contract and
defines `provider_name`, `capabilities`, `search()`, and `health()`. Its search
path calls only a caller-injected transport and normalizes its response; it
does not import repository, analysis, reporting, timeline, or network-client
modules, nor does it create repository events or evidence.

**Evidence:** `test_provider_has_no_repository_analysis_reporting_or_network_imports`,
`test_contract_and_normalization_from_recorded_fixture`, and
`test_unconfigured_provider_never_makes_a_request` passed. The fixture-backed
transport is the only transport exercised; no live provider implementation was
used. The report does not include a reviewed source revision or a criterion-
by-criterion source-review artifact for every boundary item, so this phase is
not recorded as a full PASS.

### Phase 2 — Result normalization: PASS

Recorded SearXNG-shaped JSON was converted to normalized `SearchResult`
instances. Tests observed whitespace-normalized title/snippet, required URL,
provider and source attribution, rank, score, timezone-aware discovery
timestamp, and validated metadata. Empty results and result limits are handled;
malformed JSON, missing URLs, invalid metadata, and invalid scores are rejected
as provider response errors.

**Evidence:** `test_contract_and_normalization_from_recorded_fixture`,
`test_empty_results_and_limit_are_handled`, and
`test_malformed_json_and_result_metadata_are_rejected` passed against
`fixtures/searxng_search_response.json` and in-memory malformed fixtures.

### Phase 3 — Failure handling: PARTIAL

Transport status codes and transport exceptions map to typed provider errors
for authentication, rate limiting, timeout, connection interruption, and
invalid responses. A query-level timeout is recorded by the existing
orchestrator as a failed investigation; it is not converted into fabricated
successful results. The repository event log remains valid and no evidence is
created on that failed query. No fallback provider is configured.

**Evidence:** `test_transport_statuses_map_to_typed_provider_errors`,
`test_transport_exceptions_map_to_typed_provider_errors`,
`test_non_provider_transport_errors_are_wrapped_without_detail_leakage`,
`test_provider_failure_is_typed_and_leaves_repository_consistent`, and
`test_malformed_json_and_result_metadata_are_rejected` passed. The available
record does not establish continuation after a recoverable provider failure
or provide a sanitized failure-event excerpt mapped to every checklist
criterion; those items remain unverified.

### Phase 4 — Orchestrator compatibility: PARTIAL

The provider was accepted by the registry/orchestrator path with an injected
fake transport. The single cited test does not document evidence for every
checklist criterion: standalone discovery, supported CLI/provider selection,
provider replacement without orchestration changes, and acceptance of
`SearchResult` without provider-specific modifications are not separately
demonstrated in this report.

**Evidence:** `test_registry_and_orchestrator_accept_injected_provider` passed.
This supports registry/orchestrator injection compatibility only; Phase 4
remains partial until evidence covers the remaining criteria.

## General tests passed, not SearXNG-specific certification evidence

These tests passed in the full offline suite. They verify general repository
behavior and were not run as SearXNG-specific projection/provenance tests:

- `test_end_to_end_traceability_links_finding_evidence_to_query`
- `test_bidirectional_provenance_walk`
- `test_projection_consistency`
- `test_projection_determinism`

## Not yet certified

Phases 5–10 are **NOT CERTIFIED for SearXNG**. Passing general repository tests
does not establish these provider-specific guarantees:

| Phase | Status | Requirements before certification |
|---|---|---|
| 5. Traceability and provenance | NOT CERTIFIED | Add provider-specific query-to-result-to-evidence/report trace tests, including multi-query isolation and source attribution through persisted links. |
| 6. Evidence integrity and append-only behavior | NOT CERTIFIED | Verify hashes and append-only event behavior for a successful SearXNG-backed collection, in addition to the current failure-path integrity check. |
| 7. Projection consistency | NOT CERTIFIED | Compare report, timeline, and network projections produced from SearXNG fixture collection against the repository records. |
| 8. Projection determinism | NOT CERTIFIED | Repeat fixture-backed SearXNG runs and verify equivalent normalized results and projections after normalizing volatile timestamps/IDs. |
| 9. Query isolation | NOT CERTIFIED | Exercise multiple SearXNG queries and prove that results, evidence links, events, and reports cannot cross query boundaries. |
| 10. Reproducibility | NOT CERTIFIED | Record transport/provider version and non-secret configuration; demonstrate repeatable replay with versioned fixtures and document live-response variability. |
| 11. Final promotion decision | NOT CERTIFIED | Obtain reviewer approval after every required phase and the separate Live Validation Gate pass. |

## Remaining requirements for Certified status

- Provide and review a production-owned injected transport implementation;
  verify its live request, timeout, authentication, rate-limit, and response
  handling outside these offline tests.
- Define and verify what `health()` guarantees for an operational live
  transport. The current method reports only whether a transport is configured
  and makes no health request.
- Complete the separate Live Validation Gate: provider-level live transport
  validation, end-to-end live collection, and operational validation. Offline
  fixture success does not satisfy these stages.
- Complete provider-specific provenance, append-only integrity, projection
  consistency/determinism, query isolation, and reproducibility evidence for
  Phases 5–10.
- Attach sanitized test outputs and reviewed evidence artifacts to this
  report, mapped to each checklist criterion. The provider version/revision,
  review date, and reviewer are not recorded.
- Obtain reviewer sign-off. Until then, keep **Status: Candidate**; do not mark
  the provider Certified.

## Reviewer decision

| Field | Value |
|---|---|
| Decision | Remain Candidate — pending reviewer sign-off |
| Reviewer | Not recorded |
| Date | Not recorded |
