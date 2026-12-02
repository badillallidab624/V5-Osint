# Migration and Change History

## Scope and evidence

This history reconstructs only changes supported by the local Git history,
tracked repository files, and the repository's existing handoff and
certification documents. It is not a database migration log.

The local branch reviewed is
`ch33zyw33nerznocrackerz-v5-osint-functionality-audit`, at
`6a9847137fc3e82cadf4a5ab6a04e65ef9fd2cbb`
(`Complete V5 OSINT workflow and SearXNG docs`). The checkout has no Git
remote configured. GitHub repository metadata identifies
`ch33zyw33nerznocrackerz/V5-Osint`, public, with default branch `main`;
`gh pr list --state all` returned an empty list during this review. The
current local branch therefore cannot be tied to a published PR from the
available local Git configuration.

## Commit timeline

| Commit | Recorded change | Evidence and limits |
|---|---|---|
| `8803c24` | `initial recovery`; added the initial implementation, schemas, tests, design document, task file, storage event, and project-tree snapshot. | Git reports 75 added files and 2,349 insertions. It also added compiled Python bytecode under `__pycache__`. This commit is the beginning of available local history, not proof of the project's earlier development history. |
| `9490d50` | Refactored `preflight.py`, with the commit subject `fix: refactor preflight.py to remove unused imports and simplify logic`. | The commit changes only `preflight.py`; Git reports 8 insertions and 56 deletions. |
| `897c543` | Adjusted `preflight.py`, with the commit subject `fix: preflight run`. | The commit changes only `preflight.py`; Git reports 36 insertions and 8 deletions. |
| `6a98471` | Added the collection-orchestration and search-provider layer, SearXNG adapter/configuration/tests, Windows launcher, repository and validation changes, and certification/readiness/deployment documentation. | Git reports 47 files changed, 4,995 insertions, and 103 deletions. It adds `orchestration/`, the SearXNG fixture and tests, `v5.cmd`, and the certification documents; it modifies existing analysis, collection, repository, schema, CLI, validation, and test files. |

The `--all` history query also found 46 commits whose subjects begin
`copilot checkpoint:`. These are retained in Git history, but their subjects
identify workspace checkpoints rather than independently describing source
changes. They are not interpreted here as feature releases or migrations.

## Reconstructed changes by area

### Initial recovered platform

The initial recorded tree contains:

- The append-only JSONL repository and evidence/finding/annotation facades:
  `repository/api.py`, `repository/evidence_store.py`,
  `repository/findings_store.py`, and `repository/annotations.py`.
- Versioned record definitions in `schema/`.
- Collection, analysis, reporting, configuration, and validation modules.
- `v5_cli.py`, the LM Studio preflight, the evidence-first design document,
  `task.txt`, and an initial `storage/events.jsonl`.
- Initial repository and preflight tests.

These are facts about the `8803c24` snapshot. The snapshot does not establish
what existed before the available history.

### Preflight changes

The two commits after initial recovery modify `preflight.py` only. The current
file sends a minimal chat-completions request to the configured LM Studio
endpoint, requires a model name, validates the response, and returns a
non-zero exit code for handled failures. The tests in `test_bionic.py` mock
the HTTP call and exercise missing-model and unexpected-response cases.

### Collection and provider integration

Commit `6a98471` introduces a provider contract, normalized `SearchResult`,
provider registry, deterministic mock provider, and `CollectionOrchestrator`.
The orchestrator records the investigation manifest and query, discovers and
deduplicates URLs, collects evidence, validates records, writes provenance
links, runs optional analysis, builds timeline/network projections, and
generates a report. The CLI currently registers only the mock provider.

The same commit adds `SearXNGProvider`, an injected transport interface,
configuration validation for opt-in live tests, a recorded response fixture,
and provider/config/live-test modules. The provider has no built-in HTTP
transport. Brave, Common Crawl, Microsoft, and SerpAPI classes are present as
explicit not-implemented placeholders. The SearXNG certification report keeps
the provider at Candidate and records that no live request was made.

### Documentation and deployment planning

The current tree contains the provider checklist and report template, the
SearXNG certification report, the Phase 5 preparation package, readiness
review, endpoint nomination, validation deployment plan, deployment
procedure, and project handoff. These documents describe preparation and
approval requirements; they do not evidence that an endpoint was approved,
deployed, or contacted. See the documents linked from
[`PROJECT_KNOWLEDGE_BASE.md`](../../PROJECT_KNOWLEDGE_BASE.md).

## Removed, deprecated, and partially implemented work

- **File removals:** No deleted paths were reported by the local Git history
  query for this review.
- **Deprecations:** No explicit deprecation markers or deprecation policy
  were found in the tracked source or documentation. Absence of a marker does
  not prove that no informal deprecation was discussed elsewhere.
- **Schema/data migrations:** `EVIDENCE NOT FOUND` for migration scripts,
  migration tooling, or a documented migration run. The code defines
  versioned records and event-hash compatibility checks, but those are not a
  recorded database migration history.
- **Partial provider implementations:** SearXNG normalization is implemented
  over an injected transport, but the repository contains no production
  transport implementation or approved endpoint. The four named third-party
  provider classes raise `ProviderNotImplementedError`.
- **CLI integration gap:** `v5_cli.py` registers only `mock`; a provider
  argument naming any other provider is not resolved by the CLI's registry.
- **Browser, MCP, and memory systems:** `EVIDENCE NOT FOUND` for browser
  automation, MCP handlers, and a semantic/project-memory subsystem. The
  tracked implementation instead includes a one-page HTTP fetcher and a
  persistent repository event log.

## External history and unresolved provenance

- The public repository metadata lookup succeeded, but the local checkout has
  no configured remote.
- The all-state GitHub pull-request list returned no entries during this
  review. No PR descriptions, reviews, or merge records were available to
  supplement the local commit history.
- The current local branch and commit have not been verified as published to
  GitHub. No remote comparison was possible from this checkout.
- `EVIDENCE NOT FOUND` for release tags, a changelog, migration records,
  earlier repository snapshots, and maintainer-authored PR context.

## Repository handling note

`task.txt` contains a specific personal target identifier and requests
exploitation techniques. Those identifying details and operational
instructions are intentionally not reproduced in this history. The file also
contains both a pending/no-target statement and a populated target entry.
`v5_cli.py` takes its investigation target from command-line arguments and does
not read `task.txt`; the task file is not evidence that collection occurred.
Review the file's sensitivity and intended distribution before publishing
repository contents.
