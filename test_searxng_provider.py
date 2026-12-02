import ast
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from orchestration import (
    CollectionOrchestrator,
    CollectionStatus,
    MockPageFetcher,
    ProviderRegistry,
    SearXNGProvider,
    SearchProvider,
    mock_analysis,
)
from orchestration.exceptions import CollectionOrchestrationError
from orchestration.providers import (
    ProviderAuthenticationError,
    ProviderConnectionError,
    ProviderError,
    ProviderNotImplementedError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderTimeoutError,
    SearXNGTransportResponse,
)
from repository import Repository


FIXTURE_PATH = Path(__file__).parent / "fixtures" / "searxng_search_response.json"


class FixtureTransport:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def __call__(self, query, limit):
        self.calls.append((query, limit))
        if self.error is not None:
            raise self.error
        return self.response


class SearXNGProviderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture_text = FIXTURE_PATH.read_text(encoding="utf-8")
        cls.fixture = json.loads(cls.fixture_text)

    def test_contract_and_normalization_from_recorded_fixture(self):
        transport = FixtureTransport(self.fixture_text)
        provider = SearXNGProvider(transport)

        self.assertIsInstance(provider, SearchProvider)
        self.assertEqual(provider.name, "searxng")
        self.assertEqual(provider.provider_name, "searxng")
        self.assertEqual(provider.capabilities, frozenset({"web_search"}))
        self.assertTrue(provider.health())
        self.assertEqual(transport.calls, [])

        results = provider.search("synthetic fixture query", limit=1)

        self.assertEqual(transport.calls, [("synthetic fixture query", 1)])
        self.assertEqual(len(results), 1)
        result = results[0]
        self.assertEqual(result.url, "https://example.test/records/alpha")
        self.assertEqual(result.title, "Alpha Fixture")
        self.assertEqual(result.snippet, "A recorded fixture summary.")
        self.assertEqual(result.provider, "searxng")
        self.assertEqual(result.source, "fixture-engine, secondary-fixture")
        self.assertEqual(result.rank, 1)
        self.assertEqual(result.score, 1.75)
        self.assertEqual(result.metadata["engines"], ["fixture-engine", "secondary-fixture"])
        self.assertEqual(result.metadata["category"], "general")
        self.assertEqual(result.metadata["published_date"], "2025-03-10T12:00:00+00:00")
        self.assertTrue(result.metadata["fixture"])
        self.assertEqual(result.metadata["positions"], [1, 3])
        self.assertIsInstance(result.discovered_at, datetime)
        self.assertEqual(result.discovered_at.utcoffset(), timezone.utc.utcoffset(None))

    def test_empty_results_and_limit_are_handled(self):
        empty_provider = SearXNGProvider(FixtureTransport({"results": []}))
        self.assertEqual(empty_provider.search("empty query"), [])

        limited_provider = SearXNGProvider(FixtureTransport(self.fixture))
        self.assertEqual(len(limited_provider.search("query", limit=1)), 1)

    def test_unconfigured_provider_never_makes_a_request(self):
        provider = SearXNGProvider()

        self.assertFalse(provider.health())
        with self.assertRaises(ProviderNotImplementedError):
            provider.search("synthetic query")

    def test_transport_statuses_map_to_typed_provider_errors(self):
        cases = (
            (401, ProviderAuthenticationError),
            (403, ProviderAuthenticationError),
            (408, ProviderTimeoutError),
            (429, ProviderRateLimitError),
            (500, ProviderResponseError),
        )
        for status_code, error_type in cases:
            with self.subTest(status_code=status_code):
                provider = SearXNGProvider(
                    FixtureTransport(
                        SearXNGTransportResponse(status_code, {"results": []})
                    )
                )
                with self.assertRaises(error_type):
                    provider.search("synthetic query")

    def test_transport_exceptions_map_to_typed_provider_errors(self):
        cases = (
            (TimeoutError("timeout"), ProviderTimeoutError),
            (ConnectionResetError("connection interrupted"), ProviderConnectionError),
            (ProviderRateLimitError("rate limited"), ProviderRateLimitError),
            (
                ProviderAuthenticationError("authentication rejected"),
                ProviderAuthenticationError,
            ),
        )
        for error, error_type in cases:
            with self.subTest(error_type=error_type.__name__):
                provider = SearXNGProvider(FixtureTransport(error=error))
                with self.assertRaises(error_type):
                    provider.search("synthetic query")

    def test_malformed_json_and_result_metadata_are_rejected(self):
        malformed_json = SearXNGProvider(FixtureTransport("{not-json"))
        with self.assertRaises(ProviderResponseError):
            malformed_json.search("synthetic query")

        malformed_responses = (
            {"results": {}},
            {"results": [{"title": "No URL"}]},
            {"results": [{"url": "https://example.test", "engines": "not-a-list"}]},
            {
                "results": [
                    {
                        "url": "https://example.test",
                        "metadata": {"invalid": object()},
                    }
                ]
            },
            {
                "results": [
                    {
                        "url": "https://example.test",
                        "score": float("nan"),
                    }
                ]
            },
        )
        for response in malformed_responses:
            with self.subTest(response=response):
                provider = SearXNGProvider(FixtureTransport(response))
                with self.assertRaises(ProviderResponseError):
                    provider.search("synthetic query")

    def test_provider_has_no_repository_analysis_reporting_or_network_imports(self):
        module_path = (
            Path(__file__).parent
            / "orchestration"
            / "providers"
            / "searxng.py"
        )
        module = ast.parse(module_path.read_text(encoding="utf-8"))
        forbidden_roots = {
            "analysis",
            "http",
            "httpx",
            "network",
            "reporting",
            "repository",
            "requests",
            "socket",
            "urllib",
        }
        imported_roots = set()
        for node in ast.walk(module):
            if isinstance(node, ast.Import):
                imported_roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots.add(node.module.lstrip(".").split(".", 1)[0])
        self.assertTrue(forbidden_roots.isdisjoint(imported_roots))

    def test_registry_and_orchestrator_accept_injected_provider(self):
        transport = FixtureTransport(self.fixture)
        provider = SearXNGProvider(transport)
        registry = ProviderRegistry()
        registry.register(provider.provider_name, provider)
        selected_provider = registry.get("searxng")

        with tempfile.TemporaryDirectory() as temp_dir:
            repository = Repository(Path(temp_dir))
            orchestrator = CollectionOrchestrator(
                repository,
                selected_provider,
                provider_name=provider.provider_name,
                fetcher=MockPageFetcher(repository),
                analyzer=mock_analysis,
            )

            job = orchestrator.run("synthetic fixture query", limit=5)

            self.assertEqual(job.status, CollectionStatus.COMPLETED)
            self.assertEqual(job.statistics["urls_discovered"], 2)
            self.assertEqual(job.statistics["evidence_created"], 2)
            self.assertEqual(transport.calls, [("synthetic fixture query", 5)])
            self.assertTrue(repository.verify_event_log())
            self.assertTrue(
                all(
                    link["query_id"] == job.query_id
                    for evidence_id in job.evidence_ids
                    for link in repository.get_evidence_links(evidence_id)
                )
            )

    def test_provider_failure_is_typed_and_leaves_repository_consistent(self):
        provider = SearXNGProvider(FixtureTransport(error=TimeoutError("timeout")))
        with tempfile.TemporaryDirectory() as temp_dir:
            repository = Repository(Path(temp_dir))
            orchestrator = CollectionOrchestrator(repository, provider)

            with self.assertRaises(CollectionOrchestrationError):
                orchestrator.run("synthetic fixture query")

            job = next(iter(orchestrator.jobs.values()))
            self.assertEqual(job.status, CollectionStatus.FAILED)
            self.assertEqual(repository.evidence, {})
            self.assertIn(
                "INVESTIGATION_FAILED",
                [event["event"] for event in repository.events],
            )
            self.assertTrue(repository.verify_event_log())

    def test_non_provider_transport_errors_are_wrapped_without_detail_leakage(self):
        provider = SearXNGProvider(FixtureTransport(error=RuntimeError("secret")))

        with self.assertRaisesRegex(ProviderError, "^SearXNG transport failed$") as caught:
            provider.search("synthetic query")

        self.assertIsInstance(caught.exception.__cause__, RuntimeError)
        self.assertNotIn("secret", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
