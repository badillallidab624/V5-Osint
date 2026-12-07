# SearXNG Phase 5 Execution Guide

## 1. Objective

Phase 5 exists to verify, through authorized live validation:

- real endpoint compatibility;
- live query execution;
- provider response normalization;
- evidence-chain preservation;
- audit trace integrity;
- projection consistency; and
- deterministic behavior under identical inputs.

Offline certification does not satisfy these requirements. Only live validation evidence obtained from the approved environment may support certification.

## 2. Entry Criteria

Phase 5 shall not begin unless all of the following prerequisites are satisfied:

- the endpoint is authorized;
- the endpoint is reachable;
- the endpoint owner is identified;
- TLS is configured;
- authentication requirements, if any, are defined;
- the risk review is completed;
- the authorization record is approved; and
- Phase 5 approval is granted.

If any prerequisite is missing Phase 5 must not begin.

## 3. Test Environment Requirements

Phase 5 validation must use:

- a non-production environment;
- an isolated validation scope;
- a limited query volume;
- no sensitive targets;
- logging enabled; and
- evidence retention enabled.

## 4. Live Validation Sequence

### Step 1: Validate Endpoint Accessibility

Validate that the approved endpoint is accessible from the validation environment.

Capture:

- URL;
- date and time; and
- TLS status.

### Step 2: Execute Provider Live Smoke Test

Execute a live smoke test through the SearXNG provider.

Record:

- query;
- response status; and
- latency.

### Step 3: Validate Parsing

Confirm that the provider correctly extracts:

- titles;
- URLs; and
- snippets.

### Step 4: Validate Provenance

Confirm that the evidence chain remains intact throughout the live validation flow.

### Step 5: Validate Repository Ingestion

Confirm that returned records are persisted correctly in the repository.

### Step 6: Validate Report Projection

Confirm that finding counts and other projected values match the repository state.

### Step 7: Validate Determinism

Repeat an identical query and compare the resulting behavior and normalized evidence.

Document acceptable differences, including differences that do not affect normalized meaning or audit trace integrity.

## 5. Evidence Artifacts

The validation record must retain:

- screenshots;
- logs;
- raw responses;
- normalized responses;
- repository records;
- report outputs; and
- validation notes.

## 6. Pass Criteria

Phase 5 passes only when:

- no crashes occur;
- live query execution succeeds;
- provider normalization succeeds;
- provenance is retained;
- reporting consistency is maintained; and
- determinism checks are acceptable.

## 7. Failure Criteria

Phase 5 fails when any of the following occurs:

- the endpoint is unavailable;
- parsing is incorrect;
- provenance is lost;
- a report mismatch is detected;
- a repository mismatch is detected; or
- deterministic requirements are violated.

## 8. Certification Decision Matrix

| Outcome | Result |
|---|---|
| All checks pass | Eligible for Certified |
| Minor issues | Repeat validation |
| Major issues | Remain Candidate |
| Critical issues | Validation failed |

## 9. Post-Validation Actions

After live validation:

- produce the validation report;
- update the certification report;
- archive the evidence;
- record the decision; and
- update the readiness review.

## 10. Final Governance Rule

No provider may be promoted from Candidate to Certified solely on offline testing.

Live validation evidence is mandatory.
