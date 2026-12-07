# Result Fusion Specification

## 1. Overview

Result fusion defines how outputs from one or more providers are accepted, normalized, compared, and represented together while preserving the original evidence and its lineage. Fusion is a logical architecture specification; it does not prescribe a particular implementation or authorize live provider use.

## 2. Fusion Objectives

Fusion should provide:

- **Deduplication:** Identify likely duplicate records without discarding meaningful distinctions.
- **Provenance preservation:** Keep every record and evidence item attributable to its source provider and acquisition context.
- **Auditability:** Make intake, matching, merge, conflict, and projection decisions reconstructable.
- **Repository consistency:** Ensure reports and projections accurately reflect the repository state and preserve the relationship between source evidence and derived records.

## 3. Result Intake

Fusion may accept provider outputs and normalized records from individual provider executions. For each intake, retain:

- provider identity and execution reference;
- original provider output or a durable reference to it, subject to retention policy;
- normalized record and normalization/schema version;
- acquisition information and timestamps;
- identifiers and metadata supplied by the provider; and
- validation or parsing status, including malformed or partial outcomes.

Intake must not overwrite the source response with a normalized representation. A normalized record is derived data and must remain linkable to its source.

## 4. Deduplication Strategy

Deduplication identifies candidate equivalence; it must not destroy source records or provenance.

- **URL matching:** Compare recorded URLs using an explicitly versioned matching rule. Preserve the observed value even when an equivalent match is found.
- **Canonical URL matching:** Where a documented canonicalization rule is used, retain both the observed and canonical forms and the rule/version applied. Canonicalization must not silently remove distinctions that may be material.
- **Duplicate detection:** A match may be exact, canonicalized, or heuristic. Record the basis and confidence/category of the match. Ambiguous matches remain separate or are flagged for review rather than irreversibly merged.

Deduplication rules must be deterministic for the same records, rule version, and inputs. Matching must not be based on provider order alone.

## 5. Provenance Retention

Preserve, for every source contribution:

- source provider;
- acquisition information, including request/attempt reference and relevant operation context;
- acquisition and observation timestamps, with their semantics identified; and
- evidence-chain metadata linking the source output, normalized record, repository record, and report projection.

If multiple providers contribute to a fused view, retain a separate provenance entry for each. A fused representation must never imply that one provider supplied another provider's evidence.

## 6. Evidence Merging

When duplicate or related evidence is combined:

1. Retain the original provider-specific evidence and its provenance as distinct contributions.
2. Create a combined view only as a derived representation, with a durable link to every contributing source record.
3. Preserve conflicting field values and identify the source of each value; do not silently select one value as authoritative.
4. Apply only documented, versioned merge rules. Rules must be deterministic for identical inputs.
5. Record whether the relationship is an exact duplicate, canonical match, likely duplicate, or unresolved conflict.
6. If safe and faithful combination is not possible, keep records separate and flag the relationship for review.

Merging must not fabricate evidence, erase uncertainty, or convert corroboration into a claim of independent verification without supporting provenance.

## 7. Repository Projection Requirements

Repository records are the source of truth for report projection. Report outputs and derived counts must remain consistent with repository state under the same projection rules and version. Every projected finding must be traceable to repository records and, through them, to source evidence. Projection changes must be auditable and deterministic for identical repository state and projection version.

A projection must not hide ingestion failures, partial provider failures, or unresolved fusion conflicts. Reconciliation should identify mismatches rather than silently adjust counts or records.

## 8. Failure Scenarios

- **Conflicting results:** Preserve each provider's value and provenance; mark the conflict and apply no undocumented precedence rule.
- **Partial provider failures:** Retain successful contributions and record failed or incomplete attempts. Label the fused result as partial where applicable.
- **Duplicate collisions:** If a match could combine distinct evidence incorrectly, retain separate records and flag for review. Keep the matching rationale and rule version.

Any intake, normalization, or persistence failure must be distinguishable from a provider returning no results.

## 9. Governance Rules

- No fused record may lose provenance data.
- Fusion and deduplication rules must be documented, versioned, and auditable.
- Derived combined views must remain distinguishable from original evidence.
- Conflicts and partial results must not be concealed.
- No fusion outcome changes provider certification, readiness, or status. SearXNG remains Candidate; this document makes no certification decision.
