# Tool and Module Catalog

## Status vocabulary

- **Implemented:** the module performs the described local behavior.
- **Implemented, injected dependency required:** behavior exists but an
  external or caller-supplied component is required.
- **Placeholder:** a named interface exists but its operation raises a
  not-implemented error.
- **EVIDENCE NOT FOUND:** the named file, integration, or capability was not
  found in the repository inventory.

No separate package/dependency manifest is present in the tracked tree.
External dependency requirements are therefore **EVIDENCE NOT FOUND**;
production modules reviewed import Python standard-library modules and
repository-local packages.

## Command-line and configuration tools

| Tool / path | Purpose | Inputs | Outputs | Dependencies | Current status and known issues |
|---|---|---|---|---|---|
| `v5.cmd` | Windows command wrapper for the Python CLI. | All command-line arguments are forwarded unchanged. | Python process exit code. | `python` on `PATH`; sibling `v5_cli.py`. | Implemented. Does not install dependencies or configure providers. |
| `v5_cli.py` | Main investigation and repository inspection CLI. | `--storage`, `--report`, `--verify-all`, `--timeline`, `--network`, `--preflight`, optional `investigate <target>`, `--provider`, `--limit`. | Investigation JSON; report/projection output; validation summary. | Internal repository, orchestration, validation, report, config, and preflight modules. | Implemented. The investigation branch registers only `mock`; other provider names are not available through this CLI. `--preflight` performs an LM Studio request. |
| `preflight.py` | Verify configured LM Studio chat-completion access. | `V5_MODEL_NAME` and `V5_LM_STUDIO_ENDPOINT` from settings. | `READY` or a handled error / non-zero script exit. | `urllib.request`, JSON, local LM Studio endpoint. | Implemented. Makes a network request only when explicitly invoked or requested by `--preflight`; tests mock the transport. |
| `config/settings.py` | Central runtime settings. | `V5_LM_STUDIO_ENDPOINT`, `V5_MODEL_NAME`, `V5_REPOSITORY_DIR`; code defaults for limits/timeouts and flags. | Frozen `Settings` instance. | Python `os.getenv`. | Implemented. `cache_enabled` and `audit_enabled` are declared, but no consumers were found in the tracked Python source; active behavior for those flags is **EVIDENCE NOT FOUND**. |

## Collection, provider, and validation modules

