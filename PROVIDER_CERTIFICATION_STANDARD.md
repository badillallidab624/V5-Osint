# Provider Certification Standard

## 1. Overview

This standard defines universal, evidence-based certification requirements for every provider. Certification establishes whether a specific provider version and evaluated scope meets required correctness, determinism, traceability, auditability, provenance, and projection-consistency controls. Certification is a governance decision based on reviewed evidence; it is not inferred from implementation completion or offline test success alone.

## 2. Certification Principles

Certification decisions must evaluate:

- **Correctness:** Provider behavior and outputs meet the documented contract and acceptance criteria.
- **Determinism:** Processing and projections are repeatable for identical inputs and versions; external variation is characterized and recorded.
- **Traceability:** Every output can be linked to the request, provider, operation, and downstream record.
- **Auditability:** Decisions and execution outcomes can be reconstructed from retained records.
- **Provenance:** Evidence remains attributable to its source provider and acquisition context.
- **Projection consistency:** Reports and derived counts reconcile with repository state under the applicable projection rules.

## 3. Certification Stages

The intended lifecycle is:

```text
Implementation
↓
Fixture Creation
↓
Offline Testing
↓
Technical Review
↓
Candidate
↓
Phase 5 Validation
↓
Certified
```

Each stage requires documented completion evidence and review appropriate to that stage. Candidate is a pre-certification status. Offline testing cannot establish live endpoint compatibility or replace mandatory Phase 5 validation. Phase 5 may begin only with the required endpoint authorization, approved scope, environment controls, and approval records. No stage transition is automatic.

## 4. Offline Certification Requirements

Before a provider can be considered a Candidate, offline evidence must address:

- parsing of representative fixtures, including malformed and incomplete inputs;
- normalization to the canonical result requirements;
- retention and traceability of provider identity and provenance; and
- deterministic repository/report projections using controlled inputs.

Offline test evidence must identify the provider version, fixture set, rules/configuration, expected results, actual results, failures, and limitations. Offline evidence does not establish that a live provider endpoint is compatible or available.

## 5. Live Validation Requirements

Certification requires approved live validation evidence that demonstrates, within the authorized validation scope:

- use of an authorized and approved endpoint;
- successful live query execution;
- successful normalization of live responses while retaining source context; and
- repository consistency, including projection/report reconciliation with persisted repository state.

Live validation must follow the approved validation and evidence-retention procedures. If a prerequisite or approval is absent, live validation must not begin. This standard does not authorize an endpoint or grant approval.

## 6. Mandatory Test Categories

The certification evidence set must cover the following categories, with applicable offline and live coverage identified:

- **Provider Tests:** Contract behavior, query execution outcomes, capabilities, and provider error reporting.
- **Normalization Tests:** Correct mapping, missing/malformed data handling, and preservation of source information.
- **Projection Tests:** Consistency of repository-derived reports and counts.
- **Determinism Tests:** Stable processing and projection behavior for identical controlled inputs, including deterministic ordering.
- **Error Handling Tests:** Timeout, malformed response, unavailable provider, and partial-result behavior.
- **Audit Trace Tests:** Continuity of query/provider/operation identifiers and provenance through downstream records and projections.

Test scope, evidence, and exclusions must be recorded. A category may not be marked passed without verifiable results.

## 7. Required Evidence

The certification record must include, as applicable:

- execution logs and audit traces;
- test reports, including results for each mandatory category;
- representative fixtures and their expected outcomes;
- certification records identifying provider/version/scope, reviewers, exceptions, and decision; and
- validation reports and authorized live-validation artifacts.

Evidence must be attributable, retained under the applicable policy, and linked to the exact provider version and configuration evaluated. Gaps and limitations must be explicit. Missing evidence is not a pass.

## 8. Failure Conditions

Examples of certification failure include:

- incorrect parsing or normalization;
- loss or corruption of provenance;
- repository/report projection mismatch;
- audit trace failure or inability to reconstruct an operation;
- deterministic processing requirements violated; or
- failure to meet required live-validation controls.

Failures must be recorded with severity, affected scope, evidence, and disposition. A failed gate blocks promotion until remediation and the required re-evaluation are documented.

## 9. Certification Outcomes

- **Rejected:** The provider or submission does not meet the applicable entry or evidence requirements and is not accepted into the certification lifecycle. Re-entry requires documented remediation and review.
- **Candidate:** The provider has passed the applicable implementation/offline review gates for Candidate consideration but has not completed certification. Candidate is not Certified and does not imply live-validation approval.
- **Certified:** Required gates, including approved live validation, have passed for the documented provider version and scope, and an authorized decision is recorded.
- **Suspended:** A previously Certified provider is temporarily not eligible for certified use pending investigation, remediation, or review.
- **Retired:** The provider has been intentionally withdrawn from future use under a documented retirement process; historical evidence remains retained.
- **Revoked:** Certification is withdrawn because the certification basis is invalid, an applicable control was materially breached, or another documented governance decision requires withdrawal.

Each outcome must have a defined scope, effective date, rationale, decision owner, and linked evidence. Outcome labels must not be used interchangeably.

## 10. Governance Rules

- Certification decisions are evidence-based only; unsupported claims or informal assurances are insufficient.
- No automatic promotions are permitted.
- Certification status changes require documented, attributable decisions and supporting evidence.
- Candidate status is not certification, and offline testing alone cannot satisfy live-validation requirements.
- Suspension, retirement, revocation, and re-certification must preserve historical audit and provenance records.
- This standard makes no certification or readiness decision for any provider. SearXNG remains Candidate; Phase 5 remains unexecuted unless separately documented through the appropriate governance process.
