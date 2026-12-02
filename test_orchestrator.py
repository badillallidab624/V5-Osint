import json
import tempfile
import unittest
from collections import Counter
from contextlib import redirect_stdout
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from analysis.network import build_network
from analysis.timeline import build_timeline
import v5_cli
from orchestration import (
    BraveProvider,
    CollectionJob,
    CollectionOrchestrator,
    CollectionStatus,
    CommonCrawlProvider,
    MicrosoftProvider,
    MockPageFetcher,
    MockSearchProvider,
    ProviderRegistry,
    SearXNGProvider,
    SearchResult,
    SerpAPIProvider,
    mock_analysis,
)
from orchestration.exceptions import (
    CollectionOrchestrationError,
    InvalidStatusTransitionError,
    ProviderNotFoundError,
)
from orchestration.orchestrator import canonicalize_url
from orchestration.providers import SearchProvider as ProviderContract
from orchestration.providers.exceptions import ProviderNotImplementedError
from repository import Repository
from reporting.report import evidence_report
from search.search_provider import SearchProvider


def search_result(url: str, title: str = "Fixture") -> dict[str, str]:
    return {
        "url": url,
        "title": title,
        "snippet": "Synthetic fixture result",
        "source": "test",
    }


class CollectionOrchestratorTest(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.repository = Repository(Path(self.tempdir.name))

    def tearDown(self):
        self.tempdir.cleanup()

    def test_url_canonicalization_sorts_query_and_removes_trailing_slash_fragment(self):
        self.assertEqual(
            canonicalize_url("HTTPS://EXAMPLE.TEST/path/?z=2&a=1#part"),
            "https://example.test/path?a=1&z=2",
        )
        self.assertEqual(
            canonicalize_url("https://example.test/"),
            canonicalize_url("https://example.test"),
        )

    def test_provider_registry_registers_and_resolves_providers(self):
        registry = ProviderRegistry()
        provider = MockSearchProvider([])

        registry.register("MOCK", provider)

        self.assertIs(registry.get("mock"), provider)
        self.assertEqual(registry.names(), ("mock",))
        with self.assertRaises(ProviderNotFoundError):
            registry.get("missing")
        with self.assertRaisesRegex(ValueError, "already registered"):
            registry.register("mock", provider)

    def test_search_result_contract_and_mock_provider_are_deterministic(self):
        result = SearchResult(
            url="https://example.test/result",
            title="Fixture",
            snippet="Synthetic result",
            source="fixture",
            provider="mock",
            discovered_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
            rank=1,
            score=0.9,
            metadata={"fixture": True},
        )
        self.assertEqual(result.url, "https://example.test/result")
        with self.assertRaises(FrozenInstanceError):
            result.url = "https://example.test/changed"

        provider = MockSearchProvider()
        first = provider.search("synthetic query")
        second = provider.search("synthetic query")
        self.assertEqual(first, second)
        self.assertTrue(all(isinstance(item, SearchResult) for item in first))
        self.assertEqual(
            [item.rank for item in first],
            [1, 2, 3],
        )
        self.assertEqual(
            {item.provider for item in first},
            {"mock"},
        )
        with self.assertRaises(ValueError):
            provider.search("synthetic query", limit=0)

    def test_provider_registry_accepts_multiple_search_provider_implementations(self):
        class FixtureProvider(ProviderContract):
            name = "fixture"

            def search(self, query: str, limit: int = 20) -> list[SearchResult]:
                return []

        registry = ProviderRegistry()
        mock_provider = MockSearchProvider([])
        fixture_provider = FixtureProvider()
        registry.register(mock_provider.name, mock_provider)
        registry.register(fixture_provider.name, fixture_provider)

        self.assertEqual(registry.names(), ("fixture", "mock"))
        self.assertIs(registry.get("fixture"), fixture_provider)
        self.assertIs(registry.get("mock"), mock_provider)

    def test_unconfigured_provider_placeholders_do_not_make_network_requests(self):
        for provider in (
            SearXNGProvider(),
            BraveProvider(),
            MicrosoftProvider(),
            SerpAPIProvider(),
            CommonCrawlProvider(),
        ):
            with self.subTest(provider=provider.name):
                with self.assertRaises(ProviderNotImplementedError):
                    provider.search("synthetic query")

    def test_collection_job_rejects_invalid_status_transitions(self):
        job = CollectionJob("JOB-1", "QRY-1", "synthetic target")

        with self.assertRaises(InvalidStatusTransitionError):
            job.transition(CollectionStatus.FETCHING)

    def test_run_deduplicates_and_executes_full_offline_pipeline(self):
        provider = MockSearchProvider(
            [
                search_result("https://example.test/one/?b=2&a=1#fragment"),
                search_result("https://EXAMPLE.test/one?a=1&b=2", "Duplicate"),
                search_result("https://example.test/two/"),
            ]
        )
        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            fetcher=MockPageFetcher(self.repository),
            analyzer=mock_analysis,
        )

        job = orchestrator.run("synthetic target", limit=10)

        self.assertEqual(job.status, CollectionStatus.COMPLETED)
        self.assertIsNotNone(job.started_at)
        self.assertIsNotNone(job.completed_at)
        self.assertEqual(
            job.statistics,
            {
                "urls_discovered": 3,
                "urls_processed": 2,
                "urls_failed": 0,
                "evidence_created": 2,
                "evidence_rejected": 0,
                "records_created": 10,
            },
        )
        self.assertEqual(len(job.validated_evidence_ids), 2)
        self.assertEqual(len(job.analysis_record_ids), 1)
        self.assertEqual(len(job.timeline), 2)
        self.assertTrue(job.network["nodes"])
        self.assertEqual(len(self.repository.get_evidence_links()), 2)
        self.assertTrue(self.repository.verify_event_log())
        self.assertEqual(len(job.report["evidence"]), 2)
        self.assertIn(
            job.analysis_record_ids[0],
            [item["annotation_id"] for item in job.report["annotations"]],
        )

        event_types = {event["event"] for event in self.repository.events}
        self.assertTrue(
            {
                "QUERY_CREATED",
                "SEARCH_STARTED",
                "SEARCH_COMPLETED",
                "SEARCH_RESULT_DISCOVERED",
                "FETCH_STARTED",
                "FETCH_COMPLETED",
                "VALIDATION_STARTED",
                "VALIDATION_COMPLETED",
                "EVIDENCE_STORED",
                "ANALYSIS_STARTED",
                "ANALYSIS_COMPLETED",
                "TIMELINE_GENERATED",
                "NETWORK_GENERATED",
                "REPORT_GENERATED",
                "INVESTIGATION_COMPLETED",
            }.issubset(event_types)
        )
        self.assertEqual(
            [
                event["payload"]["to_status"]
                for event in self.repository.events
                if event["event"] == "COLLECTION_STATUS_CHANGED"
            ],
            [
                "SEARCHING",
                "FETCHING",
                "VALIDATING",
                "STORING",
                "ANALYZING",
                "REPORTING",
                "COMPLETED",
            ],
        )

    def test_mock_provider_defaults_to_offline_fetching(self):
        orchestrator = CollectionOrchestrator(
            self.repository,
            MockSearchProvider(),
            provider_name="mock",
            analyzer=mock_analysis,
        )

        job = orchestrator.run("synthetic target")

        self.assertEqual(job.status, CollectionStatus.COMPLETED)
        self.assertEqual(job.statistics["evidence_created"], 2)

    def test_end_to_end_traceability_links_finding_evidence_to_query(self):
        provider = MockSearchProvider(
            [search_result("https://example.test/traceable")]
        )

        def analysis_with_finding(repository, evidence_ids, query):
            repository.add_finding(
                f"Synthetic finding for {query}",
                evidence_ids=evidence_ids,
            )
            return "Synthetic offline analysis fixture."

        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            analyzer=analysis_with_finding,
        )

        job = orchestrator.run("test target")

        self.assertTrue(job.report["findings"])
        for finding in job.report["findings"]:
            for evidence_record in finding["evidence"]:
                evidence_id = evidence_record["evidence_id"]
                self.assertEqual(
                    self.repository.get_evidence(evidence_id),
                    evidence_record,
                )
                links = self.repository.get_evidence_links(evidence_id)
                query_links = [
                    link for link in links if link["query_id"] == job.query_id
                ]
                self.assertTrue(query_links)

                for link in query_links:
                    link_event = next(
                        event
                        for event in self.repository.events
                        if event["event"] == "EvidenceLinkCreated"
                        and event["record_id"] == link["link_id"]
                    )
                    self.assertEqual(
                        link_event["payload"]["query_id"],
                        job.query_id,
                    )
                    collection_event = next(
                        event
                        for event in self.repository.get_collection_events(
                            job.query_id
                        )
                        if event["event_id"] == link["collection_event_id"]
                    )
                    self.assertIn(
                        evidence_id,
                        collection_event["evidence_ids"],
                    )

    def test_bidirectional_provenance_walk(self):
        provider = MockSearchProvider(
            [search_result("https://example.test/bidirectional")]
        )
        finding_ids = []

        def analysis_with_finding(repository, evidence_ids, query):
            finding_ids.append(
                repository.add_finding(
                    f"Synthetic finding for {query}",
                    evidence_ids=evidence_ids,
                )
            )
            return "Synthetic offline analysis fixture."

        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            analyzer=analysis_with_finding,
        )
        job = orchestrator.run("bidirectional target")

        self.assertEqual(len(finding_ids), 1)
        finding_id = finding_ids[0]
        finding = self.repository.get_finding(finding_id)

        # Forward: Finding -> Evidence -> EvidenceLinkCreated -> Collection Event -> Query.
        forward_query_ids = set()
        for evidence_id in finding["evidence_ids"]:
            evidence = self.repository.get_evidence(evidence_id)
            self.assertEqual(evidence["evidence_id"], evidence_id)
            creation_events = self.repository.query_events(evidence_id)
            evidence_created = next(
                event
                for event in creation_events
                if event["event"] == "EvidenceCreated"
            )
            self.assertNotIn("query_id", evidence_created["payload"])

            links = [
                link
                for link in self.repository.get_evidence_links(evidence_id)
                if link["query_id"] == job.query_id
            ]
            self.assertTrue(links)
            for link in links:
                link_events = self.repository.query_events(link["link_id"])
                link_created = next(
                    event
                    for event in link_events
                    if event["event"] == "EvidenceLinkCreated"
                )
                self.assertEqual(
                    link_created["payload"]["evidence_id"],
                    evidence_id,
                )

                collection_event = next(
                    event
                    for event in self.repository.get_collection_events(
                        job.query_id
                    )
                    if event["event_id"] == link["collection_event_id"]
                )
                self.assertIn(evidence_id, collection_event["evidence_ids"])
                forward_query_ids.add(link["query_id"])

        self.assertEqual(forward_query_ids, {job.query_id})
        query = self.repository.get_search_query(job.query_id)
        self.assertEqual(query["query_text"], job.target)

        # Reverse: Query -> Collection Events -> Evidence Links -> Evidence -> Findings.
        reverse_evidence_ids = set()
        reverse_finding_ids = set()
        collection_events = self.repository.get_collection_events(job.query_id)
        collection_event_ids = {
            event["event_id"]
            for event in collection_events
            if event["event_type"] == "COLLECTION_INGESTED"
        }
        self.assertTrue(collection_event_ids)

        for collection_event_id in collection_event_ids:
            links = [
                link
                for link in self.repository.get_evidence_links()
                if link["query_id"] == query["query_id"]
                and link["collection_event_id"] == collection_event_id
            ]
            self.assertTrue(links)
            for link in links:
                evidence = self.repository.get_evidence(link["evidence_id"])
                reverse_evidence_ids.add(evidence["evidence_id"])
                matching_findings = {
                    candidate["finding_id"]
                    for candidate in job.report["findings"]
                    if any(
                        item["evidence_id"] == evidence["evidence_id"]
                        for item in candidate["evidence"]
                    )
                }
                self.assertTrue(matching_findings)
                reverse_finding_ids.update(matching_findings)

        self.assertEqual(reverse_evidence_ids, set(finding["evidence_ids"]))
        self.assertEqual(reverse_finding_ids, {finding_id})

    def test_projection_consistency(self):
        provider = MockSearchProvider(
            [
                search_result("https://example.test/projection/one"),
                search_result("https://example.test/projection/two"),
            ]
        )

        def analysis_with_finding(repository, evidence_ids, query):
            repository.add_finding(
                f"Synthetic finding for {query}",
                evidence_ids=evidence_ids,
            )
            return "Synthetic offline analysis fixture."

        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            fetcher=MockPageFetcher(self.repository),
            analyzer=analysis_with_finding,
        )
        job = orchestrator.run("projection target")
        report = job.report
        timeline = build_timeline(self.repository)
        network = build_network(self.repository)

        repository_finding_ids = set(self.repository.findings)
        report_finding_ids = {
            finding["finding_id"] for finding in report["findings"]
        }
        self.assertEqual(repository_finding_ids, report_finding_ids)
        self.assertEqual(len(repository_finding_ids), len(report["findings"]))

        repository_timeline_source_ids = set(self.repository.evidence)
        timeline_source_ids = {
            entry["evidence_id"] for entry in timeline
        }
        self.assertEqual(len(timeline), len(repository_timeline_source_ids))
        self.assertEqual(timeline_source_ids, repository_timeline_source_ids)
        for entry in timeline:
            evidence = self.repository.get_evidence(entry["evidence_id"])
            self.assertEqual(
                entry,
                {
                    "timestamp": evidence["collected_at"],
                    "evidence_id": evidence["evidence_id"],
                    "source_url": evidence["source_url"],
                    "source_type": evidence["source_type"],
                },
            )
        self.assertEqual(timeline, job.timeline)

        expected_node_ids = (
            set(self.repository.evidence)
            | set(self.repository.findings)
            | set(self.repository.unknowns)
        )
        network_nodes_by_id = {node["id"]: node for node in network["nodes"]}
        self.assertEqual(set(network_nodes_by_id), expected_node_ids)
        self.assertEqual(len(network["nodes"]), len(expected_node_ids))
        for node in network["nodes"]:
            if node["type"] == "Evidence":
                evidence = self.repository.get_evidence(node["id"])
                self.assertEqual(node["source_url"], evidence["source_url"])
            elif node["type"] == "Finding":
                finding = self.repository.get_finding(node["id"])
                self.assertEqual(node["claim"], finding["claim"])
            elif node["type"] == "Unknown":
                self.assertIn(
                    node["id"],
                    {unknown["unknown_id"] for unknown in self.repository.list_unknowns()},
                )
            else:
                self.fail(f"Network contains unsupported node type: {node['type']}")
        self.assertEqual(network, job.network)

        expected_edges = [
            (finding_id, evidence_id, "SUPPORTED_BY")
            for finding_id, finding in self.repository.findings.items()
            for evidence_id in finding["evidence_ids"]
        ]
        expected_edges.extend(
            (
                relationship["source_id"],
                relationship["target_id"],
                relationship["relationship"],
            )
            for relationship in self.repository.relationships
        )
        projected_edges = Counter(
            (edge["source"], edge["target"], edge["relationship"])
            for edge in network["edges"]
        )
        self.assertEqual(projected_edges, Counter(expected_edges))
        for edge in network["edges"]:
            self.assertIn(edge["source"], expected_node_ids)
            self.assertIn(edge["target"], expected_node_ids)

        query = self.repository.get_search_query(job.query_id)
        self.assertEqual(query["query_text"], job.target)
        report_evidence_ids = set()
        for finding in report["findings"]:
            for evidence_record in finding["evidence"]:
                evidence_id = evidence_record["evidence_id"]
                report_evidence_ids.add(evidence_id)
                self.assertEqual(
                    self.repository.get_evidence(evidence_id),
                    evidence_record,
                )
                links = [
                    link
                    for link in self.repository.get_evidence_links(evidence_id)
                    if link["query_id"] == job.query_id
                ]
                self.assertTrue(links)
                for link in links:
                    self.assertEqual(link["query_id"], query["query_id"])
                    link_event = next(
                        event
                        for event in self.repository.query_events(link["link_id"])
                        if event["event"] == "EvidenceLinkCreated"
                    )
                    self.assertEqual(
                        link_event["payload"]["collection_event_id"],
                        link["collection_event_id"],
                    )
                    collection_event = next(
                        event
                        for event in self.repository.get_collection_events(
                            job.query_id
                        )
                        if event["event_id"] == link["collection_event_id"]
                    )
                    self.assertIn(evidence_id, collection_event["evidence_ids"])

        query_discovered_evidence_ids = set()
        query_discovered_finding_ids = set()
        for collection_event in self.repository.get_collection_events(
            job.query_id
        ):
            if collection_event["event_type"] != "COLLECTION_INGESTED":
                continue
            for link in self.repository.get_evidence_links():
                if (
                    link["query_id"] != query["query_id"]
                    or link["collection_event_id"] != collection_event["event_id"]
                ):
                    continue
                evidence = self.repository.get_evidence(link["evidence_id"])
                query_discovered_evidence_ids.add(evidence["evidence_id"])
                for finding in self.repository.findings.values():
                    if evidence["evidence_id"] in finding["evidence_ids"]:
                        query_discovered_finding_ids.add(finding["finding_id"])

        self.assertEqual(query_discovered_evidence_ids, report_evidence_ids)
        self.assertEqual(query_discovered_finding_ids, report_finding_ids)

    def test_projection_determinism(self):
        provider = MockSearchProvider(
            [
                search_result("https://example.test/determinism/one"),
                search_result("https://example.test/determinism/two"),
            ]
        )

        def analysis_with_finding(repository, evidence_ids, query):
            repository.add_finding(
                f"Synthetic finding for {query}",
                evidence_ids=evidence_ids,
            )
            return "Synthetic offline analysis fixture."

        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            fetcher=MockPageFetcher(self.repository),
            analyzer=analysis_with_finding,
        )
        job = orchestrator.run("determinism target")
        query_id = job.query_id
        self.assertEqual(
            self.repository.get_search_query(query_id)["query_id"],
            query_id,
        )

        report_a = evidence_report(self.repository, record_id=query_id)
        report_b = evidence_report(self.repository, record_id=query_id)

        def normalized_findings(report):
            return sorted(
                (
                    finding["finding_id"],
                    finding["claim"],
                    finding["classification"],
                    tuple(
                        sorted(
                            (
                                evidence["evidence_id"],
                                evidence["source_url"],
                                evidence["hash"],
                            )
                            for evidence in finding["evidence"]
                        )
                    ),
                    tuple(finding["classification_history"]),
                    tuple(
                        sorted(
                            annotation["annotation_id"]
                            for annotation in finding["annotations"]
                        )
                    ),
                )
                for finding in report["findings"]
            )

        findings_a = normalized_findings(report_a)
        findings_b = normalized_findings(report_b)
        self.assertEqual(len(report_a["findings"]), len(report_b["findings"]))
        self.assertEqual(
            [finding[0] for finding in findings_a],
            [finding[0] for finding in findings_b],
        )
        self.assertEqual(findings_a, findings_b)
        self.assertEqual(report_a, report_b)

        timeline_a = build_timeline(self.repository)
        timeline_b = build_timeline(self.repository)
        self.assertEqual(len(timeline_a), len(timeline_b))
        self.assertEqual(
            [entry["evidence_id"] for entry in timeline_a],
            [entry["evidence_id"] for entry in timeline_b],
        )
        self.assertEqual(
            [entry["source_url"] for entry in timeline_a],
            [entry["source_url"] for entry in timeline_b],
        )
        self.assertEqual(timeline_a, timeline_b)

        network_a = build_network(self.repository)
        network_b = build_network(self.repository)
        self.assertEqual(network_a["nodes"], network_b["nodes"])
        self.assertEqual(network_a["edges"], network_b["edges"])
        self.assertEqual(network_a, network_b)

    def test_fetch_failure_is_recorded_and_other_urls_complete(self):
        class PartiallyFailingFetcher:
            def __init__(self, repository):
                self.mock_fetcher = MockPageFetcher(repository)

            def fetch(self, url):
                if url.endswith("/unavailable"):
                    raise OSError("synthetic fetch failure")
                return self.mock_fetcher.fetch(url)

        provider = MockSearchProvider(
            [
                search_result("https://example.test/available"),
                search_result("https://example.test/unavailable"),
            ]
        )
        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            fetcher=PartiallyFailingFetcher(self.repository),
            analyzer=mock_analysis,
        )

        job = orchestrator.run("synthetic target")

        self.assertEqual(job.status, CollectionStatus.COMPLETED)
        self.assertEqual(job.statistics["urls_processed"], 2)
        self.assertEqual(job.statistics["urls_failed"], 1)
        self.assertEqual(job.statistics["evidence_created"], 1)
        self.assertIn(
            "FETCH_FAILED",
            [event["event"] for event in self.repository.events],
        )
        self.assertTrue(self.repository.verify_event_log())

    def test_invalid_result_is_recorded_without_failing_job(self):
        class InvalidResultProvider(SearchProvider):
            def search(self, query: str, limit: int = 20) -> list:
                return [{"title": "Missing URL"}]

        provider = InvalidResultProvider()
        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            fetcher=MockPageFetcher(self.repository),
            analyzer=mock_analysis,
        )

        job = orchestrator.run("synthetic target")

        self.assertEqual(job.status, CollectionStatus.COMPLETED)
        self.assertEqual(job.statistics["urls_discovered"], 1)
        self.assertEqual(job.statistics["urls_failed"], 1)
        self.assertIn(
            "SEARCH_RESULT_NORMALIZATION_FAILED",
            [event["event"] for event in self.repository.events],
        )

    def test_validation_failure_preserves_evidence_and_continues(self):
        provider = MockSearchProvider(
            [search_result("https://example.test/validation-failure")]
        )
        orchestrator = CollectionOrchestrator(
            self.repository,
            provider,
            provider_name="mock",
            fetcher=MockPageFetcher(self.repository),
            analyzer=mock_analysis,
        )
        with patch.object(
            orchestrator.validator,
            "validate_evidence",
            return_value={
                "evidence_id": "EV-000001",
                "valid": False,
                "errors": ["synthetic integrity failure"],
            },
        ):
            job = orchestrator.run("synthetic target")

        self.assertEqual(job.status, CollectionStatus.COMPLETED)
        self.assertEqual(job.statistics["evidence_rejected"], 1)
        self.assertEqual(len(job.evidence_ids), 1)
        self.assertIn(job.evidence_ids[0], self.repository.evidence)
        self.assertIn(
            "VALIDATION_FAILED",
            [event["event"] for event in self.repository.events],
        )
        self.assertIn(job.evidence_ids[0], [item["evidence_id"] for item in job.report["evidence"]])

    def test_provider_failure_marks_investigation_failed(self):
        class BrokenProvider(SearchProvider):
            def search(self, query: str, limit: int = 20) -> list:
                raise RuntimeError("synthetic provider failure")

        orchestrator = CollectionOrchestrator(
            self.repository,
            BrokenProvider(),
            provider_name="broken",
            fetcher=MockPageFetcher(self.repository),
        )

        with self.assertRaises(CollectionOrchestrationError):
            orchestrator.run("synthetic target")

        job = next(iter(orchestrator.jobs.values()))
        self.assertEqual(job.status, CollectionStatus.FAILED)
        self.assertIsNotNone(job.completed_at)
        self.assertIn(
            "INVESTIGATION_FAILED",
            [event["event"] for event in self.repository.events],
        )

    def test_cli_investigate_runs_offline_end_to_end(self):
        with tempfile.TemporaryDirectory() as storage:
            output = StringIO()
            with patch(
                "sys.argv",
                [
                    "v5_cli.py",
                    "investigate",
                    "example target",
                    "--provider",
                    "mock",
                    "--limit",
                    "10",
                    "--storage",
                    storage,
                ],
            ), redirect_stdout(output):
                self.assertEqual(v5_cli.main(), 0)

            payload = json.loads(output.getvalue())

        self.assertEqual(payload["job"]["status"], "COMPLETED")
        self.assertEqual(payload["job"]["statistics"]["evidence_created"], 2)
        self.assertIn("findings", payload["report"])


if __name__ == "__main__":
    unittest.main()
