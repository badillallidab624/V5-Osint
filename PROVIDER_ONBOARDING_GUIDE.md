# Provider Onboarding Guide

## 1. Overview

This guide defines a repeatable, provider-agnostic process for evaluating, onboarding, testing, reviewing, and certifying a new provider. The process aligns with the provider interface, query-routing and result-fusion architecture, and certification lifecycle. Onboarding documentation does not itself implement a provider, authorize live use, or change certification status.

## 2. Provider Selection Review

Before implementation, document and review:

- **Capability:** Whether the provider's declared capabilities support the intended investigation operations and normalized output requirements.
- **Licensing constraints:** Applicable terms and restrictions affecting use, storage, redistribution, attribution, query volume, or retention.
- **Operational risks:** Availability, reliability, data handling, failure modes, and relevant operational dependencies.
- **Certification feasibility:** Whether required offline evidence, fixtures, auditability, provenance, and authorized live validation can be obtained.

Record the review scope, sources, assumptions, risks, and outcome. Selection for evaluation is not certification or authorization to perform live queries.

## 3. Implementation Phase

When implementation is separately authorized, the provider must:

- adhere to the canonical provider interface;
- normalize results according to shared requirements without fabricating or silently discarding material values; and
- preserve provider identity, acquisition context, and provenance through downstream processing.

Provider-specific behavior must remain documented and must not alter shared contract semantics. This guide defines requirements but does not request or perform implementation work.

## 4. Fixture Creation Phase

Create a controlled fixture set that includes representative provider responses and relevant edge cases. Fixtures must:

- represent expected response shapes and meaningful variation, including incomplete or malformed cases where applicable;
- be safe to retain and use under applicable licensing and data-handling constraints;
- produce deterministic test inputs and expected outcomes;
- identify source, provenance, and fixture/version context; and
- be retained with recorded test artifacts and change history.

Fixtures must not be treated as evidence of live endpoint compatibility.

## 5. Offline Testing Phase

Execute and record results for:

- **Provider Tests**;
- **Normalization Tests**;
- **Projection Tests**;
- **Determinism Tests**; and
- **Audit Tests**.

The offline evidence package must identify provider version, test and fixture versions, configuration, expected and actual outcomes, logs, failures, deviations, and reviewer-visible limitations. Confirm deterministic processing and projection behavior for identical controlled inputs, provenance retention, and report consistency with repository state. Offline testing does not replace Phase 5 live validation.

## 6. Technical Review Phase

A technical review should assess:

- findings and unresolved failures;
- conformance with the provider abstraction and architecture specifications;
- completeness and reliability of test results; and
- completeness, traceability, and retention of evidence.

Record reviewer identity, review scope, findings, exceptions, remediation requirements, and disposition. Unresolved mandatory failures prevent progression to Candidate consideration.

## 7. Candidate Promotion Criteria

Candidate consideration requires:

- implementation complete for the proposed scope;
- required offline tests passed and evidence recorded; and
- required provider, test, and governance documentation complete.

Candidate status is not Certified. It does not imply that a live endpoint is authorized, that Phase 5 has been executed, or that readiness is GO. Candidate status must be established through a separate documented decision; this guide grants no status.

## 8. Phase 5 Validation Readiness

Before Phase 5 live validation, establish and document:

- an authorized endpoint;
- an approved deployment plan and controlled non-production validation environment;
- a readiness review; and
- required authorization and Phase 5 approval records.

Also confirm the endpoint owner, reachability, transport security, authentication requirements if applicable, risk review, isolation, query limits, logging, and evidence retention. If any mandatory prerequisite or approval is missing, Phase 5 must not begin. This guide does not authorize live validation or supply endpoint configuration.

## 9. Certification Path

The provider lifecycle is:

```text
Implementation
↓
Offline Testing
↓
Candidate
↓
Phase 5
↓
Certified
```

Each transition is evidence-gated and requires an attributable review/decision. Phase 5 must be performed under approved conditions. Certification requires successful completion and review of all applicable gates, including live validation, provenance, determinism, audit traceability, and projection consistency. No promotion is automatic.

## 10. Suspension and Retirement

- **Certification removal:** A provider may be suspended or have certification revoked through a documented decision when evidence, compliance, or operational conditions warrant it. Record rationale, affected scope, effective date, decision owner, and remediation or appeal/review path.
- **Retirement process:** Document the retirement proposal and decision; assess routing and investigation dependencies; define treatment of in-flight work; stop new selection according to the approved plan; preserve historical evidence; and update provider inventory and policies.
- **Re-certification requirements:** Re-evaluate affected gates after material implementation, dependency, configuration, contract, or operating changes, following suspension, or when prior evidence is no longer sufficient. Re-certification must be based on current, version-specific evidence and include live validation where required.

Historical certification records and provenance must not be deleted or rewritten during suspension, retirement, or re-certification.

## 11. Governance Rules

- Preserve provenance from provider response through normalized record, repository persistence, fusion, and report projection.
- Maintain projection consistency with repository state and document reconciliation outcomes.
- Demonstrate deterministic behavior for identical controlled inputs and versions; record external response variation.
- Make onboarding, certification, suspension, retirement, and re-certification decisions auditable and evidence-based.
- Candidate is not Certified; offline testing is not a substitute for approved live validation.
- This guide creates no runtime behavior, implementation-specific requirements, endpoint authorization, approval, certification, or readiness decision. SearXNG remains Candidate unless separately changed through documented governance.
