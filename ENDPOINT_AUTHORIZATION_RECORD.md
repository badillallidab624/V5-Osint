# SearXNG Endpoint Authorization Record

> **Current record state: Nominated — Pending. Not approved or authorized.**
> This review draft records a nomination only and must not be used to initiate a
> live request. Endpoint authorization is necessary but not sufficient for
> live validation; the Phase 5 readiness decision and approved run scope must
> also permit the activity.

## 1. Record information

| Field | Value |
|---|---|
| Record ID | `DRAFT-SXR-ENDPOINT-001` (provisional; assign governed ID before approval) |
| Review Date | 2026-12-02 |
| Nomination Date | 2026-12-02 |
| Reviewer | Not assigned |
| Approver | Not assigned |
| Provider | SearXNG |
| Provider Status | Candidate |
| Current Certification Status | Candidate |
| Current Readiness Status | NO-GO |
| Record Status | Nominated — Pending review |
| Record Revision | Draft 1 |

Do not change SearXNG's Candidate status by completing or approving this
record. Record status applies only to endpoint authorization.

## 2. Purpose

This record nominates a proposed SearXNG endpoint for future review and, if
all requirements are met, possible approval for a defined validation scope
and time period. Nomination is not approval. The approver must review the
endpoint, environment, risks, handling requirements, and selected scope
before setting the decision status to **Approved**.

Approval of an endpoint does **not**:

- Certify the provider.
- Authorize production use.
- Satisfy the Phase 11 Final Review & Promotion Decision.
- Change SearXNG's Candidate status.
- Override a NO-GO readiness decision or authorize activity outside the
  approved scope and period.

**Decision: PENDING.** The endpoint is nominated but has not been deployed,
reviewed, validated, or approved. No live validation or network activity is
authorized by the current record.

## 3. Endpoint identification

The nomination fields below use only the information supplied; all
endpoint-specific values remain UNKNOWN until provided and reviewed. Do not
enter credentials, tokens, secrets, passwords, private keys, cookies, or
secret-bearing headers anywhere in this record or its attachments.

| Field | Value |
|---|---|
| Endpoint Name | SearXNG Self-Hosted Validation Instance |
| Endpoint Owner | V5 OSINT Project Maintainer (formal owner confirmation pending) |
| Environment | Validation / Non-Production |
| Provider | SearXNG |
| Provider Status | Candidate |
| Endpoint URL | UNKNOWN |
| Protocol | UNKNOWN |
| Host | UNKNOWN |
| Port | UNKNOWN |
| Authentication Required | UNKNOWN |
| Authentication Method | UNKNOWN |
| Deployment Location | UNKNOWN |
| TLS Configuration | UNKNOWN |
| Reachability Status | UNKNOWN |
| Reviewer Notes | Formal nomination only; see blockers below. No endpoint details were supplied beyond name, owner role, and environment. |

When details become available, store them only in the approved
access-controlled review record and configuration location. Never commit an
endpoint URL or credentials to the repository. If the endpoint is sensitive,
restrict the record and use a redacted reference in repository-bound artifacts.
Confirm endpoint ownership and reachability only through the approved review
process; do not probe it before approval.

## 4. Approval requirements

All required items must be complete before the approver may set the record to
**Approved**:

- [ ] Endpoint owner identified and ownership confirmation recorded.
- [ ] Endpoint reachability is confirmed through owner-provided or otherwise
  approved evidence; no unapproved network probe is used for confirmation.
- [ ] Endpoint explicitly approved for the exact validation scope and period.
- [ ] TLS requirements reviewed, including verification expectations.
- [ ] Authentication approach reviewed; credentials remain outside this
  record and repository.
- [ ] Logging expectations reviewed for sensitive-value redaction.
- [ ] Evidence storage and retention reviewed.
- [ ] Replay and fixture handling policy reviewed.
- [ ] Privacy review completed for queries, results, and captured response
  data.
