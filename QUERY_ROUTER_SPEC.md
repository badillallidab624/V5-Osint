# Query Router Specification

## 1. Overview

The query router is the policy and coordination layer that selects one or more providers for an investigation request, dispatches requests according to an approved routing mode, and returns outcomes with enough context to audit the decision. It operates against the provider abstraction and does not define provider-specific implementation details.

This specification describes intended architecture and governance. It does not authorize live provider use, establish endpoint configuration, or introduce runtime behavior.

## 2. Design Goals

The query router should support:

- **Provider abstraction:** Route through a common provider contract without coupling routing policy to provider internals.
- **Fault tolerance:** Handle unavailable providers and individual request failures without losing successful results or audit context.
- **Deterministic behavior:** Given the same request, policy, configuration, and recorded provider state, apply the same selection and ordering rules. Any nondeterministic external outcomes must be recorded rather than concealed.
- **Auditability:** Preserve the inputs, policy, selection rationale, execution outcomes, and timestamps needed to reconstruct each routing decision.
- **Scalability:** Permit additional providers and routing modes without changing the meaning of existing policies.

## 3. Routing Modes

### Single Provider

Execute a request using one explicitly selected and permitted provider. Record why it was selected. Do not silently substitute another provider.

### Preferred Provider

Use the configured primary provider when it is eligible under the active policy and governance controls. If it is not eligible, follow the configured failure behavior; do not infer an automatic replacement.

### Failover Provider

Attempt an eligible secondary provider only after the primary provider meets a defined failure condition. Record the primary failure, transition condition, secondary selection, and outcome. Failover must obey certification and authorization policy.

### Fan-Out Mode

Dispatch the same request to multiple eligible providers. Keep each provider's outcome distinguishable through intake and fusion. Partial success does not erase failed-provider records.

### Verification Mode

Use multiple eligible providers to seek independent corroboration. Record which results agree, conflict, or remain uncorroborated. Agreement is not itself proof of correctness, and provenance must remain attributable to each provider.

## 4. Selection Inputs

Selection decisions may consider:

- provider health;
- provider certification status;
- provider availability for the requested operation;
- the active routing policy and permitted mode; and
- configuration preferences, including explicitly configured order or exclusions.

The router must validate that inputs are available and current enough for the decision. Missing or ambiguous inputs must be handled according to a documented conservative policy, not silently guessed. Certification status and authorization constraints take precedence over convenience preferences.

## 5. Timeout Handling

Policies must define a request timeout appropriate to the operation, a bounded retry policy, and the condition for a failover transition. Retries must be bounded and auditable; a retry must not be treated as a new independent investigation result. Failover may occur only when the configured condition is met and the secondary provider is eligible.

Record the applicable timeout and retry policy, attempt count, elapsed time where available, and whether a failover transition occurred. Do not allow retries or fan-out to exceed configured query-volume limits.

## 6. Health Evaluation

Health states are operational inputs and do not imply certification:

- **Healthy:** The provider is available for the relevant operation and has no current health signal that prevents use.
- **Degraded:** The provider may respond, but a recorded condition indicates reduced reliability, performance, or capability. Policy determines whether it may be selected.
- **Unavailable:** The provider cannot be used for the operation, is explicitly disabled, or has failed a required availability check.

Health observations should have a source and observation time. Stale or unknown health information must not be represented as healthy.

## 7. Failure Handling

- **Provider failure:** Record the provider, operation, failure category, and outcome; preserve results from other providers when policy allows.
- **Malformed response:** Mark that provider attempt unsuccessful for the affected response, retain safe diagnostic context, and do not pass malformed data as normalized evidence.
- **Timeout:** Record the timeout and attempt state. Apply only the configured bounded retry or failover behavior.
- **Unavailable provider:** Exclude it from execution, record the reason, and follow the selected mode's documented behavior. Do not silently change modes.

Failures must remain distinguishable from empty successful results. Partial completion must be reported as partial.

## 8. Audit Requirements

Every routing decision must be traceable. Record, at minimum:

- investigation or request reference;
- selected routing mode and policy version;
- selection inputs and their recorded state;
- eligible, selected, excluded, and attempted providers, with reasons;
- request and attempt timestamps;
- timeout, retry, and failover decisions;
- per-provider outcome, including failures and partial results; and
- references linking routed outputs to their provider provenance and subsequent repository/report projection.

Audit records must be append-preserving or otherwise retain a verifiable history of decision changes. Sensitive request data must be handled under the applicable data-handling policy.

## 9. Governance Rules

- Candidate providers must not automatically become preferred providers.
- A provider may be selected only when permitted by the active certification, authorization, and routing policies.
- No routing mode may discard provider identity, failure context, or evidence provenance.
- Policy/configuration changes must be versioned and attributable to an authorized decision.
- This specification makes no provider certification, readiness, or status decision. SearXNG remains Candidate; no live validation or promotion is authorized by this document.
