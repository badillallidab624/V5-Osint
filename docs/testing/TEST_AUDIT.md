# Test Audit

## Test command and result

The full unittest discovery command was run from the repository root with
live SearXNG tests disabled and Python bytecode writing disabled:

```powershell
$env:SEARXNG_LIVE_TESTS='false'
$env:PYTHONDONTWRITEBYTECODE='1'
python -m unittest discover -s .
```

**Observed result:** 58 tests passed; 1 test was skipped. The skip is the
opt-in live SearXNG test. No SearXNG endpoint request was made by this run.
`test_bionic.py` prints “LM Studio preflight: READY” as part of its mocked
CLI test; this output is not evidence that an LM Studio service was contacted.

The repository defines six Python test modules:

| Test module | Discovered test methods | Main coverage |
|---|---:|---|
| `test_repository.py` | 18 | Evidence/finding/annotation/classification; unknowns and retirement; hash/event-chain checks; page fetch; validation/report; projections; manifests, collection events, search queries, evidence links; schema-required fields. |
| `test_orchestrator.py` | 17 | URL canonicalization; provider registry/mock behavior; lifecycle transitions; offline pipeline; traceability/provenance; projection consistency/determinism; fetch and normalization failures; validation failure; provider failure; CLI investigation. |
| `test_bionic.py` | 5 | Mocked LM Studio preflight behavior and CLI preflight option. |
| `test_searxng_provider.py` | 10 | Fixture normalization, empty/limited results, missing transport, typed errors, malformed data, import boundary, injected-provider orchestration, repository consistency on failure. |
| `test_searxng_config.py` | 7 | Offline defaults, environment parsing, URL/timeout/boolean validation, immutability, and live-test URL requirement. |
| `test_searxng_live.py` | 1 | Opt-in live SearXNG search and normalization; skipped when `SEARXNG_LIVE_TESTS` is false or unset. |
| **Total** | **58** | One live-test method skipped in the recorded offline run. |

Primary fixture: `fixtures/searxng_search_response.json`, read by
`test_searxng_provider.py`. No other fixture file is present in the tracked
inventory; no unused fixture was identified.

## Test status

- **Broken tests:** None observed in the full offline unittest run above.
- **Skipped tests:** One opt-in network test. Skipped means not executed; it
  provides no live endpoint evidence.
- **Orphaned test modules:** No test module was obviously orphaned from
  discovery or source imports; all six are discovered by unittest naming.
- **Coverage percentage:** **EVIDENCE NOT FOUND**. No coverage tool, coverage
  configuration, or coverage report was found.
- **CI automation:** **EVIDENCE NOT FOUND**. No tracked workflow/CI
  configuration was found.
- **Test dependency setup:** **EVIDENCE NOT FOUND**. No tracked dependency or
  test-runner manifest was found; the present suite uses `unittest`.

## Coverage boundaries and recommended future tests

These are observed gaps or recommendations, not claims that the current
implementation has failed.

| Area | Evidence found | Coverage gap / recommended test |
|---|---|---|
| Repository integrity | `test_repository.py` verifies evidence hashes, event-chain changes, legacy event hashes, append-only verification, and event consistency. Provider failure tests also verify the event log. | Add focused tests for concurrent writers or interrupted appends only if those modes are supported; no locking/transaction contract is documented. |
| Schema validation | Tests verify missing required fields for known schema records. | Test wrong field types and unknown `schema_version` behavior; current helper only checks required keys for registered schemas and does not reject unknown versions. |
| Provenance | `test_orchestrator.py` tests end-to-end links, bidirectional traversal, and query isolation; `test_repository.py` checks cross-query link rejection. | Add wider provider-specific SearXNG success-path assertions for query-to-collection-event-to-evidence-to-report traceability; current certification report explicitly marks SearXNG Phases 5–10 not certified. |
| Projections | Orchestrator tests assert consistency and determinism for mock runs. | Add SearXNG-backed fixture projection tests if provider-specific certification requires them; current report says generic tests do not establish this. |
| SearXNG transport | Tests cover an injected fake transport, normalized fixture responses, typed failures, and absence of direct network imports in the provider. | Implement/review a separately approved transport before testing live integration. Do not enable the live test as a substitute for endpoint authorization. |
| Live SearXNG test | One live test exists and is gated by `SEARXNG_LIVE_TESTS`. | It was skipped in this audit. No endpoint, live transport evidence, or replay artifact exists in the certification records. |
| Page fetcher | `test_repository.py` exercises a successful local HTTP fixture server and raw-byte preservation. | Add tests for HTTP errors, timeouts, redirect metadata, oversized responses, and decoding behavior without external network access. |
| Analysis | `test_repository.py` checks analytical product storage and rejects empty `analyze_evidence` inputs. | Add a mocked successful LM Studio analysis test and focused tests for `analysis/correlation.py` (shared-source URL matching). No successful model call was made by this audit. |
| Provider placeholders | Orchestrator tests verify unconfigured placeholders make no network request. | Keep these tests aligned with the explicit not-implemented behavior; add provider tests only when an actual transport implementation is introduced. |
| CLI options | Tests cover offline `investigate` and requested/default preflight behavior. | Add option coverage for `--report`, `--verify-all`, `--timeline`, `--network`, storage override, unsupported provider selection, and combined options. |
| Browser, MCP, memory | No such implementation modules were found. | No tests exist for these missing systems; add tests only if those systems are introduced. |

## Commands for contributors

Run the offline suite without generating or contacting a live SearXNG
endpoint:

```powershell
$env:SEARXNG_LIVE_TESTS='false'
$env:PYTHONDONTWRITEBYTECODE='1'
python -m unittest discover -s .
```

Do not run `test_searxng_live.py` with the live flag enabled unless the
endpoint and run have been separately approved. The current report records
Candidate status, Pending endpoint authorization, and NO-GO readiness.

## Evidence references

`test_bionic.py`; `test_repository.py`; `test_orchestrator.py`;
`test_searxng_config.py`; `test_searxng_live.py`;
`test_searxng_provider.py`; `fixtures/searxng_search_response.json`;
`LIVE_PROVIDER_INTEGRATION_CHECKLIST.md`;
`SEARXNG_PROVIDER_CERTIFICATION_REPORT.md`;
`PHASE5_READINESS_REVIEW.md`; `ENDPOINT_AUTHORIZATION_RECORD.md`.