- [ ] Configuration reviewed without making a network request.
- [ ] Reviewer assigned.
- [ ] Approver identified and approval trail requirements confirmed.

Record evidence or comments for each item. Any unchecked required item keeps
the status **Pending** or results in **Rejected**; it must not be treated as
implicit approval.

### Current blockers to approval

The following items prevent approval. Resolve each with evidence before
changing this record from **Pending**:

| ID | Severity | Blocker | Required resolution |
|---|---|---|---|
| BLK-001 | High — approval blocked | Endpoint URL, protocol, host, and port are UNKNOWN; the nominated instance is not yet uniquely identifiable. | Obtain the deployment's endpoint identity from the owner and record it in the controlled record. |
| BLK-002 | High — approval blocked | Deployment location, TLS configuration, and authentication requirements/method are UNKNOWN. | Have the owner document these details; reviewer must assess them. Never store credentials or secrets. |
| BLK-003 | High — approval blocked | Reachability is UNKNOWN and no approved reachability evidence exists. | Obtain owner-provided or otherwise approved evidence; do not perform an unapproved network probe. |
| BLK-004 | High — approval blocked | The owner role is nominated, but formal ownership confirmation, reviewer assignment, approver assignment, and endpoint approval are pending. | Obtain owner confirmation; assign reviewer and approver; record their review and approval for a defined scope and period. |
| BLK-005 | High — approval blocked | Endpoint-specific likelihood and impact have not been assessed because deployment details are unknown. | Complete and review the Section 5 risk ratings and mitigations after details are available. |
| BLK-006 | High — approval blocked | Validation scope, date/time window, operator, evidence location, and retention are not approved. | Complete the scope and evidence fields, confirm handling requirements, and obtain reviewer approval. |

## 5. Risk assessment

This initial risk assessment is a draft based on the absence of endpoint
details. The risk statements and mitigations are preparation notes, not
endpoint-specific findings. Likelihood and impact cannot be rated until the
endpoint and scope are identified and reviewed.

| Area | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| Confidentiality | Queries, results, endpoint details, or captured data could expose sensitive information. | Not assessable without endpoint/scope | Potentially high | Use non-sensitive approved queries, restrict evidence access, redact endpoint and sensitive response data from repository-bound artifacts. |
| Integrity | Results or evidence could be misattributed or create inconsistent records if collection bypasses the existing path. | Not assessable without endpoint/scope | High if realized | Use only the approved orchestration/repository path; verify record integrity and query-to-evidence provenance. |
| Availability | Requests could impose unintended load or service impact. | Not assessable without endpoint/scope | To be assessed by owner | Approve a narrow scope, timeout, request limits, and stop conditions; no unapproved retries. |
| Replayability | A response may be incomplete, sensitive, or unsuitable for offline replay. | Not assessable without endpoint/scope | Medium to high | Capture a sanitized fixture, record revision/hash and location, then verify replay without network activity. |
| Operational Stability | Failures or repeated execution could affect the endpoint or produce misleading results. | Not assessable without endpoint/scope | High if out-of-scope activity occurs | Permit only the approved run window and single scoped test; stop on unexpected outcomes. |
| Provider Compatibility | The endpoint response or error behavior may not match the adapter's expected format. | Not assessable without endpoint/scope | Medium | Review the endpoint response contract and validate normalization only within the separately approved scope. |

The reviewer must replace the provisional ratings with endpoint-specific
likelihood and impact assessments, record residual risks, and approve
mitigations before approval. Until then, risk review is incomplete.

## 6. Live validation scope

Select only the activities explicitly approved for this endpoint and period.
An unchecked option is not authorized. The scope must also comply with the
current readiness record and the SearXNG Phase 5 Preparation Package.

### Potentially permitted when individually approved

- [ ] Health checks.
- [ ] Live transport validation.
- [ ] Search-result normalization validation.
- [ ] Replay fixture capture.

### Not authorized by this record unless separately approved

- [ ] Production collection.
- [ ] Automated investigations.
- [ ] Continuous operation.

