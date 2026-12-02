# SearXNG Deployment Procedure

## 1. Purpose

Provide a repeatable, gated procedure for deploying the **SearXNG Self-Hosted
Validation Instance** in an isolated non-production environment.

This procedure is for planning and future use only. It does **not** grant
endpoint authorization, satisfy certification requirements, or approve
production use. It does not assign a hostname, IP address, or URL.

**Current state:** SearXNG is **Candidate**; readiness is **NO-GO**; endpoint
authorization is **Pending**; no endpoint exists and no deployment has
occurred. Do not execute the deployment steps until all required approvals and
the readiness gate permit them.

## 2. Pre-deployment checklist

Complete and attach evidence for each item before provisioning or installing
the service. `OPEN` means the item is not yet demonstrated; any open required
item blocks deployment.

| Requirement | Status | Evidence / notes |
|---|---|---|
| Candidate status confirmed | PASS | SearXNG certification report records Candidate. Reconfirm before deployment. |
| Deployment plan approved | OPEN | `SEARXNG_VALIDATION_DEPLOYMENT_PLAN.md` exists; approval is not recorded. |
| Endpoint authorization record exists | PASS | `ENDPOINT_AUTHORIZATION_RECORD.md` exists; nomination is Pending, not approval. |
| Readiness review exists | PASS | `PHASE5_READINESS_REVIEW.md` exists; decision is NO-GO. |
| Reviewer assigned | OPEN | No reviewer is assigned. |
| Installation source/version/digest reviewed and pinned | OPEN | Record the selected source, version, digest, and reviewer approval before installation. |
| Host owner and non-production environment confirmed | OPEN | The owner role is nominated, but deployment location and host are unknown. |
| Host resources and isolation approved | OPEN | Use the approved deployment plan baseline; host not provisioned. |
| Network policy reviewed and approved | OPEN | No endpoint, host, IP, hostname, or URL is assigned. Do not configure or test network access. |
| TLS design and certificate ownership approved | OPEN | TLS configuration is UNKNOWN; no certificate has been issued or installed. |
| Authentication design approved | OPEN | Authentication requirements and method are UNKNOWN. No credentials have been created. |
| Evidence location and retention assigned | OPEN | No evidence location or retention period is recorded. |
| Risk review completed | OPEN | Endpoint-specific risks and mitigations require reviewer assessment. |
| Installation and shutdown owners assigned | OPEN | No deployment operator or operations owner is assigned. |
| Readiness decision permits deployment | OPEN | Current status is NO-GO. A future review must explicitly update the operational decision before deployment. |

This checklist is not itself an authorization. The current result is
**NO-GO**.

## 3. Deployment profile and values to resolve

The procedure assumes the preferred plan of one isolated non-production
virtual machine or equivalent host running a pinned SearXNG container behind
an approved TLS-terminating reverse proxy. An existing managed container
platform may be substituted only after equivalent isolation, ingress/egress,
resource, TLS, authentication, and evidence controls are reviewed.

| Parameter | Current value |
|---|---|
| Deployment target | Not assigned |
| Deployment location | UNKNOWN |
| Hostname | Not assigned |
| IP address | Not assigned |
| Endpoint URL | Not assigned |
| SearXNG image/version/digest | Not selected |
| CPU / memory / storage | Planning baseline only: 2 vCPU / 4 GiB / 20 GiB; approval and capacity review pending |
| TLS certificate and trust source | Not selected |
| Authentication method | UNKNOWN |
| Evidence location | Not assigned |

Do not fill unknown network or authentication values by inference. Resolve
them through the endpoint owner and recorded approval process. Do not put
secrets in this procedure, source control, container images, or ordinary
deployment logs.

## 4. Deployment steps

These are future steps, not commands to run now. Each stage is gated by the
pre-deployment checklist and the approved scope.

### Step 0 — Confirm the authorization gate

1. Reconfirm SearXNG is Candidate and read the current Phase 5 readiness
   decision.
2. Confirm the deployment plan and deployment scope have reviewer approval.
3. Confirm the endpoint authorization record is **Approved** for this
   deployment and scope; a nomination or Pending record is insufficient.
4. Confirm the readiness decision is no longer NO-GO for the specific
   deployment activity and that reviewer, operator, date, and evidence
   location are recorded.
5. If any requirement is missing, stop. Do not provision a host, configure
   network access, install software, or issue a request.

### Step 1 — Approve the target and installation artifacts

1. Select the isolated non-production host or approved existing platform.
2. Record ownership, environment classification, resource allocation, and
   administrative access path.
3. Select and review a SearXNG image/source; pin its version and immutable
   digest. Record provenance and vulnerability-review evidence.
4. Review the enabled search engines and disable unneeded engines and
   features. Identify any required supporting services and justify them.
5. Approve the deployment manifest and rollback owner before provisioning.

### Step 2 — Provision and harden the host

1. Provision only the reviewed target under the approved change process.
2. Apply supported OS updates, time synchronization, least-privilege
   administration, and host firewall defaults.
3. Install the approved container runtime and configure it for non-root or
   rootless execution where supported.
