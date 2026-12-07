# Evidence Engine Interface Specification

## 1. Purpose

The Evidence Engine Interface defines the boundary between investigation systems and evidence collection systems. It allows the evidence engine to evolve independently from user interfaces, planners, orchestration layers, provider frameworks, reporting systems, and future agent implementations.

This interface defines the exchange of evidence and evidence-disposition information. It does not define collection methods, search providers, analysis strategies, or report-generation behavior.

## 2. Design Philosophy

The evidence engine follows an evidence-first model:

```text
Collect First
Validate Second
Analyze Third
Conclude Last
```

Collection and evaluation are separate concerns. Collection must preserve evidence even when its truth value is unknown. A failed or empty research attempt is not evidence that a claim is false, and must not be represented as such.

## 3. Architectural Position

```text
Frontend
├─ User Interface
├─ Planning Agents
├─ Orchestration
└─ Reporting
       │
       ▼
Evidence Engine Interface
       │
       ▼
Backend
├─ Collection
├─ Search and Fetch
├─ Extraction and Validation
├─ Evidence Repository
└─ Disposition Tracking
```

The interface exposes evidence, provenance, and disposition data. Consumers do not need to know the search provider, database type, fetch mechanism, collection method, or crawler implementation.

### 3.1 Investigation Context Package (`target_scope.txt`)

#### Purpose

The Evidence Engine supports an investigation-context package provided by the investigation system. The default investigator-facing representation is `target_scope.txt`. It communicates investigation context to the pipeline without changing evidence-collection semantics.

The context package provides guidance only. It does not assign truth values, alter evidence status, or authorize evidence removal.

#### Architectural Role

```text
User
 ↓
target_scope.txt
 ↓
Planner
 ↓
Research
 ↓
Evidence Repository
 ↓
Analysis
 ↓
Report
```

The context package is loaded before planning begins and remains available throughout the investigation lifecycle.

#### Design Principle

The context package answers:

```text
What are we trying to learn?
```

It does not determine what evidence is allowed to exist, what conclusions are permitted, or which claims must be rejected. Evidence disposition remains the responsibility of the evaluation process.

#### Required Characteristics

The context package must be human-readable, versionable, portable, investigation-specific, and preserved with audit records. It supplements but never replaces evidence records.

#### Recommended Structure

```text
INVESTIGATION_ID:
case-2026-001

OBJECTIVE:
Determine the nature of the relationship between
Organization A and Organization B.

KNOWN_FACTS:
- Fact A
- Fact B

KNOWN_ALIASES:
- Alias A
- Alias B

TIMEFRAME:
2020-2026

OPEN_QUESTIONS:
- Question 1
- Question 2

COLLECTION_GUIDANCE:
- Collect supporting evidence
- Collect contradicting evidence
- Record unresolved claims

ANALYSIS_NOTES:
- Preserve conflicts
- Preserve provenance
```

Additional sections may be added as needed. Implementations must preserve unrecognized sections rather than silently dropping investigator-provided context.

#### Optional Structured Representation

Systems may convert the text document internally into a structured object. The text document remains the canonical investigator-facing representation.

```json
{
  "investigation_id": "case-2026-001",
  "objective": "Determine the relationship between Organization A and Organization B.",
  "known_facts": [],
  "known_aliases": [],
  "open_questions": [],
  "collection_guidance": [],
  "analysis_notes": []
}
```

A structured representation must retain a link to the exact source document and its revision. Parsing or conversion must not silently discard information.

#### Collection Independence Requirement

Collection systems may use context to prioritize, search, correlate, and organize. They must not use it to delete or suppress evidence, alter evidence provenance, or assign disposition values.

Evidence discovered during collection must be retained whether it supports, contradicts, or does not address the stated objective. The context package guides investigation; the evidence repository records reality as discovered.

#### Audit Requirements

Preserve the original context package, investigation identifier, revision history, associated evidence records, and generated reports. Record which exact context revision was available to planning, collection, analysis, and report generation so the investigation can be reproduced during audit and review.

```text
target_scope.txt defines the mission.
Evidence defines reality.
Reality is not modified to fit the mission.
```

## 4. Core Objectives

The interface must support:

- complete evidence retention;
- source attribution and provenance preservation;
- evidence disposition and disposition history;
- auditability and investigation traceability;
- reproducibility and deterministic processing where possible; and
- backend independence.

## 5. Evidence Lifecycle

Evidence follows this lifecycle:

```text
Collected → Validated → Evaluated → Disposition Recorded
```

These stages describe processing, not permission to discard records. An item remains in the investigation record if validation fails, evaluation is incomplete, or later analysis determines that its claim is false. Validation results and dispositions must be recorded as attributable events rather than silently replacing or removing the evidence.

## 6. Evidence Record

Each evidence record must contain the following fields:

| Field | Requirement |
| --- | --- |
| `evidence_id` | Stable, repository-unique identifier; immutable after assignment. |
| `claim` | Textual factual assertion represented by the record; preserved even if later refuted. |
| `source` | Origin of the evidence, such as a URL, document, database, archive, provider result, or public record. |
| `source_type` | Category describing the source, such as `web`, `document`, `database`, or `public_record`. |
| `acquisition_timestamp` | Timestamp for acquisition, in RFC 3339 format with an explicit UTC offset. |
| `provenance` | Non-null provenance object preserving available source and acquisition lineage. |
| `status` | Current disposition: `TRUE`, `FALSE`, or `UNRESOLVED`. New evidence starts as `UNRESOLVED`. |