| Tool / path | Purpose | Inputs | Outputs | Dependencies | Current status and known issues |
|---|---|---|---|---|---|
| `orchestration/collection_job.py` | In-memory lifecycle state for one investigation. | Job/query IDs, target, transitions, statistics, result IDs. | `CollectionJob` state and `to_dict()` mapping. | `datetime`, `uuid`, local orchestration exceptions. | Implemented. State exists in process memory; durable lifecycle is represented separately by repository events. |
| `orchestration/orchestrator.py` | Connects search, URL normalization, fetch, validation, analysis, projections, and reporting. | `Repository`, injected provider, optional fetcher/analyzer, target, limit. | `CollectionJob`, evidence IDs, report and projections. | Local repository, collector, analysis, report, validation, and provider modules. | Implemented. The CLI supplies only the mock provider/fetcher/analyzer. A generic non-mock invocation defaults to `PageFetcher`, which performs HTTP requests. |
| `orchestration/providers/base.py` | Search-only provider contract and query/limit validation. | Query string and positive integer limit. | Abstract `SearchProvider` contract or `ValueError`. | `orchestration/providers/models.py`. | Implemented interface. It does not provide transport. |
| `orchestration/providers/models.py` | Immutable normalized search result model. | URL, title, snippet, source, provider, timezone-aware timestamp, optional rank/score/metadata. | Validated `SearchResult` and legacy mapping. | Dataclasses, datetime, numeric validation. | Implemented. The model checks fields and metadata container type; provider-specific normalization remains the provider's responsibility. |
| `orchestration/providers/registry.py` | Register and resolve named search providers. | Name and object with callable `search()`. | Provider object, sorted registered names, or lookup/type errors. | Local provider exception. | Implemented. Registry contents depend on the caller; the CLI adds only `mock`. |
| `search/search_provider.py` | Older abstract `TypedDict`-based search result/provider contract. | Query string and limit through the abstract `search()` method. | Typed mapping shape and abstract provider method. | Python `abc` and typing. | Contract only; no concrete provider is implemented in this package. It is distinct from `orchestration.providers.base.SearchProvider`. |
| `orchestration/providers/mock.py` | Deterministic synthetic provider for offline tests and CLI investigation. | Query, limit, optional fixture result list or query-to-results mapping. | `SearchResult` list. | Local provider contract/models. | Implemented and usable by CLI. Results are synthetic and are not source evidence about real entities or sites. |
| `orchestration/providers/searxng.py` | Normalize SearXNG-shaped results and map transport failures to typed provider errors. | Query, limit, optional caller-injected transport returning a response mapping/string/bytes/envelope. | Normalized `SearchResult` list or typed provider error. | Standard-library JSON/datetime and local provider contract/models/errors. | Implemented adapter; a transport is required. No built-in HTTP client, endpoint, credential, or operational health check exists. `health()` only reports whether transport is configured. Certification report status is Candidate; no live request is recorded. |
| `orchestration/providers/config.py` | Validate settings used by the opt-in live-test module. | `SEARXNG_URL`, `SEARXNG_TIMEOUT`, `SEARXNG_VERIFY_TLS`, `SEARXNG_LIVE_TESTS` from environment/mapping. | Immutable `SearXNGConfig` or `ValueError`. | Python URL parsing/environment modules. | Implemented validation only. It does not create a transport or authorize an endpoint; URL must not include credentials, query, or fragment. |
| `orchestration/providers/exceptions.py` | Provider error taxonomy. | Provider-specific error conditions. | Typed errors for auth, connection, timeout, response, rate-limit, configuration, and not-implemented cases. | Local orchestration exceptions. | Implemented definitions; classification depends on provider/transport behavior. |
| `orchestration/providers/brave.py` | Named Brave search provider class. | Query and limit. | Raises `ProviderNotImplementedError`. | Local provider contract and exceptions. | Placeholder. No API client, credential, or request implementation. |
| `orchestration/providers/commoncrawl.py` | Named Common Crawl provider class. | Query and limit. | Raises `ProviderNotImplementedError`. | Local provider contract and exceptions. | Placeholder. No index client or request implementation. |
| `orchestration/providers/microsoft.py` | Named Microsoft search provider class. | Query and limit. | Raises `ProviderNotImplementedError`. | Local provider contract and exceptions. | Placeholder. No live integration or request implementation. |
| `orchestration/providers/serpapi.py` | Named SerpAPI provider class. | Query and limit. | Raises `ProviderNotImplementedError`. | Local provider contract and exceptions. | Placeholder. No credential, API client, or request implementation. |
| `orchestration/provider_registry.py` | Compatibility-facing registry wrapper built around the provider package. | Registered provider name and injected provider object. | Search result mapping through its registry. | Local provider registry and mock provider. | Implemented wrapper. The command-line entry point constructs the lower-level registry directly and registers `mock`. |
| `collector/fetcher.py` | Fetch one URL over HTTP, preserve response bytes as evidence, and extract text. | URL and optional source type. | Evidence ID and extracted text. | `urllib.request`, `HTMLParser`, settings, Repository. | Implemented HTTP fetcher, not a crawler or browser. No JavaScript rendering is present. It enforces a 10 MiB configured read cap; caller-supplied URL validation/allow-listing is **EVIDENCE NOT FOUND**. |
| `validation/evidence_validation.py` | Check evidence/finding schema requirements, provenance fields, citations, and evidence hash. | Evidence or finding ID. | `{valid, errors}` result. | Repository and schema definitions. | Implemented integrity/linkage validation. “Valid” is not a truth, authenticity, reliability, or significance judgment. |

## Persistence, analysis, and report modules

