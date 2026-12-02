# System Overview

## Implementation boundary

The repository is a small Python evidence-preservation and offline
investigation platform. The source of truth is an append-only JSON Lines event
file. The current CLI workflow is deliberately wired to the deterministic
mock provider and mock page fetcher. A generic orchestrator accepts injected
providers and fetchers, but that extensibility does not mean every provider
has a working transport.

Primary evidence: `v5_cli.py`, `orchestration/orchestrator.py`,
`orchestration/collection_job.py`, `repository/api.py`,
`collector/fetcher.py`, `reporting/report.py`, and
`SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`.

## High-level component architecture

```mermaid
flowchart LR
    User[CLI arguments] --> CLI[v5_cli.py]
    CMD[v5.cmd] --> CLI
    CLI --> Registry[ProviderRegistry]
    Registry --> Mock[MockSearchProvider]
    CLI --> Orchestrator[CollectionOrchestrator]
    Mock --> Orchestrator
    Orchestrator --> MockFetch[MockPageFetcher in CLI]
    Orchestrator -. generic non-mock default .-> PageFetch[PageFetcher]
    Orchestrator --> Validate[EvidenceValidation]
    Orchestrator --> Analysis[Mock analysis in CLI]
    Orchestrator --> Projections[Timeline and network projections]
    Orchestrator --> Report[evidence_report]
    MockFetch --> Repository[Repository API]
    PageFetch --> Repository
    Validate --> Repository
    Analysis -. direct adapter is separate .-> LM[LM Studio analysis adapter]
    Repository --> Log[(storage/events.jsonl)]
    Report --> Output[JSON printed by CLI]
    Preflight[preflight.py / --preflight] --> LM
```

The LM Studio analysis adapter and preflight use `urllib.request` when invoked.
The `investigate` CLI branch passes `mock_analysis`, not
`analysis.lm_studio.analyze_evidence`; it therefore does not call LM Studio.
The `--preflight` option is separate and sends a request to the configured
LM Studio endpoint.

## Modules and responsibilities

| Area | Modules | Observed responsibility |
|---|---|---|
| Entry point and configuration | `v5_cli.py`, `v5.cmd`, `config/settings.py`, `preflight.py` | Parses CLI options, sets default storage, exposes verification/report/projection flags, starts the mock investigation path, and optionally checks LM Studio. |
| Collection and provider boundary | `orchestration/collection_job.py`, `orchestration/orchestrator.py`, `orchestration/provider_registry.py`, `orchestration/providers/` | Tracks job state, normalizes/deduplicates results, performs collection, validation, analysis and projections, and exposes search provider contracts. |
| Evidence acquisition | `collector/fetcher.py` and `MockPageFetcher` in `orchestration/orchestrator.py` | Either performs direct HTTP page retrieval or creates explicitly synthetic local fixture content. |
| Persistence and traceability | `repository/api.py`, repository facade modules, `schema/` | Appends records/events to JSONL, reconstructs in-memory state, verifies hashes, stores links, and exposes provenance queries. |
| Validation | `validation/evidence_validation.py`, `schema/` | Checks record presence, required fields, provenance values, and evidence content hashes; it does not judge truth. |
| Analysis and projections | `analysis/` | Provides optional LM Studio annotation, analytical products, shared-source-URL correlation, timeline, and graph projections. |
| Reporting | `reporting/report.py` | Builds a report from persisted repository records and records report-generation metadata. |
| Tests and fixtures | `test_*.py`, `fixtures/searxng_search_response.json` | Exercise offline repository, orchestration, preflight, SearXNG normalization/configuration, and the opt-in live test. |

## Data flow

```mermaid
sequenceDiagram
    participant CLI as v5_cli.py
    participant O as CollectionOrchestrator
    participant P as SearchProvider
    participant F as Fetcher
    participant R as Repository
    participant V as EvidenceValidation
    participant A as Analysis adapter
    participant Q as Report/projections

    CLI->>O: run(target, limit)
    O->>R: append target manifest and search query
    O->>P: search(target, limit)
    P-->>O: normalized search results
    O->>O: canonicalize URLs and deduplicate
    loop each unique result
        O->>F: fetch(result URL)
        F->>R: append evidence and page-fetch event
        F-->>O: evidence ID and parsed text
        O->>R: append collection event and evidence link
    end
    O->>V: validate collected evidence
    V->>R: verify hash and record verification event
    O->>A: analyze validated evidence when configured
    A->>R: append annotation / analytical event
    O->>Q: build timeline, network, and report
    Q->>R: read persisted records; append report event
```

This flow describes `CollectionOrchestrator.run`. The CLI injects
`MockSearchProvider`, `MockPageFetcher`, and `mock_analysis`; generic callers
can inject other implementations. Validation failures mark evidence as
rejected for analysis but do not delete the persisted evidence.