Example:

```json
{
  "evidence_id": "ev-001",
  "claim": "Example claim",
  "source": "https://example.org",
  "source_type": "web",
  "acquisition_timestamp": "2026-01-01T00:00:00Z",
  "provenance": {
    "source_url": "https://example.org",
    "collection_method": "search_result",
    "provider": "example-provider",
    "collection_timestamp": "2026-01-01T00:00:00Z"
  },
  "status": "UNRESOLVED"
}
```

Implementations may add fields, but must not omit required fields or change their meaning. Where provenance details are unavailable, represent that unavailability explicitly; do not fabricate values or omit the provenance object.

## 7. Provenance

Provenance must retain all available lineage information, including as applicable:

- observed source URL or document identifier;
- collection method;
- provider or originating system;
- collection timestamp and its meaning;
- operation, query, or request reference; and
- links to source artifacts and related evidence records.

Observed values and derived values must remain distinguishable. Normalization or canonicalization must not erase the originally observed source value. Provenance must remain attached throughout validation, evaluation, linking, and reporting.

## 8. Evidence Disposition

The only disposition values defined by this interface are:

- `TRUE` — the available basis sufficiently supports the claim;
- `FALSE` — the available basis sufficiently refutes the claim; and
- `UNRESOLVED` — available evidence is insufficient to determine the claim's status.

Every disposition assignment must include a basis and links to the relevant supporting, refuting, or conflicting evidence. An `UNRESOLVED` disposition is a valid outcome, not a missing value. A disposition is an evaluation of a claim, not a replacement for the underlying evidence.

### 8.1 Disposition History

Disposition changes must be append-only. Implementations must retain each prior value and record at least:

- the evidence or claim identifier;
- previous and new disposition (or an explicit initial assignment);
- the basis and evidence links for the decision;
- assignment timestamp; and
- the responsible actor or process identifier, when available.

The current `status` in an evidence record may be a repository projection of the latest disposition event. It must not be used to erase disposition history.

## 9. Evidence Preservation

The engine must preserve:

- confirmed claims;
- false or refuted claims;
- unknown and unresolved claims;
- failed research paths and collection failures; and
- conflicting evidence.

Evidence must not be removed merely because it is incorrect, duplicated, incomplete, or inconsistent with other evidence. If a record is superseded, retired, or found invalid, preserve it and append a documented event describing that outcome. Conflicts must remain visible and attributable to their sources.

## 10. Collection Modes

Collection systems may operate in either mode; both produce the same evidence record shape.

### Wide-Net Mode

Purpose: discovery, entity mapping, relationship exploration, and broad investigation.

Goal: maximize evidence acquisition while preserving source context and collection outcomes.

### Precision Mode

Purpose: claim verification, targeted research, and fact confirmation.

Goal: minimize unnecessary collection while maximizing verification quality.

The mode affects collection strategy only. It must not alter evidence or disposition semantics.

## 11. Evidence Evaluation

Collection and evaluation are separate stages. The collection layer records acquisition outcomes and must not assign truth values. The evaluation layer assigns `TRUE`, `FALSE`, or `UNRESOLVED` based on available evidence and records the basis, evidence links, and decision history. Validation outcomes describe integrity or conformance and must not be conflated with truth disposition.

## 12. Repository Requirements

The repository must support append-only evidence records, disposition history, provenance retention, investigation traceability, and reconstruction of historical investigation state.

The investigation context package and its revisions must be retained and linked to the investigation and relevant processing events. Context is not evidence and must remain distinguishable from evidence records and derived analysis.

## 13. Audit Requirements

At minimum, the following actions must be auditable:

- evidence collected, including failed or partial acquisition outcomes;
- evidence linked to another record;
- validation or evaluation recorded;
- disposition assigned or changed;
- evidence refuted, superseded, or retired; and
- attempted modifications that are rejected, where the implementation supports recording them.

Audit records must be retained independently of reporting outputs. Historical state must be reconstructible from retained records and events; a report is not the audit source of truth.

## 14. Interface Contract

The frontend and other consumers exchange evidence objects and disposition information through this interface. They must not require knowledge of provider, database, fetch, collection, or crawler implementation details.

Collection systems are responsible for acquisition and preserving acquisition context. Evaluation systems are responsible for assigning a disposition and documenting its basis. Neither layer may silently discard evidence or rewrite its immutable source record. Systems consuming evidence may create derived views, but those views must remain traceable to their source records and clearly identified as derived.

## 15. Independence

The evidence engine remains independent from the user interface, planning layer, reporting layer, provider governance, and provider certification. Those systems may consume evidence records but must not redefine evidence semantics or dispositions. The investigation context package supplies mission guidance, but does not change the evidence contract.

## 16. Guiding Principle

```text
Collect Broadly
Preserve Completely
Validate Rigorously
Evaluate Transparently
Report Honestly
```

Every discovered claim remains in the investigation record and has a documented disposition of `TRUE`, `FALSE`, or `UNRESOLVED`. No claim disappears without trace.
