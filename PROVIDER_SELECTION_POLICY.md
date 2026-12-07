# Provider Selection Policy

## 1. Overview

This policy describes how eligible providers may be selected for investigation requests under different optimization goals. Selection is constrained by provider availability, certification status, authorization, and the active routing policy. It is an architecture and governance specification, not runtime configuration or an authorization to execute requests.

All strategies must preserve determinism, provider-level provenance, and auditable decision rationale.

## 2. Cost Optimized Mode

Cost Optimized Mode selects the eligible provider with the lowest applicable cost under a documented and versioned cost model. The cost basis, currency or unit, observation time, and tie-breaking rule must be recorded. Cost cannot override authorization, certification constraints, required capability, or minimum reliability controls.

If comparable cost information is unavailable, the policy must use a documented deterministic fallback or report that selection cannot be made. It must not invent or infer a cost.

## 3. Reliability Optimized Mode

Reliability Optimized Mode selects an eligible provider using a documented confidence/reliability measure. Define the measure, evidence source, validity period, and deterministic tie-breaking rule in policy configuration. Health state can be considered but must not be confused with certification or evidence quality.

If reliability inputs are missing, stale, or incomparable, record that limitation and apply the documented fallback or decline selection. Never represent an unknown score as the highest-confidence choice.

## 4. Coverage Optimized Mode

Coverage Optimized Mode uses multiple eligible providers when broader result coverage is required and permitted. The policy must define the provider set or deterministic selection rule, query-volume limits, partial-failure handling, and how results are passed to fusion. Each provider's result and failure remains separately attributable.

Coverage optimization does not imply that additional results are correct, independent, or corroborating.

## 5. Verification Mode

Verification Mode requires corroboration from multiple eligible providers according to a documented rule. The rule must specify what constitutes corroboration, how conflicts and missing results are treated, and how independence limitations are recorded. Provider agreement must not erase individual provenance or be reported as stronger verification than the evidence supports.

If the required corroboration cannot be obtained, record the outcome as uncorroborated or incomplete rather than treating it as verified.

## 6. Fallback Mode

Fallback Mode permits transition to an eligible secondary provider when a documented failure condition occurs for the selected primary provider. Define bounded retries, timeout behavior, triggering failure categories, secondary ordering, and the point at which the request is reported as failed or partial.

Record the primary attempt and its failure, the transition rationale, the selected fallback, and each outcome. Fallback must not silently broaden scope, change the requested operation, or bypass certification and authorization requirements.

## 7. Certification Awareness

Certified providers are preferred over Candidate providers when other requirements are comparable and policy permits selection. Certification does not automatically make a provider suitable for every operation; capability, health, authorization, and the investigation's routing constraints still apply.

Candidate providers must not be selected by default as preferred providers. A Candidate provider may be considered only under an explicit, documented, authorized override that identifies the purpose, scope, safeguards, and applicable approval. No such override or approval is granted here.

SearXNG remains Candidate. This policy does not authorize its live use or change its status.

## 8. Governance Rules

- Provider selection decisions must be auditable, including policy/version, inputs, eligible and excluded providers, rationale, and outcome.
- Apply deterministic ordering and tie-breaking rules; record the exact input state used.
- Preserve provider identity and provenance through routing and downstream fusion.
- Configuration overrides must be explicit, scoped, time-bounded where appropriate, and attributable to an authorized decision.
- Optimization goals may not override authorization, certification gates, or evidence-integrity requirements.
- This policy makes no certification or readiness decisions and introduces no runtime behavior.
