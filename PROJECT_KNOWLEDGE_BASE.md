# V5-Osint Project Knowledge Base

**Purpose:** Evidence-based handbook for contributors to the V5 OSINT
repository. It distinguishes implemented behavior from design intent,
placeholders, and unavailable evidence.

## Repository at a glance

The current local codebase is a Python evidence-preservation application:

1. A CLI starts a deterministic mock investigation or prints repository
   reports and projections.
2. The collection orchestrator records the query, calls a search provider,
   fetches each unique result, validates stored evidence, links records to
   provenance, and generates derived outputs.
3. `Repository` persists events in JSON Lines format and rebuilds in-memory
   state from the log.
4. Analysis and reporting project from the persisted repository records.

The CLI investigation path is mock-only. A SearXNG result adapter exists but
requires an injected transport. Browser automation, MCP handlers, recursive
crawling, and semantic memory are **EVIDENCE NOT FOUND**.

## Start here

### Read these documents

1. [Evidence-first design and implementation roadmap](v5_evidence_first_design.md)
2. [Evidence-based repository state report](REPOSITORY_STATE_REPORT.md)
3. [System overview and Mermaid flows](docs/architecture/SYSTEM_OVERVIEW.md)
4. [Tool/module inventory](docs/reference/TOOL_CATALOG.md)
5. [Provider registry and comparison](docs/reference/PROVIDERS.md)
6. [Memory and persistent state](docs/memory/MEMORY_ARCHITECTURE.md)
7. [Test audit](docs/testing/TEST_AUDIT.md)
8. [Migration/change history](docs/history/MIGRATION_HISTORY.md)
9. [SearXNG certification, readiness, and deployment documents](#searxng-certification-and-deployment-records)

## Architecture and source map

| Directory/path | Role |
|---|---|
| `v5_cli.py`, `v5.cmd` | CLI entry point and Windows wrapper. |
| `config/settings.py` | LM Studio, fetch limit/timeout, repository storage, and other settings. |
| `preflight.py` | Explicit LM Studio model/reachability preflight. |
| `orchestration/` | Investigation lifecycle, provider contracts/registry, result normalization, and collection pipeline. |
| `orchestration/providers/` | Mock, SearXNG, and four unimplemented provider placeholders. |
| `collector/fetcher.py` | Direct HTTP fetch and evidence preservation; not a browser or recursive crawler. |
| `repository/` | Append-only event storage and record APIs/facades. |
| `schema/` | Lightweight versioned required-field dictionaries. |
| `validation/` | Evidence/finding shape, link, and integrity validation. |
| `analysis/` | Analytical annotations/products and timeline/network/shared-URL projections. |
| `reporting/` | Evidence-linked report construction. |
| `storage/events.jsonl` | Checked-in sample event log; default runtime storage directory is `storage`. |
| `fixtures/searxng_search_response.json` | Recorded SearXNG-shaped response used by provider tests. |
| `test_*.py` | Six unittest modules; see the test audit for results and gaps. |

The authoritative component relationships and data flows are diagrammed in
[System Overview](docs/architecture/SYSTEM_OVERVIEW.md).

## Current entry points

### Offline mock investigation

From the repository root:

```powershell
python v5_cli.py investigate "synthetic example" --provider mock --limit 20
```

The Windows wrapper can be used as:

```powershell
.\v5.cmd investigate "synthetic example" --provider mock --limit 20
```

The CLI registers `mock` only. Mock search results and page content are
synthetic fixtures; they are not facts about real sites or people. The CLI
passes `MockPageFetcher` and `mock_analysis`, so this investigation branch
does not call the live page fetcher or LM Studio.

### Repository reporting and validation

`v5_cli.py` supports:

- `--storage <path>` to choose the repository directory.
- `--report` to print the evidence-linked report.
- `--verify-all` to validate stored evidence/findings and check the event
  chain.
- `--timeline` and `--network` to print the current projections.
- `--preflight` to run the LM Studio check.

### LM Studio behavior

`preflight.py` and `analysis/lm_studio.py` use the configured
`V5_LM_STUDIO_ENDPOINT` and `V5_MODEL_NAME`. They use `urllib.request`; they
make a network request only when those functions are explicitly run. The
preflight test suite mocks the request. LM Studio output is saved as
analysis/annotation data and is not evidence.

## Collection and provenance workflow

`CollectionOrchestrator.run()` executes:

1. Create a target manifest and search-query record.
2. Search via the injected provider.
3. Validate result mappings, canonicalize URLs, and discard duplicate URLs.
4. Fetch each unique result.
5. Append evidence and collection records; create query/event/evidence links.
6. Validate evidence integrity and required provenance fields.
7. Run an optional analyzer on validated evidence.
8. Build timeline and network projections and generate the report.
9. Record completion, or mark the investigation failed and raise a typed
   orchestration error.

Collection/job status is in-memory; durable actions and record data are
appended to the repository event log. Validation failures do not remove
collected evidence. For source-level detail, see
`orchestration/orchestrator.py`, `orchestration/collection_job.py`,
`repository/api.py`, and `validation/evidence_validation.py`.

## Providers

| Name | Contributor summary |
|---|---|
| `mock` | Implemented local synthetic results; only provider registered by CLI. |
| `searxng` | Normalizes results using a caller-supplied transport; no built-in HTTP client or CLI registration. Candidate status; live gate remains unrun. |
| `brave` | Placeholder; raises `ProviderNotImplementedError`. |
| `commoncrawl` | Placeholder; raises `ProviderNotImplementedError`. |
| `microsoft` | Placeholder; raises `ProviderNotImplementedError`. |
| `serpapi` | Placeholder; raises `ProviderNotImplementedError`. |

Read [Providers](docs/reference/PROVIDERS.md) before changing provider
registration or interpreting certification status. Do not treat a placeholder
class as a working integration.

## Repository and “memory”

`Repository` appends event records to `<storage_dir>/events.jsonl`; it hashes
the events into a chain and rebuilds Python dictionaries on initialization.
Queries include record-ID getters, literal substring evidence search,
relationship lookup, event lookup, and finding-to-evidence provenance.

This is persistent repository state, not semantic memory. The repository has
no evidenced vector store, embedding retrieval, YAML memory files, MCP memory
server, or automatic project Markdown loader. See
[Memory Architecture](docs/memory/MEMORY_ARCHITECTURE.md).

## Configuration and dependencies

`config/settings.py` reads:

- `V5_LM_STUDIO_ENDPOINT` (default `http://127.0.0.1:8080`)
- `V5_MODEL_NAME` (default empty)
- `V5_REPOSITORY_DIR` (default `storage`)

Code defaults include a 30-second page-fetch timeout, a 10 MiB page-fetch
limit, and a 300-second LM Studio timeout. The `cache_enabled` and
`audit_enabled` fields exist in `Settings`, but active consumers were not
found in tracked Python source.

SearXNG live-test configuration is separate:

- `SEARXNG_URL`
- `SEARXNG_TIMEOUT` (default 10 seconds)
- `SEARXNG_VERIFY_TLS` (default true)
- `SEARXNG_LIVE_TESTS` (default false)

`.env.example` contains a blank URL and live tests disabled. This is test
configuration, not endpoint approval. No dependency manifest or supported
Python-version declaration was found in the tracked repository; dependency
and runtime requirements are **EVIDENCE NOT FOUND**.

## Testing

Run the offline suite from the repository root:

```powershell
$env:SEARXNG_LIVE_TESTS='false'
$env:PYTHONDONTWRITEBYTECODE='1'
python -m unittest discover -s .
```

The preservation review observed **58 passing tests and 1 skipped**. The
skipped case is the opt-in live SearXNG test; no SearXNG endpoint was
contacted. Detailed module-by-module scope and recommendations are in
[Test Audit](docs/testing/TEST_AUDIT.md).

Do not set `SEARXNG_LIVE_TESTS=true` without separately approved endpoint,
scope, reviewer, and evidence arrangements.

## SearXNG certification and deployment records

The repository's recorded state is:

- Provider status: **Candidate**.
- Documentation consistency: **READY FOR PHASE 5 PREPARATION**.
- Operational readiness: **NO-GO**.
- Endpoint authorization: nominated, **Pending**, not approved.
- No deployment or live request is recorded.
- Certification advancement is not authorized by these documents.

The certification checklist defines provider Phase 5 as Traceability and
Provenance. This is separate from the V5 implementation roadmap's Phase 5
Validation Engine. The Live Validation Gate is separate from certification
phases; Phase 11 is the final review/promotion decision. See:

- `LIVE_PROVIDER_INTEGRATION_CHECKLIST.md`
- `PROVIDER_CERTIFICATION_REPORT_TEMPLATE.md`
- `SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`
- `SEARXNG_PHASE5_PREPARATION_PACKAGE.md`
- `PHASE5_READINESS_REVIEW.md`
- `ENDPOINT_AUTHORIZATION_RECORD.md`
- `SEARXNG_VALIDATION_DEPLOYMENT_PLAN.md`
- `SEARXNG_DEPLOYMENT_PROCEDURE.md`
- `V5_OSINT_HANDOFF.md`

The deployment artifacts are planning documents only. Endpoint values remain
UNKNOWN in the nomination record; do not infer them or contact an endpoint
based on this handbook.

## Troubleshooting

| Symptom | Evidence-based explanation |
|---|---|
| Investigation rejects a provider name | `v5_cli.py` registers only `mock`. Other implemented provider classes are not added to this CLI registry; the named placeholders are not implemented. |
| SearXNG search says transport is required | `SearXNGProvider` intentionally requires a caller-injected transport and does not create one itself. |
| SearXNG live test is skipped | The test is gated by `SEARXNG_LIVE_TESTS`; default is false. No endpoint is currently approved in the repository records. |
| Preflight says `V5_MODEL_NAME` must identify a loaded model | Set the local LM Studio model name in the process environment before explicitly running preflight; no model default is supplied. |
| Evidence validation fails | Inspect the returned `errors`, record schema version, required provenance fields, evidence hash, and finding citations. Validation is structural/integrity-focused, not a truth judgment. |
| Event-log initialization fails on malformed JSON | `Repository._read_events()` raises with the invalid line number; preserve the log and diagnose from a copy before recovery. |
| Page fetch rejects a large response | `PageFetcher` reads at most configured limit + 1 and raises when the configured 10 MiB limit is exceeded. |

## Known gaps and evidence limits

- No Browser automation, JavaScript renderer, MCP handlers, recursive crawler,
  or semantic memory system was found.
- No `web_search.py`, `web_tools.py`, or `browser_fetch.py` module was found.
- The CLI is mock-only; SearXNG is not selectable through it.
- The provider certification report records no live validation and keeps
  SearXNG at Candidate.
- No CI workflow, dependency manifest, README, changelog, migration script,
  or published-branch mapping was found.
- `task.txt` contains personally identifying target data and a request for
  exploitation techniques. Those details are not repeated here; the file also
  has conflicting pending/populated-target text. The CLI does not read it.
  Review the file's sensitivity and intended distribution.
- Python bytecode files under `__pycache__` are tracked in the repository.

For the complete evidence index and explicit **EVIDENCE NOT FOUND** register,
see [Repository State Report](REPOSITORY_STATE_REPORT.md).
