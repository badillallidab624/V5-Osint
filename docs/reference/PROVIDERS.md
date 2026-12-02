# Provider Registry

## Scope and status terms

This catalog lists only provider classes present under
`orchestration/providers/`. “Implementation status” describes the code, while
“certification status” is a separate review state. A class name or protocol
does not establish an operational integration.

The only provider with an explicit certification status in the repository is
SearXNG, recorded as **Candidate** in
`SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`. The endpoint nomination remains
Pending and the readiness review remains NO-GO. No live endpoint is approved
or evidenced.

## Provider comparison

| Provider | Type / API or local | Implemented capabilities | Cost model | Implementation status | Certification status | Principal limitations |
|---|---|---|---|---|---|---|
| `mock` (`MockSearchProvider`) | Local deterministic synthetic provider. | Returns configured or built-in synthetic `SearchResult` values; accepts a result list or query-to-results mapping. | No external API or service call in this implementation; monetary cost is not applicable to its local synthetic results. | Implemented; registered by `v5_cli.py` and used in offline orchestration tests. | Certification status: **EVIDENCE NOT FOUND**. It is not a live provider. | Synthetic results are fixtures, not real-world source evidence. |
| `searxng` (`SearXNGProvider`) | Search adapter over a caller-supplied transport. Whether the future transport is local/self-hosted or remote is endpoint-specific and currently **EVIDENCE NOT FOUND**. | `web_search`; decodes SearXNG JSON, validates and normalizes result URLs/text/metadata/scores, maps selected transport failures to typed errors. | **EVIDENCE NOT FOUND** for deployed instance, hosting cost, or service pricing. The adapter itself contains no billable API client. | Normalization and injected-transport boundary implemented. No built-in transport or endpoint. Opt-in live test exists separately. | **Candidate** per `SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`. | `health()` checks only whether a transport was injected. The CLI does not register SearXNG. No live request, endpoint authorization, or certification advancement is recorded. |
| `brave` (`BraveProvider`) | Intended API search name; concrete API mode is not configured. | Search interface only; invocation raises `ProviderNotImplementedError`. | **EVIDENCE NOT FOUND**. | Placeholder. | **EVIDENCE NOT FOUND**. | No API client, credential, transport, or result normalization. |
| `commoncrawl` (`CommonCrawlProvider`) | Intended Common Crawl index search name; concrete API mode is not configured. | Search interface only; invocation raises `ProviderNotImplementedError`. | **EVIDENCE NOT FOUND**. | Placeholder. | **EVIDENCE NOT FOUND**. | No index client, transport, or response handling. |
| `microsoft` (`MicrosoftProvider`) | Intended Microsoft search name; concrete API mode is not configured. | Search interface only; invocation raises `ProviderNotImplementedError`. | **EVIDENCE NOT FOUND**. | Placeholder. | **EVIDENCE NOT FOUND**. | No live integration, credential, transport, or response handling. |
| `serpapi` (`SerpAPIProvider`) | Intended SerpAPI search name; concrete API mode is not configured. | Search interface only; invocation raises `ProviderNotImplementedError`. | **EVIDENCE NOT FOUND**. | Placeholder. | **EVIDENCE NOT FOUND**. | No credential, API client, transport, or response handling. |

No additional search provider class was found in the tracked tree. The legacy
`search/search_provider.py` defines a separate abstract `TypedDict`-based
contract; it is not an additional provider implementation and is not the
same class as `orchestration.providers.base.SearchProvider`.

The aliases `BraveSearchProvider`, `MicrosoftSearchProvider`,
`SerpApiProvider`, and `SearXNGSearchProvider` point to the corresponding
provider classes; they do not represent additional implementations.

## Registry and call paths

- `orchestration/providers/registry.py` registers a caller-supplied object by
  case-folded name and resolves it later. It does not auto-discover providers.
- `orchestration/provider_registry.py` is a compatibility-facing wrapper.
- `v5_cli.py` constructs a provider registry and registers only `"mock"`.
  Therefore `--provider searxng`, `--provider brave`, or another unregistered
  name is not a working CLI integration.
- `CollectionOrchestrator` accepts a provider object directly. This supports
  programmatic injection but does not add a user-facing provider selector or
  supply the provider's network transport.
- `SearXNGProvider` has no imports of repository, analysis, reporting, or
  network-client modules, and makes no I/O itself. The caller-supplied
  transport owns any transport behavior.
- `test_searxng_live.py` is a separate opt-in test using the Python standard
  library HTTP client. It is disabled by default and does not provide the
  application's production transport.

## SearXNG certification boundary

The certification report distinguishes offline fixture validation from live
transport validation, end-to-end live collection, and operational
validation. It records no live request and retains Candidate status. The
endpoint authorization record nominates a non-production validation instance,
but technical endpoint details remain UNKNOWN and the decision is Pending.
See:

- `SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`
- `LIVE_PROVIDER_INTEGRATION_CHECKLIST.md`
- `SEARXNG_PHASE5_PREPARATION_PACKAGE.md`
- `PHASE5_READINESS_REVIEW.md`
- `ENDPOINT_AUTHORIZATION_RECORD.md`
- `SEARXNG_VALIDATION_DEPLOYMENT_PLAN.md`
- `SEARXNG_DEPLOYMENT_PROCEDURE.md`

Provider certification Phase 5 is Traceability and Provenance; it is separate
from the V5 implementation roadmap's Phase 5 Validation Engine. The
independent Live Validation Gate and Phase 11 review remain distinct.

## Evidence references

- Provider classes: `orchestration/providers/mock.py`,
  `orchestration/providers/searxng.py`, `orchestration/providers/brave.py`,
  `orchestration/providers/commoncrawl.py`,
  `orchestration/providers/microsoft.py`, and
  `orchestration/providers/serpapi.py`.
- Contract/model/registry: `orchestration/providers/base.py`,
  `orchestration/providers/models.py`,
  `orchestration/providers/registry.py`, and
  `orchestration/provider_registry.py`.
- SearXNG configuration and tests: `orchestration/providers/config.py`,
  `test_searxng_config.py`, `test_searxng_provider.py`,
  `test_searxng_live.py`, `.env.example`, and
  `fixtures/searxng_search_response.json`.