Any production collection, automated investigation, or continuous operation
requires separate explicit approval and an applicable readiness decision.
Endpoint authorization alone does not permit these activities. Record the
approved query/test scope, date/time window, operator, and stop conditions:

| Scope field | Approved value |
|---|---|
| Permitted activity/activity options | `[None until approved]` |
| Query or test scope | `[Not approved]` |
| Date/time window | `[Not approved]` |
| Operator | `[Not assigned]` |
| Request/retry limits and stop conditions | `[Not approved]` |

## 7. Evidence requirements

### Required before endpoint approval

- Configuration summary with no credentials or secret values.
- Endpoint ownership confirmation.
- Reviewer and approver identity and approval record.
- Environment classification.
- Completed risk review and recorded mitigations.
- Selected validation scope, time period, operator, and stop conditions.

### Required after any separately authorized live validation

- Run Manifest.
- Transport outcome.
- Normalization results.
- Sanitized replay artifact and offline replay result.
- Reviewer Notes, including deviations and unresolved blockers.
- Updated readiness and certification decision records, without implying
  broader validation than was performed.

### Storage, retention, and sanitization

**Storage Location:** `[Access-controlled location to be approved before use]`

**Retention:** `[Reviewer/owner to record the applicable retention period and
handling requirements before approval. Preserve evidence through review and
the approved retention period.]`

**Sanitization:** Never store credentials, tokens, secrets, passwords, private
keys, cookies, or secret-bearing headers. Redact sensitive endpoint details
from repository-bound artifacts. Restrict exact endpoint details to the
approved controlled record. Sanitize captured responses and logs before
sharing or attaching them.

## 8. Approval decision

Select exactly one status and complete the associated decision fields.
**Pending** is the initial status. Only a named approver may set **Approved**,
and only after all required approval items are complete.

**Status:** Pending

| Decision field | Value |
|---|---|
| Approval Date | Not approved |
| Approver | Not assigned |
| Expiration Date (optional) | Not set |
| Decision Rationale | Nominated only; not yet deployed, reviewed, validated, or approved. Endpoint-specific details and required approvals are missing. |
| Approved Scope and Conditions | None |
| Approval Evidence Reference | None |

An approval applies only to the endpoint identity, scope, operator, and period
recorded in this form. Any change requires review and, where applicable, a
new or revised authorization record. Approval does not remove a NO-GO
readiness decision or itself authorize a live request.

## 9. Revocation

The approver or designated reviewer must revoke or suspend this authorization
if any of the following occurs:

- Provider incompatibility or a material unexpected response is identified.
- A security, privacy, confidentiality, or credential-handling concern
  arises.
- Endpoint ownership, host, environment, authentication, or TLS configuration
  changes.
- The endpoint or its environment is shut down or no longer approved.
- Validation review fails or identifies an unresolved integrity, provenance,
  replay, or operational issue.
- The approved scope, operator, or time period is exceeded or becomes invalid.
- The authorization expires or is withdrawn by the owner or approver.

On revocation, stop the authorized activity, disable the live-test
configuration, preserve required evidence, record the reason and time, and
notify the reviewer and endpoint owner. Do not resume until a new approval is
recorded.

## 10. Linked certification artifacts

Use these artifacts together; this authorization record does not replace
their requirements:

- `LIVE_PROVIDER_INTEGRATION_CHECKLIST.md`
- `PROVIDER_CERTIFICATION_REPORT_TEMPLATE.md`
- `SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`
- `SEARXNG_PHASE5_PREPARATION_PACKAGE.md`
- `PHASE5_READINESS_REVIEW.md`

The readiness review currently records **NO-GO**. Endpoint authorization is
one prerequisite only; all readiness prerequisites must be reconsidered
before live validation. Phase 5 remains Traceability & Provenance
Certification, the Live Validation Gate remains separate, and Phase 11 is the
final certification decision. This record leaves SearXNG at **Candidate**.
