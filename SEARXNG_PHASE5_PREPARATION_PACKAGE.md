# SearXNG Phase 5 Preparation Package

## Purpose

Document what must be in place before any live SearXNG validation may begin.
This package is preparation guidance only. It does not authorize or perform a
live request, network activity, provider promotion, or certification
advancement.

**Current status:** Documentation Consistency Status is **READY FOR PHASE 5
PREPARATION**. SearXNG remains **Candidate**. No live request has been
executed, and no live endpoint has been authorized.

## 1. Phase 5 scope

**Phase 5 — Traceability & Provenance Certification** validates whether
SearXNG-backed collection can be traced through the existing V5 records:

- Each search execution and normalized result is associated with the correct
  investigation query and provider/source attribution.
- Collected evidence, collection events, and evidence links point to existing
  records and preserve their query relationship.
- Findings and analytical products can be traced back through evidence links
  and collection events to the originating query.
- Multiple queries remain isolated; results and evidence cannot be attributed
  to another query.

Phase 5 does **not** validate endpoint reachability, transport reliability,
authentication, rate-limit behavior, operational health, production
availability, or production readiness. It does not certify the provider by
itself.

Phase 5 is a provider-certification phase. The **Live Validation Gate** is a
separate pre-promotion gate with its own stages: offline fixture validation,
provider-level live transport validation, end-to-end live collection, and
operational validation. The gate does not replace or renumber Phase 5. Evidence
from a live run may support Phase 5, but each Phase 5 criterion must still be
verified and recorded against the Provider Certification Checklist.

## 2. Authorized live endpoint requirements

`SEARXNG_URL` must be handled as a controlled configuration value:

- The exact endpoint must be explicitly approved by the designated reviewer
  for the stated scope and planned date before it is configured or contacted.
- The reviewer must confirm that the endpoint is reachable and approved for
  the planned test. Reachability must not be probed as part of preparation;
  it may be checked only during the separately approved live run.
- Record the approved endpoint identity, approval, scope, and date in
  controlled review notes. Do not commit the URL to the repository, this
  package, fixtures, or ordinary test output.
- Do not embed credentials in the URL or configuration. Do not include
  credentials, tokens, cookies, or secret-bearing headers in logs or evidence.
- Keep any local configuration out of version control. `.env.example` must
  remain an example with a blank `SEARXNG_URL`; it is not an authorization
  record.

**Required reviewer approval:** A named reviewer must approve the endpoint,
planned request scope, operator, date, evidence location, and the decision to
enable live tests. Approval must be recorded before `SEARXNG_LIVE_TESTS` is
set to `true`. If any approval detail is missing or changes, the run is NO-GO
until it is reviewed again.

No endpoint is currently authorized. Do not populate `SEARXNG_URL` or make a
request under this preparation package.

## 3. Live validation prerequisites

All prerequisites must be checked before the first live request:

- [ ] SearXNG status is confirmed as **Candidate**.
- [ ] Certification documentation is harmonized and the current checklist and
  report are identified.
- [ ] The exact endpoint is approved for the planned scope.
- [ ] A reviewer is assigned and approval is recorded.
- [ ] An operator is assigned.
- [ ] A controlled evidence location is assigned and access is confirmed.
- [ ] The live validation date and time window are planned and approved.
- [ ] Configuration names, types, and values are validated without sending a
  request; the approved endpoint is handled as described in Section 2.
- [ ] The run is scoped to the approved live smoke test; the full offline suite
  remains configured with live tests disabled.
- [ ] A fixture/replay path and evidence capture plan are ready.

If any prerequisite is unchecked, do not enable live tests or proceed to
execution.

## 4. First live run procedure

This section describes a future procedure only. It is not an instruction to
run now.

### Preparation

1. Reconfirm written reviewer approval, endpoint identity, scope, operator,
   date, and evidence location.
2. Confirm Candidate status and the current code revision. Keep the approved
   endpoint and any local configuration out of committed files.
3. Validate configuration values without issuing a request. Confirm timeout
   and TLS verification settings, and ensure credentials are not embedded.
4. Confirm the focused live test and its injected transport behavior. Do not
   use live-enabled settings for normal test discovery or the full offline
   suite.
5. Capture the initial Run Manifest and note that the request has not yet
   started.

### Execution

1. Only within the approved window, configure the approved `SEARXNG_URL` in
   the local environment and explicitly enable the approved live test.
2. Run only the reviewer-approved SearXNG live smoke test and query scope.
   Do not add queries or broaden scope during execution.
3. Record start/end time, observed transport status, elapsed time, and
   normalized result count. Do not retry or continue after an unexpected
   outcome without reviewer approval.

### Evidence capture

1. Save the Run Manifest, Configuration Summary, Transport Result,
   Normalization Result, and Replay Evidence at the assigned controlled
   location.
2. Preserve sanitized output and any approved response fixture needed for
   replay. Remove secrets and redact the endpoint from repository-bound
   artifacts.
3. Record every failure or deviation; do not replace failed output with a
   success-shaped result.

### Shutdown

1. Stop the test process and any test-owned transport process.
2. Disable live tests (`SEARXNG_LIVE_TESTS=false`) and remove the approved
   endpoint from the process environment.
3. Confirm no request, retry, or background activity remains.
4. Preserve approved evidence; remove temporary files only when their
   retention is not required.

### Post-run review

1. A reviewer checks the evidence against the approved plan and this package.
2. Verify replay from the captured fixture without network access.
3. Classify the outcome using Section 6 and record deviations or blockers.
4. Update the checklist and SearXNG certification report without changing
   Candidate status or implying broader validation than was performed.

## 5. Required evidence

Store artifacts only at the assigned evidence location. The endpoint must not
be committed; where necessary, record its exact value only in approved
controlled review notes and use a redacted identifier in repository-bound
documentation.

