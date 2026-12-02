# Live Provider Integration Checklist

## Promotion rule

A provider remains a **Placeholder** or **Candidate** until every applicable
check below passes and its evidence is recorded. The certification status
vocabulary is **Placeholder**, **Candidate**, **Not eligible**, and
**Certified**. A provider may become **Certified** only after every required
phase and the separate Live Validation Gate pass and the Phase 11 decision is
approved. A mock or fixture provider is not a live integration and must never
be represented as production-ready.

**Promotion path:** Complete Phases 1–10, then the [Live Validation
Gate](#live-validation-gate), then Phase 11. Phase 11 cannot approve
Candidate-to-Certified promotion until each required gate stage passes.

Record a checklist copy for each provider and version. Mark each item
`PASS`, `FAIL`, or `N/A`; every `N/A` requires a short reason and reviewer
approval. A failed or undocumented required item blocks promotion. For every
item, map the result to an evidence ID and an artifact location (test name and
observed result, source review, command output, or other relevant artifact).
Evidence must support the specific criterion; a related or general test is not
proof by itself.

**Documentation gap:** `LIVE_PROVIDER_VALIDATION.md` was recorded as absent
from the reviewed worktree. Its contents are unknown and are not inferred or
reproduced here. This checklist does not establish that the missing document
was renamed or moved.

| Review field | Value |
|---|---|
| Provider | |
| Provider version/revision | |
| Review date | |
| Reviewer | |
| Status | Placeholder / Candidate / Not eligible / Certified |
| Evidence location | |

Status and readiness are distinct: passing checks do not change status. Only
the approved Phase 11 decision may change **Candidate** to **Certified**.

Provider-certification phase numbering is independent of the V5 implementation
phases in `v5_evidence_first_design.md`; Phase 5 here is Traceability and
provenance, and the Live Validation Gate is separate.

## Phase 1 — Provider implementation review

- [ ] Provider inherits `SearchProvider`.
- [ ] `provider_name` is defined and stable.
- [ ] Provider capabilities are defined.
- [ ] `search()` is implemented.
- [ ] `health()` is implemented.
- [ ] Provider has no repository imports.
- [ ] Provider has no analysis imports.
- [ ] Provider has no reporting imports.
- [ ] Provider has no timeline imports.
- [ ] Provider has no direct network imports; transport is injected through the
  approved boundary.
- [ ] Provider does not generate repository events directly.
- [ ] Provider does not create evidence directly.

**Pass criteria:** The provider only performs `Query → Search → SearchResult`.
It does not bypass orchestration or mutate repository state.

**Evidence to attach:** Provider source paths and revision; focused import and
dependency-boundary test results; interface conformance tests for
`search()`/`health()`; a short review note for each boundary check.

## Phase 2 — Result normalization

For every result returned:

- [ ] A `SearchResult` instance is produced.
- [ ] URL is present and valid for downstream collection.
- [ ] Title is normalized to the agreed string representation.
- [ ] Snippet is normalized to the agreed string representation.
- [ ] Provider name is preserved.
- [ ] Source field is assigned.
- [ ] Timestamp is assigned in the agreed format and timezone.
- [ ] Metadata is validated against the accepted shape and value types.
- [ ] Empty results are handled without an exception or fabricated result.
- [ ] Malformed results are rejected with a typed, observable error.

**Pass criteria:** No provider-specific response structures escape the
normalization boundary. Normalization preserves source attribution and does not
silently invent or discard material result fields.

**Evidence to attach:** Sanitized representative response fixtures, including
empty and malformed cases; expected normalized `SearchResult` values; unit-test
results covering each item; normalization error examples.

## Phase 3 — Failure handling

Simulate:

- [ ] Timeout.
- [ ] Rate limit response.
- [ ] Authentication failure.
- [ ] Invalid response.
- [ ] Malformed JSON or equivalent response encoding.
- [ ] Empty response.
- [ ] Interrupted network connection.

Verify:

- [ ] The correct `ProviderError` subclass is raised for each failure.
- [ ] The investigation continues where the failure is recoverable; a single
  failed provider request does not masquerade as successful results.
- [ ] A failure event is emitted through the orchestrator/repository event
  architecture.
- [ ] Failure details identify the provider and query without exposing
  credentials.
- [ ] Repository state and the event chain remain valid after each failure.

**Pass criteria:** Failures are typed, visible, attributable, and leave the
repository consistent. Recovery or continuation behavior is tested for each
failure class; unrecoverable query-level failures terminate explicitly.

**Evidence to attach:** One test result per simulated failure; expected
exception and event assertions; before/after repository integrity checks; a
sanitized event-log excerpt. Do not attach live credentials or secret-bearing
headers.

## Phase 4 — Orchestrator compatibility

Verify:

- [ ] `ProviderRegistry.get()` resolves the provider by its registered name.
- [ ] Provider selection works through the supported CLI/orchestrator entry
  point.
- [ ] Provider discovery works through the registry without provider-specific
  orchestration branches.
- [ ] Replacing the provider requires no orchestration changes.
- [ ] `SearchResult` is accepted without provider-specific modifications.

**Pass criteria:** The provider is interchangeable with another conforming
provider. Provider registration and selection do not alter repository,
analysis, reporting, timeline, or network code.

**Evidence to attach:** Registry and CLI selection test results; a substitution
test using a second test provider; the exact command and sanitized output.

## Phase 5 — Traceability and provenance

- [ ] Each search execution is associated with exactly one investigation
  query.
- [ ] Each normalized result retains its provider/source attribution.
- [ ] Every collected evidence record can be traced through the existing
  evidence-link and collection-event records to its query.
- [ ] Evidence referenced by a finding or analytical product exists in the
  repository.
- [ ] Every evidence link references an existing query, collection event, and
  evidence record.
- [ ] A collection event linked to evidence belongs to the same query as its
  evidence link.
- [ ] Duplicate normalized URLs do not produce ambiguous or cross-query
  provenance.
- [ ] Failure records identify the relevant query and provider.

**Pass criteria:** Starting from any reported finding or evidence reference,
an auditor can follow repository records back to the collection event and
investigation query without relying on provider-local state.

**Evidence to attach:** An automated end-to-end traceability test; the related
query, collection-event, evidence-link, and evidence IDs; a sanitized report
excerpt demonstrating the complete trace.

## Phase 6 — Evidence integrity and append-only behavior

- [ ] The provider returns search results only and never creates, edits, or
  deletes evidence.
- [ ] Evidence creation and storage use the existing collector and repository
  APIs.
- [ ] Collected source content, collection metadata, and content hashes remain
  associated with the correct evidence record.
- [ ] Provider failures do not remove or rewrite previously stored records.
- [ ] New collection and failure information is appended through existing
  repository event mechanisms.
- [ ] Event-log verification succeeds after successful and failed runs.

**Pass criteria:** Provider integration preserves evidence-first,
append-only repository behavior; no alternate persistence or mutation path is
introduced.

**Evidence to attach:** Repository event-log verification output; evidence
hash verification results for fixtures; tests proving failed requests do not
mutate prior records; source review of all provider-side repository access.

## Phase 7 — Projection consistency

- [ ] Reports include the evidence and provenance associated with the query.
- [ ] Timeline entries reflect the persisted events for the run.
- [ ] Network edges correspond to persisted relationships and evidence links.
- [ ] Findings and analytical products reference existing repository records.
- [ ] No projection introduces records, relationships, or source details absent
  from the repository.
- [ ] Successful, empty, partially failed, and fully failed runs produce
  internally consistent projections.

**Pass criteria:** Report, timeline, and network output agree with the
repository state and do not contradict its evidence links or events.

**Evidence to attach:** Tests comparing each projection to its source
repository records for success, empty-result, and failure fixtures; sanitized
representative report, timeline, and network outputs.

## Phase 8 — Projection determinism

- [ ] Rebuilding projections from the same repository state yields equivalent
  output.
- [ ] Provider result order does not change deduplicated evidence or
  relationships, except where an explicitly documented stable ordering applies.
- [ ] URL canonicalization and deduplication are deterministic.
- [ ] Output ordering is stable or explicitly normalized before comparison.
- [ ] Volatile fields such as timestamps and generated IDs are excluded or
  normalized in deterministic comparisons.

**Pass criteria:** Given the same persisted inputs and configuration,
projections are reproducible and do not depend on incidental iteration order
or provider response ordering.

**Evidence to attach:** Repeat-run test output; reordered-response fixture
results; normalized projection snapshots or hashes and the normalization
method used.

## Phase 9 — Query isolation

- [ ] Results from one query cannot be linked to another query accidentally.
- [ ] Evidence links are validated against the collection event’s query.
- [ ] Reports and projections for a query do not include unrelated query data
  unless the API explicitly requests a repository-wide view.
- [ ] Concurrent or sequential runs do not reuse query, collection-event, or
  evidence identifiers incorrectly.
- [ ] Provider errors and status events are attributed to the correct query.

**Pass criteria:** A query cannot read or claim another query’s evidence
through provider selection, deduplication, storage, or reporting.

**Evidence to attach:** Multi-query isolation tests using distinct fixtures;
cross-query link rejection tests; assertions on query-scoped reports and
event records.

## Phase 10 — Reproducibility

- [ ] Provider identity, version, non-secret configuration, and query are
  recorded sufficiently to explain a run.
- [ ] Tests use fixed fixtures and require no live service, credentials, or
  external API.
- [ ] The same fixture and configuration reproduce equivalent normalized
  results and projections.
- [ ] Differences in live provider responses are retained as collected
  evidence rather than represented as deterministic behavior.
- [ ] Verification instructions identify the commands, environment
  requirements, and expected results.

**Pass criteria:** Another reviewer can repeat the offline verification and
understand which parts of a live run depend on the provider’s changing
response.

**Evidence to attach:** Fixture revisions and hashes; provider version and
non-secret configuration; exact test commands and results; documented
environment prerequisites. Never include API keys, tokens, or credential
files.

## Live Validation Gate

This gate is not a certification phase and does not replace Phase 5
(Traceability and provenance). Record each stage independently. A fixture-only
result cannot satisfy either live stage. Its required results are reviewed at
Phase 11 before any Candidate-to-Certified decision.

### Offline fixture validation

- [ ] Fixed, recorded fixtures cover the provider response and relevant empty,
  malformed, and failure cases.
- [ ] The focused offline tests pass with live tests disabled.
- [ ] The full offline suite passes without requiring internet access.

**Evidence:** Fixture paths/revisions, exact commands and observed results,
including the live-test skip result. This stage establishes offline behavior
only; it does not establish live transport or operational behavior.

### Provider-level live transport validation

- [ ] The production-owned injected transport reaches the configured provider
  and returns a normalized provider response.
- [ ] Timeout, authentication, rate limiting, invalid response, malformed
  response, and interrupted-connection behavior are observed and recorded as
  applicable.
- [ ] Transport configuration and health behavior are documented without
  recording secrets.

**Evidence:** Sanitized request/response and transport logs, configuration
record with secrets omitted, observed failure results, and exact execution
environment. This stage tests the provider transport boundary only; it does
not establish end-to-end collection or operational readiness.

### End-to-end live collection

- [ ] A live provider result is collected through the normal orchestrator and
  existing repository/evidence APIs.
- [ ] Query, event, evidence-link, and evidence provenance are verified.
- [ ] Reports and other applicable projections match persisted records.

**Evidence:** Run identifier, query/event/evidence IDs, integrity checks, and
sanitized projection comparisons. Do not equate provider-level search success
with successful end-to-end collection.

### Operational validation

- [ ] The deployed transport's health behavior and timeout configuration are
  verified in the intended environment.
- [ ] Authentication and rate-limit handling are verified with the approved
  operational configuration.
- [ ] An operator can reproduce the verification and identify the responsible
  service/configuration version.

**Evidence:** Environment and version records, health/timeout observations,
sanitized operational logs, and reviewer confirmation. Do not infer this stage
from unit tests or a single successful live request.

## Phase 11 — Final promotion decision

- [ ] All required checks in Phases 1–10 and the separate Live Validation Gate
  pass.
- [ ] Every `N/A` has a reason and reviewer approval.
- [ ] No unresolved failure, integrity, provenance, consistency,
  determinism, or isolation issue remains.
- [ ] Test artifacts and review evidence are stored at the location recorded
  above.
- [ ] A reviewer approves the evidence-based decision before status changes.
- [ ] Provider status changes from Candidate to Certified only after this
  review is complete.

| Decision field | Value |
|---|---|
| Decision | Remain Candidate / Not eligible / Certified |
| Decision rationale | |
| Open failures or approved exceptions | |
| Reviewer approval | |
| Date | |

If any required item fails or lacks evidence, do not certify the provider.
Record whether it remains **Candidate** or is **Not eligible**, with rationale.
Placeholder and mock providers remain **Placeholder** regardless of checklist
completion; this checklist evaluates readiness for a separate live-provider
implementation and does not itself promote one.
