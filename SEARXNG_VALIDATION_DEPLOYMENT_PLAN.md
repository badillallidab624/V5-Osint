# SearXNG Validation Deployment Plan

## Status and scope

This is a proposed minimum architecture for the **SearXNG Self-Hosted
Validation Instance**. It is a plan only: nothing has been deployed, no
hostname or IP address is assigned, and no live request is authorized.
SearXNG remains **Candidate** and the current readiness decision remains
**NO-GO**.

The design is for a small, isolated, non-production validation service. It is
not a production architecture or certification decision. Deployment requires
separate owner, endpoint, security, and readiness approvals.

## Deployment options

### Preferred minimum: single isolated VM with containers

- Use one dedicated non-production VM or existing isolated validation host.
- Run a pinned SearXNG container image under a non-root or rootless container
  runtime where supported.
- Put a TLS-terminating reverse proxy in front of SearXNG. Bind the backend
  service only to a private container/host network.
- Keep configuration and any required state on controlled persistent storage;
  keep logs and evidence separate and access-controlled.
- Add a cache/limiter service only if the selected SearXNG configuration
  requires it. Document any additional dependency and its security boundary.
- Do not add a database, orchestration platform, or public-facing ingress
  unless a reviewed requirement demonstrates it is necessary.

This is the preferred option for a low-volume validation instance because it
keeps the component count small while allowing the service version,
configuration, and resource limits to be recorded.

### Alternative: existing managed container platform

Use an already operated non-production container platform only if it can
provide an isolated namespace, controlled ingress/egress, secret management,
resource limits, TLS, and auditable deployment evidence. Do not provision a
new cluster solely for this validation instance.

### Not preferred: bare-metal or public exposure

Bare-metal installation increases host-management work without a validation
need. Direct public exposure is not part of this plan. Either requires a
separate architecture and risk review before consideration.

## Minimum hardware and host requirements

Planning baseline for one low-volume validation instance:

| Resource | Minimum planning target | Notes |
|---|---:|---|
| CPU | 2 vCPU | Suitable only for a small, serial validation workload. |
| Memory | 4 GiB RAM | Includes the service and a small operating-system/runtime margin; reassess if dependencies are added. |
| Storage | 20 GiB persistent disk | Store pinned configuration, necessary state, and bounded logs; evidence may use a separate controlled location. |
| Host | One isolated non-production VM or equivalent | Supported OS/container runtime, security updates, time synchronization, and restricted administrative access. |

These are initial planning targets, not measured capacity guarantees. Review
them against the chosen SearXNG version, enabled engines, dependencies, and
expected request scope before deployment. Apply CPU/memory limits, disk usage
monitoring, log rotation, and a documented cleanup/retention policy.

## Network requirements

- Keep the service private; do not expose it directly to the public internet.
- Permit inbound access only from the approved validation runner and, if
  required, named administrators through the approved access path.
- Deny other inbound traffic by default.
- Allow outbound DNS and search-engine traffic only through reviewed,
  controlled egress. Prefer an egress proxy or equivalent policy enforcement;
  review the selected engine list and destination requirements before
  enabling it.
- Restrict administrative access to the host and container runtime.
- Keep backend service traffic on a private host/container network; do not
  expose an unencrypted backend listener outside that boundary.
- Log connection and service-health metadata as approved, while minimizing
  query and response content in operational logs.
- Document network rules by purpose and owner. This plan intentionally assigns
  no hostname, IP address, port value, or endpoint URL.

The network rules must be approved before deployment. This plan does not
perform DNS lookup, reachability checks, or any other network activity.

## TLS requirements

- Terminate TLS at the approved reverse proxy or platform ingress.
- Require TLS 1.2 or newer; prefer TLS 1.3 when supported by the client and
  platform.
- Use a certificate issued by a trust authority available to the validation
  runner. Validate the certificate chain and peer identity; do not disable
  certificate verification.
- Redirect cleartext HTTP to HTTPS at the ingress, or disable cleartext
  ingress if redirection is not supported.
