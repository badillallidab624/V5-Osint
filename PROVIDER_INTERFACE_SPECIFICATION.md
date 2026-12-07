# Provider Interface Specification

## 1. Overview

All providers must conform to a common provider interface so investigations can use different data sources through consistent routing, normalization, auditing, and repository projection. A shared contract makes provider behavior comparable and replaceable while keeping provider-specific details isolated behind the interface.

This specification applies equally to SearXNG, DuckDuckGo, Brave, Tavily, Bing, and future providers. It defines behavioral expectations only; it does not prescribe implementation code, runtime architecture, or provider-specific configuration.

## 2. Design Goals

The canonical provider contract is intended to provide:

- **Abstraction:** Consumers use a consistent contract rather than provider-specific operations.
- **Portability:** Providers can be integrated across supported environments without changing the meaning of normalized outputs.
- **Deterministic behavior:** Processing, normalization, ordering, and error reporting follow repeatable documented rules.
- **Auditability:** Operations and outputs can be traced to requests, providers, and acquisition events.
- **Provider independence:** Provider-specific response details remain attributable and do not leak into or redefine shared semantics.

## 3. Core Provider Responsibilities

Each provider is responsible for:

- **Query execution:** Accept a valid request and perform the provider operation within the applicable authorization, scope, and resource limits.
- **Normalization:** Map provider responses to the shared normalized result requirements without fabricating or silently discarding material information.
- **Metadata preservation:** Preserve relevant source metadata and clearly distinguish provider-supplied values from derived values.
- **Provenance preservation:** Retain source provider identity and the acquisition lineage needed to trace results through ingestion and projection.
- **Audit support:** Expose or record identifiers, timestamps, outcomes, and error context needed to reconstruct provider operations.
- **Health reporting:** Report provider availability and relevant health state without conflating operational health with certification status.

## 4. Canonical Operations

The following operation names describe required capabilities, not implementation signatures.

### `search()`

- **Purpose:** Execute a requested provider query within the authorized scope.
- **Inputs:** A query identifier, query content or approved query representation, operation scope, and applicable request controls such as timeout and result limits.
- **Outputs:** The provider response or a clearly identified partial/failed outcome, with provider identity, operation context, timing, and source metadata available for normalization and audit.
- **Expected behavior:** Respect scope and limits; distinguish an empty successful result from a failure; retain enough source context to support normalization and provenance; do not silently retry or broaden the query beyond the active policy.

### `normalize()`

- **Purpose:** Convert a provider response into records that satisfy the normalized result requirements.
- **Inputs:** Provider response, provider identity, query/operation context, acquisition time, and the applicable normalization rule or version.
- **Outputs:** Zero or more normalized records, plus explicit parsing/normalization status and any warnings or errors.
- **Expected behavior:** Apply documented, repeatable mappings; preserve source and provenance fields; do not fabricate missing values; retain a link to the original response or its durable reference; identify partial or malformed input rather than silently accepting it.

### `health_check()`

- **Purpose:** Report whether the provider is operationally usable for a relevant operation.
- **Inputs:** The operation context, if health is operation-specific, and the time of observation.
- **Outputs:** A health state of healthy, degraded, unavailable, or unknown, together with observation time and an attributable reason or source where available.
- **Expected behavior:** Report an observation rather than a certification judgment. Stale or missing health information must not be represented as healthy.

### `provider_metadata()`

- **Purpose:** Describe provider identity and declared capabilities and metadata needed by routing and audit functions.
- **Inputs:** The metadata request context, if applicable.
- **Outputs:** Stable provider identifier, display name, declared capabilities, contract/normalization version, and other documented descriptive metadata.
- **Expected behavior:** Distinguish stable identity from changeable descriptive metadata; identify version or effective time for mutable metadata; do not claim capabilities that have not been declared and reviewed.

## 5. Normalized Result Requirements

Each normalized result must include, or explicitly mark unavailable where source evidence does not provide a value:

- **title**;
- **url**;
- **snippet**;
- **provider identity**;
- **acquisition timestamp**;
- **query identifier**; and
- **provenance metadata** linking the result to its provider response and acquisition context.

Missing values must not be invented. The record must preserve the distinction between absent, empty, unavailable, and malformed values when material. Provider-specific fields may be retained as additional metadata, provided their source and meaning remain clear and they do not conflict with canonical fields.

## 6. Determinism Requirements

- Identical operation inputs, provider version, normalization rules, and configuration should produce identical processing behavior and normalized ordering, except where external provider responses themselves vary.
- Nondeterministic provider responses and relevant external variation must be recorded with acquisition context; the provider must not imply that changing external results are deterministic.
- Normalized records must use a documented deterministic ordering and deterministic tie-breaking rules. Ordering must not rely on incidental execution timing or an unspecified collection order.
- Rule/version changes that can affect normalization, ordering, or output must be identifiable in audit evidence.

## 7. Error Handling Requirements

Provider operations must distinguish at least the following conditions:

- **Timeout:** Record the operation attempt, timeout condition, and whether any partial result was received.
- **Malformed response:** Identify parsing or schema failure; do not represent malformed content as a successful normalized result.
- **Unavailable provider:** Report unavailability and its observation/attempt context; do not conflate it with an empty result.
- **Partial results:** Mark the result as partial and preserve the successful portion and failed/incomplete context without implying completeness.

Errors should include safe, useful diagnostic context while respecting applicable data-handling requirements. Retries and failover are governed by routing policy and must not be silently performed by normalization.

## 8. Audit Requirements

Provider operations and resulting records must support traceability using:

- query identifiers;
- stable provider identifiers;
- operation and acquisition timestamps, with their meanings identified; and
- linkage to the routing decision and attempt that invoked the provider.

Audit linkage must continue through normalization, repository persistence, fusion where applicable, and report projection. Failed, partial, and empty successful outcomes must remain distinguishable. Audit history must be retained according to the applicable evidence-retention policy.

## 9. Governance Rules

- Implementations must comply with this contract before they are considered conformant.
- Certification requires evidence of conformance to applicable interface and certification requirements.
- Any deviation must be documented, justified, versioned, and reviewed; undocumented deviations are non-conformant.
- Conformance does not itself grant certification, endpoint authorization, or permission to perform live validation.
- This specification makes no provider certification or readiness decision. SearXNG remains Candidate unless changed through a separate documented governance decision.