4. Apply CPU, memory, storage, and log-rotation limits.
5. Record the deployed host role and configuration in controlled evidence.
   Do not add hostnames or IP addresses to this procedure.

### Step 3 — Apply network, TLS, and authentication controls

1. Apply the approved private ingress policy: allow only the approved
   validation runner and named administrators; deny other inbound traffic.
2. Apply reviewed egress controls for required DNS and selected search-engine
   traffic. Prefer the approved controlled egress mechanism.
3. Configure the reverse proxy or platform ingress with the reviewed TLS
   policy, trusted certificate chain, peer identity validation, renewal
   owner, and expiry monitoring.
4. Keep backend service traffic private; do not disable TLS verification or
   expose an unencrypted listener across a trust boundary.
5. Configure the approved authentication method using the approved
   secret-management path. Keep secret values outside repository files,
   images, evidence, and logs.
6. Record sanitized policy evidence and have the reviewer verify it before
   starting the service.

### Step 4 — Configure and install SearXNG

1. Create the deployment configuration from the reviewed manifest and pinned
   image. Store environment-specific values in the approved configuration or
   secret-management system.
2. Configure only the reviewed engines, service limits, timeouts, logging, and
   retention.
3. Bind the service only to its private backend network and approved ingress.
4. Keep live-test enablement disabled. Deployment does not authorize a live
   provider test.
5. Install/start the service only after the reviewer records approval of the
   deployment configuration and controls.

### Step 5 — Perform deployment verification

1. Verify the container/platform is running the approved image version and
   digest, and that resource limits are applied.
2. Verify host, ingress, egress, TLS, and authentication controls against the
   approved design using only the explicitly authorized verification scope.
3. Verify service health only if that check is explicitly included in the
   approved endpoint scope. Do not perform a search or other live request
   unless separately authorized.
4. Stop and escalate if a check fails, unexpected egress occurs, the
   endpoint identity differs from the authorization record, or any secret is
   exposed.
5. Record results; do not characterize deployment verification as
   certification or operational validation.

### Step 6 — Capture evidence and close out

1. Capture the deployment manifest, ownership/environment record, redacted
   configuration summary, network controls, TLS/authentication evidence,
   operational evidence, and risk/approval records.
2. Store evidence at the approved location with access and retention controls.
3. Update `ENDPOINT_AUTHORIZATION_RECORD.md` with the actual deployment
   details only after owner confirmation; keep its decision Pending until
   formally approved.
4. Update the readiness review with evidence and remaining blockers. Keep
   readiness at NO-GO until its reviewer explicitly changes it.
5. Record final service state and assigned shutdown/maintenance owner. No
   live search or certification promotion is implied by successful
   installation.

## 5. Post-deployment evidence

The deployment owner must provide:

- Deployment method, reviewed manifest, SearXNG version/image digest, runtime
  version, and resource limits.
- Endpoint owner, non-production environment classification, deployment
  owner, and operations contact.
- Redacted engine/configuration summary, timeout, TLS policy, and
  authentication method (no secret values).
- Ingress/egress policy summary and access-path owner, without inventing or
  publishing unapproved addresses.
- Sanitized TLS certificate/peer-validation evidence, certificate owner, and
  renewal/expiry process.
- Sanitized authentication-boundary evidence.
- Service start/stop, health, resource/log monitoring, retention, and
  shutdown-owner records.
- Completed risk review, endpoint-owner confirmation, reviewer/approver
  records, approval scope, conditions, and expiry where applicable.
- Updated endpoint authorization and readiness records.

Deployment evidence proves only that the approved instance and controls were
deployed and reviewed. It does not prove live search success, traceability,
provenance, replayability, projection correctness, operational readiness, or
certification.

## 6. Failure, rollback, and shutdown

Stop deployment or verification and notify the reviewer/owner if the approved
image, target, network policy, TLS identity, authentication method, or scope
does not match the record; if a security concern arises; or if evidence
indicates unexpected activity.

Rollback or shutdown must follow the approved host/platform procedure:

1. Stop the service and any test-owned process.
2. Disable live-test configuration and revoke or remove temporary access using
   the approved change process.
3. Preserve required evidence and logs, sanitizing them before sharing.
4. Remove temporary resources only after retention and reviewer requirements
   are satisfied.
5. Record the final state, reason, time, and responsible operator.

Do not delete or alter repository evidence to make a failed deployment appear
successful. Any authorization must be suspended or revoked if its conditions
are no longer met.

## 7. Completion and authorization boundary

Deployment is complete only when the reviewed instance and controls match the
approved manifest and required deployment evidence is captured. Completion
does not change SearXNG's **Candidate** status, satisfy certification phases,
or approve production use.

Any subsequent live SearXNG request requires a separately approved endpoint,
an applicable GO readiness decision, and the scoped procedure in
`SEARXNG_PHASE5_PREPARATION_PACKAGE.md`. Phase 5 Traceability & Provenance and
the separate Live Validation Gate must be evaluated using their own evidence.

**Current decision remains NO-GO. This procedure is a draft for planning only:
do not deploy, assign a hostname/IP/URL, authorize the endpoint, perform
network activity, or advance certification.**