- Keep the backend listener private and use TLS there as well if it crosses a
  host or trust boundary.
- Define certificate ownership, renewal, expiry monitoring, and revocation
  handling before deployment.
- Record TLS policy and sanitized verification evidence after deployment.
  Do not generate or assign certificate names in this plan.

## Authentication options

Select and document an authentication approach based on the endpoint owner,
validation runner, and environment:

1. **Mutual TLS for service-to-service access:** preferred when supported by
   the ingress and runner; identities and private keys must be managed outside
   repository files.
2. **Organization SSO/OIDC at the reverse proxy:** suitable for human access
   where an approved identity provider is available.
3. **HTTP Basic authentication over verified TLS:** fallback only when
   stronger approved options are unavailable; use a managed secret store and
   rotate credentials. Never place credentials in the endpoint URL, this
   repository, fixtures, or logs.
4. **Network access controls:** use as an additional boundary, not as the sole
   substitute for authentication where the service is otherwise reachable.

Authentication may be omitted only if the security reviewer approves the
private-network boundary and documents why unauthenticated access is
acceptable for the specific validation scope. Record the selected method and
its owner, not its secret values. The actual authentication method remains
unselected until reviewed.

## Deployment configuration and operations

- Pin the SearXNG image to a reviewed version and immutable digest.
- Review the enabled search engines and disable unnecessary engines and
  features.
- Set explicit service timeouts, resource limits, request scope, and stop
  conditions appropriate to the approved validation plan.
- Keep endpoint configuration and secrets out of committed files. Provide
  environment-specific values only through an approved local configuration or
  secret-management mechanism.
- Keep the live-test switch disabled by default. Deployment alone does not
  authorize a live test.
- Restrict administrative access, update the host and container runtime, and
  document backup, update, and shutdown ownership.
- Define logging, retention, access, and incident-response expectations before
  service use.

## Evidence required after deployment

Collect and review the following before requesting endpoint authorization or
changing readiness status:

| Evidence | Required contents |
|---|---|
| Deployment manifest | Component diagram or description, deployment method, SearXNG version and image digest, runtime version, and resource limits. |
| Ownership and environment record | Accountable endpoint owner, non-production environment classification, deployment owner, and operational contact. |
| Configuration summary | Redacted engine/configuration summary, timeout and TLS policy, and authentication method. No credentials or secret values. |
| Network controls | Reviewed ingress/egress policy summary, access-path owner, and confirmation that no public exposure was introduced. Do not include unapproved addresses. |
| TLS evidence | Sanitized certificate-chain/peer-validation result, protocol policy, certificate owner, and renewal/expiry process. |
| Authentication evidence | Approved auth design and sanitized test of the access boundary; do not collect or store secret material. |
| Operational evidence | Service start/stop procedure, health behavior, resource/log monitoring, retention, and shutdown owner. |
| Risk and approval records | Completed risk review, owner confirmation, reviewer/approver identities, approval scope, and any conditions or expiry. |
| Endpoint authorization record | `ENDPOINT_AUTHORIZATION_RECORD.md` completed with endpoint identity and decision. The decision must remain Pending until formally reviewed; this plan grants no approval. |

Deployment evidence demonstrates only that the planned service and controls
were provisioned and reviewed. It does not by itself establish live transport
success, traceability, provenance, projection correctness, replayability, or
operational validation. Any subsequent live request requires a separately
approved endpoint, a GO readiness decision, and the scoped procedure in
`SEARXNG_PHASE5_PREPARATION_PACKAGE.md`.

## Acceptance and non-authorization

Before deployment is proposed for approval, reviewers should confirm that the
selected option meets the isolation, resource, network, TLS, authentication,
ownership, and evidence requirements above. Record deviations and obtain
approval for them before proceeding.

**No deployment is performed or approved by this plan.** No hostname, IP
address, endpoint URL, or credentials are provided. SearXNG remains
**Candidate**, readiness remains **NO-GO**, and no live validation or
certification advancement is authorized.
