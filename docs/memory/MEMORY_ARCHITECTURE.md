# Memory and Persistent State Architecture

## Summary

The repository contains persistent evidence/research state and an
in-memory reconstruction of that state. **EVIDENCE NOT FOUND** for a separate
semantic-memory, vector-store, conversational recall, MCP memory, or
model-context management subsystem.

“Memory” below refers only to repository persistence and project
documentation. It does not imply that the application indexes this
conversation or automatically loads handoff files as model context.

## Storage

`repository/api.py` implements `Repository` backed by a JSON Lines file:

- Default storage directory: `storage`, overridable by `--storage` or
  `V5_REPOSITORY_DIR`.
- Event file: `<storage_dir>/events.jsonl`.
- Each event includes an event type, record ID, repository version,
  timestamp, payload, previous hash, event ID, event-hash version, and
  SHA-256 event hash.
- New events are appended, flushed, and passed to `os.fsync`.
- On initialization, `_read_events()` reads the log and `_rebuild_state()`
  reconstructs the evidence, findings, annotations, unknowns, relationships,
  classifications, audit entries, verifications, manifests, collection
  events, search queries, and evidence links.
- `verify_event_log()` checks the previous-hash chain and event hashes. It
  supports event hash versions 1 and 2.

The checked-in `storage/events.jsonl` at the reviewed revision contains one
`REPORT_GENERATED` event. This sample is repository data; no personal values
from event payloads are copied into this document.

## Record lifecycle

The API stores domain records as append-only events, including:

- Evidence and finding creation.
- Classification and verification history.
- Annotation creation.
- Unknown creation and resolution.
- Target manifests, search queries, collection events, and evidence links.
- Relationships and record retirement.
- Audit/report events.

Reads return copies of the reconstructed data. A later classification,
unknown resolution, or retirement appends an event; it does not rewrite the
event log. “Retired” records remain in the log and are not hard-deleted by the
retirement API.

Evidence integrity verification recomputes SHA-256 over stored text and
records a verification event. It verifies content integrity only; it does not
judge truth, source reliability, authenticity, relevance, or significance.

## Recall mechanisms

The repository provides deterministic ID-based retrieval and a simple
substring search:

- `get_evidence`, `get_finding`, `get_target_manifest`,
  `get_search_query`, `get_evidence_link`, and related getters.
- `query_events(record_id)` returns events recorded for that ID.
- `search_evidence(text)` searches lower-cased content, source URL, and source
  type for a literal substring.
- `get_provenance(finding_id)` returns a finding with its cited evidence and
  source fields; an evidence or unknown ID returns that single record.
- `get_related(record_id)` returns stored relationship records.
- `list_unknowns`, `get_verifications`, and classification-history APIs expose
  their respective records.

No embedding, semantic similarity, full-text index, recency ranking, external
search recall, or automatic context selection was found.

## Context management

`CollectionJob` is per-process investigation state. It tracks status,
statistics, discovered result mappings, evidence IDs, validations, analysis
IDs, projections, report, and errors. Its state machine allows a single
forward pipeline to completion or failure. The persistent repository records
related lifecycle events separately. **EVIDENCE NOT FOUND** for a general
conversation-context manager or cross-session memory loader.

`analysis/lm_studio.py` assembles selected evidence text and an instruction
into an LM Studio request. It is an analysis adapter, not memory recall; its
response is saved as an annotation and event, not as evidence.

## Project knowledge files and YAML

The tracked repository includes static documentation such as
`v5_evidence_first_design.md`, `V5_OSINT_HANDOFF.md`, provider certification
documents, and the task/configuration text in `task.txt`. The inspected Python
entry points do not load these Markdown/text files as an application memory
store. Their presence is human-readable project context, not runtime recall.

**EVIDENCE NOT FOUND** for YAML/YML files, YAML parsers, YAML schemas, or a
YAML-based memory lifecycle in the tracked repository.

`task.txt` includes a specific personal target identifier and requests
exploitation techniques. Its sensitive details and operational instructions
are intentionally not copied into this public-facing architecture
documentation. The file also has a pending/no-target statement alongside a
populated target entry. The CLI takes the target from its command line and
does not load `task.txt`.

## Validation and integrity boundaries

- `schema/` defines required-field maps with `schema_version` values.
- `schema.validate_versioned_record()` checks required keys only for schema
  versions present in its registry. Unknown schema versions are not rejected
  by that helper.
- `EvidenceValidation` checks required evidence/finding fields, source and
  collector fields, supported evidence schema version, cited evidence
  existence, and the evidence hash.
- Validation concerns record shape, integrity, and links, not truth.
- `schema/audit_event_v1.py` exists but is not included in
  `VERSIONED_RECORD_SCHEMAS` in `schema/__init__.py`.

## Memory flow

```mermaid
flowchart TD
    Caller[Repository API call] --> Event[Append immutable JSONL event]
    Event --> Chain[SHA-256 and previous-event linkage]
    Chain --> Disk[(events.jsonl)]
    Disk --> Load[Read and rebuild on Repository initialization]
    Load --> Projection[In-memory record dictionaries]
    Projection --> Lookup[ID getters / literal substring search]
    Projection --> Provenance[Finding to evidence/source traversal]
    Projection --> Report[Report, timeline, network projections]
```

## Operational limits and unresolved evidence

- JSONL replay loads the event history into process memory; a large-log
  streaming or compaction mechanism is **EVIDENCE NOT FOUND**.
- A transaction/migration framework and multi-process file locking are
  **EVIDENCE NOT FOUND**.
- There is no documented retention, encryption-at-rest, backup, or restore
  procedure in the runtime code. Planning documents discuss evidence handling
  for future live validation, not an implemented repository backup system.
- No automatic synchronization of project Markdown into runtime state was
  found.

## Source references

`repository/api.py`; `repository/evidence_store.py`;
`repository/findings_store.py`; `repository/annotations.py`;
`schema/__init__.py`; `schema/*_v1.py`;
`validation/evidence_validation.py`; `orchestration/collection_job.py`;
`analysis/lm_studio.py`; `config/settings.py`; `task.txt`;
`v5_cli.py`; `storage/events.jsonl`.