### Run Manifest

- Date and time, including timezone, and the approved run window.
- Code revision and relevant test/fixture revision.
- Reviewer and operator.
- Approved test/query scope and run identifier.
- Evidence location and retention reference.

### Configuration Summary

- Approved endpoint identity; exact URL only in controlled review notes, not
  committed artifacts.
- Timeout value.
- TLS verification mode.
- Live-test flag state and confirmation it was enabled only for the approved
  run.
- Confirmation that no credentials were embedded or captured.

### Transport Result

- Success or failure classification.
- Observed response/status code, where available.
- Request start/end time and elapsed time.
- Sanitized transport output and any typed error.
- No credentials, tokens, cookies, or secret-bearing headers.

### Normalization Result

- Number of results returned.
- Confirmation that each returned item passed the `SearchResult` contract and
  required metadata validation.
- Sanitized normalized output or an approved artifact reference.
- Empty results recorded as empty, not converted to fabricated results.

### Replay Evidence

- Sanitized fixture location and revision/hash.
- Confirmation of replay command or procedure and observed result.
- Evidence that replay used no network and reproduced the expected normalized
  response or expected typed failure.

## 6. Outcome classification

| Outcome | What it proves | What it does not prove |
|---|---|---|
| **Transport Failure** | The request did not complete successfully at the transport boundary; the observed error/status and elapsed time are recorded. | It does not establish provider response validity, normalization correctness, provenance, provider unavailability beyond this attempt, or successful live validation. |
| **Provider Failure** | The request reached a provider response that represents a provider-side or request-level failure, such as an error status; the failure was observed and classified. | It does not prove a successful search, normalized results, end-to-end collection, or operational reliability. |
| **Normalization Failure** | A response was received but could not be accepted as a valid normalized `SearchResult` response; the rejection path and sanitized input are recorded. | It does not prove the provider response was correct, that results can be collected, or that provenance/projections are valid. |
| **Empty Valid Result** | The provider returned a valid response with zero results, and the empty case was handled without fabricating results. | It does not prove the query was comprehensive, the service is unhealthy, or that non-empty results work. |
| **Successful Live Smoke Test** | The approved request reached the provider and produced a response that was accepted and normalized for the smoke-test scope. | It does not prove end-to-end evidence collection, Phase 5 provenance, projection consistency, repeatability, operational readiness, or certification. |
| **Successful Validation Run** | All checks in the approved validation plan passed and the required evidence, including offline replay, was reviewed. | It does not automatically pass every certification phase, authorize production use, or change Candidate status to Certified. |

If an outcome does not fit these definitions, record it as an unexpected result
and treat it as a blocker pending reviewer assessment.

## 7. Post-run review

The reviewer must verify and record:

- Evidence completeness, sanitization, and consistency with the approved run
  scope.
- Replay succeeds using the recorded fixture without network activity.
- The checklist and certification report are updated with exact test names,
  observed outcomes, evidence locations, and remaining requirements.
- The report distinguishes provider-level transport evidence from end-to-end
  live collection and operational evidence.
- Remaining blockers, deviations, approved exceptions, and follow-up owners.
- SearXNG remains **Candidate** unless a separate, fully evidenced Phase 11
  review later approves a certification decision. This preparation package
  does not authorize such a decision.

## 8. Certification boundaries

A successful live request does **not** mean:

- SearXNG is **Certified**.
- SearXNG is production-ready.
- SearXNG is operationally validated.
- Phase 5 Traceability & Provenance Certification has passed.
- Projection consistency, determinism, query isolation, or reproducibility
  have been demonstrated.

The Live Validation Gate and all applicable Provider Certification Checklist
phases remain required. Certification advancement requires complete evidence
and reviewer approval at Phase 11. SearXNG remains **Candidate** unless that
separate process is completed and approved.

## 9. Phase 11 inputs

The Phase 11 Final Review & Promotion Decision must have the following inputs
available and mapped to checklist criteria:

- Completed `LIVE_PROVIDER_INTEGRATION_CHECKLIST.md`, including evidence for
  each applicable item, approved N/A rationales, and all Live Validation Gate
  stages.
- Updated `SEARXNG_PROVIDER_CERTIFICATION_REPORT.md` with status, exact
  verification results, phase outcomes, evidence locations, limitations, and
  remaining blockers.
- Run Manifest, Configuration Summary, Transport Result, Normalization
  Result, and Replay Evidence from the approved run, sanitized and stored at
  the assigned location.
- Provider-specific traceability/provenance, evidence integrity,
  projection consistency/determinism, query isolation, and reproducibility
  results for applicable phases.
- Reviewer identity, approval record, decision rationale, and date.

The report template, `PROVIDER_CERTIFICATION_REPORT_TEMPLATE.md`, may be used
to structure the final review. Missing evidence, an unrun required gate stage,
or an unresolved blocker prevents a Certified decision. Phase 11 must not
infer evidence from a successful smoke test.

## 10. Go / No-Go checklist

### GO only when all are checked

- [ ] Endpoint approved in writing for the stated scope and date.
- [ ] Controlled evidence path assigned and access confirmed.
- [ ] Reviewer assigned and approval recorded.
- [ ] Candidate status confirmed.
- [ ] Live test plan and query scope approved.
- [ ] Configuration validated without sending a request.
- [ ] Replay fixture path and verification procedure available.

| Review field | Value |
|---|---|
| Decision | GO / NO-GO |
| Reviewer | |
| Approval date | |
| Evidence location | |
| Rationale or blockers | |

If any GO item is unchecked, the decision is **NO-GO**. Based on the current
state recorded above (no approved endpoint and no live request authorization),
the current decision is **NO-GO**. This package creates no authorization and
does not perform validation.
