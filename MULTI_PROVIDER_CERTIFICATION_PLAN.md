# Multi-Provider Certification Plan

## 1. Overview

This plan defines a consistent evidence-based lifecycle for certifying current and future providers. Certification evaluates provider behavior against documented correctness, normalization, evidence-integrity, determinism, and projection requirements. It is a governance plan only; it does not implement a provider, conduct validation, grant approval, or change any provider's status.

## 2. Candidate Lifecycle

The intended lifecycle is:

```text
Implementation
↓
Offline Testing
↓
Review
↓
Candidate
↓
Phase 5 Validation
↓
Certified
```

Each transition requires its defined evidence and authorized review. Offline testing and review may support Candidate status but do not replace required live validation. Phase 5 validation must not begin without the required endpoint authorization, environment controls, and approval. A failed or incomplete gate does not imply certification.

## 3. Required Evidence

A certification record should include, as applicable:

- test plans and results, including offline tests;
- execution logs and audit traces;
- certification and validation reports;
- live validation artifacts obtained under authorization; and
- evidence demonstrating provenance, determinism, and projection consistency.

Evidence must be attributable to the provider and software/configuration version evaluated, retained under the applicable evidence-retention policy, and linked from the certification decision record. Gaps, exceptions, and limitations must be explicit; absence of evidence is not evidence of a pass.

## 4. Certification Gates

A provider must satisfy documented acceptance criteria for all applicable gates:

- **Correctness:** Operations produce valid outcomes consistent with the provider contract and defined expectations.
- **Normalization:** Provider responses are mapped to the agreed normalized representation without losing material source information.
- **Provenance:** Evidence remains attributable to its source and linked through intake, repository persistence, and report projection.
- **Determinism:** Identical inputs under the same versions and configuration produce equivalent deterministic processing decisions; external variation is characterized and recorded.
- **Projection consistency:** Reported findings and counts reconcile with repository state under the documented projection rules.

Offline results may establish offline gates but cannot establish real endpoint compatibility or satisfy mandatory live-validation gates. Gate results and any exceptions must be reviewed and recorded before a certification decision.

## 5. Suspension Criteria

Certification may be suspended for documented reasons including:

- a newly identified correctness, security, authorization, or evidence-integrity issue;
- loss or degradation of required capability or availability beyond policy thresholds;
- regression in normalization, provenance retention, determinism, or projection consistency;
- material changes to provider implementation or configuration that invalidate prior evidence; or
- inability to meet applicable governance or operational controls.

Suspension requires an attributable decision, rationale, effective time, scope, and remediation or review path. The provider must not be represented as currently certified while the suspension is active. This plan itself does not suspend any provider.

## 6. Retirement Process

Provider retirement should follow a documented and reviewable process:

1. Record the retirement proposal, rationale, scope, and accountable owner.
2. Assess dependent routing policies, investigations, and retained evidence.
3. Obtain the required governance decision and communicate the effective date.
4. Stop new selection according to the approved transition plan; handle in-flight work explicitly.
5. Preserve audit and evidence records under retention requirements.
6. Update provider inventory and policy records, and record completion.

Retirement must not delete or rewrite historical provenance or certification decisions.

## 7. Re-Certification

Revalidation is required when a material provider implementation, dependency, configuration, response contract, or operating condition changes; after a suspension; or when evidence has expired or become insufficient under policy. The reviewer must identify which gates are affected and determine whether partial or full re-certification is required. Any required live validation must use an authorized endpoint and approved scope.

Record the evaluated version, scope, evidence, gate results, exceptions, and decision. Prior certification evidence may provide context but must not be treated as proof for changed behavior.

## 8. Governance Rules

- Certification status changes require documented evidence and an attributable, authorized decision.
- Candidate status is not equivalent to Certified status; offline testing alone cannot satisfy live-validation requirements.
- Certification, suspension, retirement, and re-certification decisions must be traceable to their evidence and policy version.
- No provider status or readiness decision is made by this plan.
- SearXNG remains Candidate; no authorized validation endpoint or Phase 5 execution is established here, and no promotion to Certified is made.