| Tool / path | Purpose | Inputs | Outputs | Dependencies | Current status and known issues |
|---|---|---|---|---|---|
| `repository/api.py` | Append-only JSONL event repository with record reconstruction and provenance APIs. | Storage directory and record/event fields. | IDs, reconstructed dictionaries, queries, verification results. | JSON, hashing, filesystem, schema registry. | Implemented. Appends and flushes events, links event hashes, then rebuilds in-memory state. No multi-process locking or transactional migration mechanism is evidenced. |
| `repository/evidence_store.py` | Thin evidence facade over `Repository`. | Evidence content, source, collector, ID. | Evidence ID/record/hash verification. | `repository.api.Repository`. | Implemented wrapper; core behavior lives in `repository/api.py`. |
| `repository/findings_store.py` | Thin finding facade over `Repository`. | Claim, evidence IDs, classification. | Finding record/ID. | `repository.api.Repository`. | Implemented wrapper; does not add persistence of its own. |
| `repository/annotations.py` | Thin annotation facade over `Repository`. | Target ID, author, text. | Annotation ID/list. | `repository.api.Repository`. | Implemented wrapper; annotations are stored as append-only repository events. |
| `schema/` | Lightweight versioned required-field dictionaries and validation helper. | Record mapping with `schema_version`. | Missing-field error for a known registered schema. | Local schema modules. | Implemented required-field checks, not a full JSON Schema/type validator. Unknown schema versions are ignored by `validate_versioned_record`; `audit_event_v1.py` is not included in the exported registry. |
| `analysis/analytical_products.py` | Store an evidence-linked analytical product as an annotation/event. | Product type, evidence IDs, analyst, text. | Annotation ID. | Repository API. | Implemented for four named product types. Output is derived analysis, not evidence. |
| `analysis/correlation.py` | Find pairs of evidence records with identical source URLs. | Repository. | `SHARED_SOURCE_URL` correlation mappings. | Repository API. | Implemented narrow exact-URL comparison. No broader entity or semantic correlation is evidenced. |
| `analysis/lm_studio.py` | Send selected preserved evidence and an instruction to LM Studio, then record the returned analysis as an annotation/event. | Repository, evidence IDs, instruction, analyst. | Model text and annotation/event records. | `urllib.request`, JSON, settings, Repository, LM Studio endpoint. | Implemented adapter; requires a configured model and makes a network request when called. Its result is not evidence. No auth mechanism is evidenced. |
| `analysis/network.py` | Project evidence, findings, unknowns, and stored relationships into graph nodes/edges. | Repository. | Mapping of nodes and edges. | Repository API. | Implemented projection; not a browser/network scanner. |
| `analysis/timeline.py` | Sort evidence records by collection timestamp. | Repository. | Timeline list. | Repository API. | Implemented projection; no external time-series service. |
| `reporting/report.py` | Build report from evidence, findings, unknowns, contradictions, annotations, verifications, and projections. | Repository and optional report record ID. | Report mapping; appends `REPORT_GENERATED`. | Repository, timeline, network modules. | Implemented. Report output includes preserved evidence content; treat generated reports according to source-data handling needs. |

## Explicitly requested names not found

The following requested modules or integration categories were not present in
the tracked repository inventory:

| Requested tool / area | Status | Evidence / boundary |
|---|---|---|
| `web_search.py` | **EVIDENCE NOT FOUND** | Search-provider implementations are under `orchestration/providers/`; there is no file with this name. |
| `web_tools.py` | **EVIDENCE NOT FOUND** | No matching module or web-tool handler was found. |
| `browser_fetch.py` | **EVIDENCE NOT FOUND** | `collector/fetcher.py` is the available direct HTTP page fetcher; it is not browser automation. |
| Browser automation modules | **EVIDENCE NOT FOUND** | No Playwright, Selenium, browser driver, or rendered-DOM module is tracked. |
| MCP tool handlers/components | **EVIDENCE NOT FOUND** | No MCP package, handler, configuration, or server manifest was found. |
| Crawler implementation | **EVIDENCE NOT FOUND** | The code fetches individual result URLs; no recursive/link-following crawl engine was found. |
| Semantic/project-memory tool | **EVIDENCE NOT FOUND** | Persistent repository state is in `storage/events.jsonl`; no semantic-memory subsystem was found. |
| CI/workflow automation | **EVIDENCE NOT FOUND** | No `.github/workflows/` files or other tracked CI workflow definitions were found. |

## Supporting tests and data

- `test_repository.py`, `test_orchestrator.py`, `test_bionic.py`,
  `test_searxng_provider.py`, `test_searxng_config.py`, and
  `test_searxng_live.py` are the tracked Python test modules.
- `fixtures/searxng_search_response.json` is consumed by
  `test_searxng_provider.py`.
- `.env.example` documents only blank/default SearXNG test settings; it does
  not contain an approved endpoint.
- `storage/events.jsonl` contains one checked-in `REPORT_GENERATED` event at
  the reviewed revision. Its payload is not reproduced here.

## Evidence references

Primary implementation paths: `v5_cli.py`, `preflight.py`,
`config/settings.py`, `orchestration/`, `collector/fetcher.py`,
`repository/`, `schema/`, `validation/`, `analysis/`, and `reporting/`.
Test names and gaps are summarized in
[`TEST_AUDIT.md`](../testing/TEST_AUDIT.md).