## Search and provider flow

```mermaid
flowchart TD
    Target[CLI target and limit] --> Manifest[Target manifest]
    Manifest --> Query[Search query record]
    Query --> Reg[ProviderRegistry]
    Reg --> Mock[Mock provider: deterministic local results]
    GenericCaller[Library caller] --> SX[SearXNGProvider]
    SX --> Injected[Caller-supplied transport]
    Injected --> SX
    SX --> Normalized[SearchResult list]
    Mock --> Normalized
    Normalized --> Canon[URL canonicalization and deduplication]
    Canon --> Fetch[Fetcher selected by caller]
    Unconfigured[Brave / Common Crawl / Microsoft / SerpAPI] -->|raises not implemented| Error[ProviderNotImplementedError]
```

`v5_cli.py` registers only `mock`. `SearXNGProvider` requires an injected
transport and contains no HTTP client; `health()` reports whether a transport
is configured and does not make a health request. A separate opt-in test in
`test_searxng_live.py` uses the standard-library HTTP client when
`SEARXNG_LIVE_TESTS=true`; it is not wired as the CLI's SearXNG transport.

## Browser and page-fetch flow

No browser automation flow is implemented in the tracked repository.
`EVIDENCE NOT FOUND` for `browser_fetch.py`, Playwright, Selenium, browser
drivers, or JavaScript-rendering support. The present page-fetch path is
ordinary HTTP retrieval:

```mermaid
flowchart LR
    URL[Caller-supplied URL] --> HTTP[PageFetcher / urllib.request]
    HTTP --> Bytes[Read response bytes up to configured limit]
    Bytes --> Decode[UTF-8 decode and HTMLParser text extraction]
    Bytes --> Evidence[Persist decoded raw HTML and raw-byte metadata]
    Decode --> Caller[Return evidence ID and parsed text]
    Evidence --> Log[(Repository JSONL event log)]
    Browser[Browser automation / rendered DOM] -.-> Missing[EVIDENCE NOT FOUND]
```

`PageFetcher` follows the HTTP response URL and stores the decoded response
body as evidence, together with raw size, SHA-256, and Base64-encoded raw
bytes in metadata. Its text extractor is `html.parser.HTMLParser`; it does not
execute scripts or render a browser DOM. The configured response cap is
10 MiB (`config/settings.py`).

## Persistent repository and memory flow

```mermaid
flowchart LR
    API[Repository public methods] --> Append[Append JSONL event]
    Append --> Hash[SHA-256 event hash and previous-hash link]
    Hash --> File[(storage/events.jsonl)]
    File --> Replay[Read events on Repository initialization]
    Replay --> State[Rebuild in-memory dictionaries]
    State --> Recall[ID lookup, substring evidence search, provenance query]
    State --> Views[Reports, timeline, network]
```

The persistent store is the repository's event log, not a separate
conversation or semantic-memory system. See
[`MEMORY_ARCHITECTURE.md`](../memory/MEMORY_ARCHITECTURE.md) for storage,
recall, and missing memory-system evidence.

## Tool execution flow

`v5.cmd` forwards its arguments to `v5_cli.py`. The CLI can:

- Run `investigate <target>` through mock search, mock page fetching, and mock
  analysis.
- Print a repository report with `--report`.
- Validate every stored evidence/finding and print event-log verification
  with `--verify-all`.
- Print timeline/network projections with `--timeline` or `--network`.
- Run LM Studio preflight with `--preflight`; this option performs a network
  request to the configured local endpoint.

The standalone `preflight.py` also performs that LM Studio request when run as
a script. There are no registered MCP tools, MCP handlers, background
workflow engine, browser tools, or automation framework in the tracked tree.

## Non-implementation and terminology boundaries

- `analysis/correlation.py` compares equal source URLs; it is not an entity
  resolution or general-purpose correlation engine.
- `analysis/lm_studio.py` saves AI output as an annotation and event. The
  design and report code distinguish that derived output from evidence.
- The term “memory” in this document means persisted repository records and
  reconstructed state only. It does not imply semantic recall or model
  conversation memory.
- The V5 roadmap in `v5_evidence_first_design.md` numbers implementation
  phases. Provider certification documents use a separate phase numbering;
  their Phase 5 is traceability/provenance, not the roadmap's Validation
  Engine.

## Source references

- `v5_cli.py`; `v5.cmd`; `preflight.py`; `config/settings.py`
- `orchestration/collection_job.py`; `orchestration/orchestrator.py`;
  `orchestration/providers/`
- `collector/fetcher.py`; `repository/api.py`; `schema/`
- `validation/evidence_validation.py`; `analysis/`; `reporting/report.py`
- `LIVE_PROVIDER_INTEGRATION_CHECKLIST.md`;
  `SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`; `V5_OSINT_HANDOFF.md`
