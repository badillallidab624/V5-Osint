import hashlib
import json
import tempfile
import unittest
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from collector.fetcher import PageFetcher
from repository import Repository
from repository import __version__
from reporting.report import evidence_report
from validation.evidence_validation import EvidenceValidation
from analysis.timeline import build_timeline
from analysis.network import build_network
from analysis.analytical_products import create_analytical_product
from analysis.lm_studio import analyze_evidence
from schema import validate_versioned_record


class RepositoryTest(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.repository = Repository(Path(self.tempdir.name))

    def tearDown(self):
        self.tempdir.cleanup()

    def test_evidence_finding_annotation_classification_and_replay(self):
        self.assertEqual(__version__, "v5")
        evidence_id = self.repository.add_evidence(
            content="The county filing lists a subject as treasurer.",
            source_url="https://example.test/filing",
            source_type="web_page",
            collector="test_collector",
        )
        self.assertEqual(evidence_id, "EV-000001")
        self.assertTrue(self.repository.verify_evidence(evidence_id))

        finding_id = self.repository.add_finding(
            claim="Subject listed as treasurer",
            evidence_ids=[evidence_id],
        )
        self.repository.classify_finding(finding_id, "SUPPORTED")
        self.repository.classify_finding(finding_id, "CORROBORATED")

        annotation_id = self.repository.add_annotation(
            target_id=finding_id,
            author="AN-001",
            text="Confirmed against county filing.",
        )
        self.assertEqual(annotation_id, "ANNO-000001")
        self.assertEqual(
            self.repository.get_finding_history(finding_id),
            ["SUPPORTED", "CORROBORATED"],
        )
        self.assertEqual(
            self.repository.get_annotations(finding_id)[0]["author"],
            "AN-001",
        )

        replayed = Repository(Path(self.tempdir.name))
        self.assertTrue(replayed.verify_evidence(evidence_id))
        self.assertEqual(
            replayed.get_finding_history(finding_id),
            ["SUPPORTED", "CORROBORATED"],
        )

    def test_unknown_resolution_and_retirement(self):
        unknown_id = self.repository.add_unknown("Current employer")
        evidence_id = self.repository.add_evidence(
            content="The employer is Example Company.",
            source_url="https://example.test/employer",
            source_type="web_page",
            collector="test_collector",
        )
        self.repository.resolve_unknown(unknown_id, evidence_id)
        self.assertEqual(self.repository.list_unknowns()[0]["status"], "RESOLVED")

        self.repository.retire_record(evidence_id, "A better authenticated copy was collected")
        self.assertIn(evidence_id, self.repository.retired)
        self.assertIn("EV-", evidence_id)

    def test_event_chain_and_duplicate_detection(self):
        first = "<html><body>Exact evidence</body></html>"
        evidence_id = self.repository.add_evidence(
            first,
            "https://example.test/exact",
            "web_page",
            "test",
        )
        self.assertTrue(self.repository.verify_event_log())
        self.assertEqual(self.repository.find_duplicate_evidence(first), [evidence_id])

    def test_event_chain_detects_event_id_changes(self):
        self.repository.add_evidence(
            "Immutable event identity",
            "https://example.test/event",
            "web_page",
            "test",
        )
        self.assertTrue(self.repository.verify_event_log())

        self.repository.events[0]["event_id"] = "rewritten-event-id"

        self.assertFalse(self.repository.verify_event_log())

    def test_legacy_event_hashes_remain_verifiable(self):
        unsigned = {
            "event": "LegacyEvent",
            "record_id": "RECORD-1",
            "repository_version": "v5",
            "timestamp": "2026-01-01T00:00:00+00:00",
            "payload": {},
            "previous_hash": "0" * 64,
        }
        legacy_event = {
            "event_id": "legacy-event",
            **unsigned,
            "event_hash": hashlib.sha256(
                json.dumps(unsigned, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest(),
        }
        self.repository.events.append(legacy_event)

        self.assertTrue(self.repository.verify_event_log())

    def test_page_fetcher_stores_raw_html_before_parsed_text(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                body = b"<html><body><h1>Preserved &amp;amp; literally</h1></body></html>"
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            fetcher = PageFetcher(self.repository)
            evidence_id, parsed_text = fetcher.fetch(
                f"http://127.0.0.1:{server.server_port}/record"
            )
            record = self.repository.get_evidence(evidence_id)
            self.assertIn("Preserved &amp; literally", parsed_text)
            self.assertIn(
                "<h1>Preserved &amp;amp; literally</h1>",
                record["content"],
            )
            self.assertIn("raw_base64", record["metadata"])
            self.assertTrue(self.repository.verify_evidence(evidence_id))
            self.assertTrue(self.repository.verify_event_log())
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_validation_and_report_keep_unknowns_and_contradictions_visible(self):
        evidence_id = self.repository.add_evidence(
            "County record",
            "https://example.test/counties",
            "public_record",
            "test",
        )
        finding_id = self.repository.add_finding("Treasure title", [evidence_id])
        self.repository.add_classification(finding_id, "CONTRADICTED", "AN-001")
        unknown_id = self.repository.add_unknown("Current role")

        evidence_validation = EvidenceValidation(self.repository)
        self.assertTrue(evidence_validation.validate_evidence(evidence_id)["valid"])
        self.assertTrue(evidence_validation.validate_finding(finding_id)["valid"])

        report = evidence_report(self.repository)
        self.assertEqual(len(report["contradictions"]), 1)
        self.assertEqual(report["unknowns"][0]["unknown_id"], unknown_id)

    def test_timeline_network_and_analytical_product(self):
        evidence_id = self.repository.add_evidence(
            "Timeline record",
            "https://example.test/timeline",
            "web_page",
            "test",
        )
        finding_id = self.repository.add_finding("Timeline finding", [evidence_id])
        timeline = build_timeline(self.repository)
        network = build_network(self.repository)

        self.assertEqual(timeline[0]["evidence_id"], evidence_id)
        self.assertTrue(any(node["id"] == finding_id for node in network["nodes"]))
        self.assertTrue(
            any(edge["relationship"] == "SUPPORTED_BY" for edge in network["edges"])
        )

        annotation_id = create_analytical_product(
            self.repository,
            product_type="RiskAssessment",
            evidence_ids=[evidence_id],
            analyst="AN-001",
            text="Evidence-derived risk observation.",
        )
        annotations = self.repository.get_annotations(evidence_id)
        self.assertTrue(any(item["annotation_id"] == annotation_id for item in annotations))

    def test_append_only_verification_record(self):
        supporting_id = self.repository.add_evidence(
            "Independent evidence one",
            "https://example.test/one",
            "public_record",
            "test",
        )
        second_id = self.repository.add_evidence(
            "Independent evidence two",
            "https://example.test/two",
            "public_record",
            "test",
        )
        finding_id = self.repository.add_finding(
            "Directly supported claim",
            [supporting_id, second_id],
        )

        verification_id = self.repository.add_verification(
            target_record=finding_id,
            verification_status="SUPPORTED",
            verified_by="AN-001",
            supporting_evidence=[supporting_id, second_id],
            contradicting_evidence=[],
            unknown_dependencies=[],
            reasoning_summary="Claim is directly supported by two independent evidence records.",
            confidence="HIGH",
            parent_verification=None,
        )

        verifications = self.repository.get_verifications(finding_id)
        self.assertEqual(verification_id, "VER-000001")
        self.assertEqual(verifications[0]["verification_status"], "SUPPORTED")
        self.assertEqual(verifications[0]["confidence"], "HIGH")
        self.assertTrue(self.repository.verify_event_log())

    def test_target_manifest_and_collection_event(self):
        manifest_id = self.repository.add_target_manifest(
            [
                {
                    "target_id": "TGT-000001",
                    "type": "PERSON",
                    "display_name": "Example Person",
                    "aliases": ["Example P"],
                }
            ],
            submitted_by="Administrator",
        )
        manifest = self.repository.get_target_manifest(manifest_id)
        self.assertEqual(manifest["manifest_id"], "MAN-000001")
        self.assertEqual(manifest["targets"][0]["type"], "PERSON")

        collection_event_id = self.repository.record_collection_event(
            event_type="SEARCH_EXECUTED",
            collector="search_adapter_v1",
            query="Example Person",
            result_count=42,
        )
        events = self.repository.get_collection_events()
        self.assertEqual(collection_event_id, "COL-000001")
        self.assertEqual(events[0]["event_type"], "SEARCH_EXECUTED")
        self.assertEqual(events[0]["result_count"], 42)
        self.assertTrue(self.repository.verify_event_log())

    def test_search_query_links_manifest_and_target(self):
        manifest_id = self.repository.add_target_manifest(
            [
                {
                    "target_id": "TGT-000001",
                    "type": "PERSON",
                    "display_name": "Example Person",
                    "aliases": [],
                }
            ]
        )
        query_id = self.repository.add_search_query(
            manifest_id=manifest_id,
            target_id="TGT-000001",
            query_text="Example Person",
            collector="search_adapter_v1",
        )
        query = self.repository.get_search_query(query_id)
        self.assertEqual(query_id, "QRY-000001")
        self.assertEqual(query["manifest_id"], manifest_id)
        self.assertEqual(query["target_id"], "TGT-000001")
        self.assertEqual(query["collector"], "search_adapter_v1")
        self.assertTrue(self.repository.verify_event_log())

    def test_evidence_link_links_query_event_and_evidence(self):
        manifest_id = self.repository.add_target_manifest(
            [{
                "target_id": "TGT-000001",
                "type": "PERSON",
                "display_name": "Example Person",
                "aliases": [],
            }]
        )
        query_id = self.repository.add_search_query(
            manifest_id,
            "TGT-000001",
            "Example Person",
        )
        collection_event_id = self.repository.record_collection_event(
            event_type="COLLECTION_INGESTED",
            collector="search_adapter_v1",
            record_id=query_id,
            evidence_ids=[],
        )
        evidence_id = self.repository.add_evidence(
            "Example collected record",
            "https://example.test/record",
            "web_page",
            "search_adapter_v1",
        )

        link_id = self.repository.add_evidence_link(
            query_id=query_id,
            collection_event_id=collection_event_id,
            evidence_id=evidence_id,
        )
        link = self.repository.get_evidence_link(link_id)
        self.assertEqual(link_id, "EL-000001")
        self.assertEqual(link["query_id"], query_id)
        self.assertEqual(link["collection_event_id"], collection_event_id)
        self.assertEqual(link["evidence_id"], evidence_id)
        self.assertTrue(self.repository.verify_event_log())

    def test_evidence_link_rejects_collection_event_from_another_query(self):
        manifest_id = self.repository.add_target_manifest(
            [{
                "target_id": "TGT-000001",
                "type": "PERSON",
                "display_name": "Example Person",
                "aliases": [],
            }]
        )
        first_query = self.repository.add_search_query(
            manifest_id,
            "TGT-000001",
            "first query",
        )
        second_query = self.repository.add_search_query(
            manifest_id,
            "TGT-000001",
            "second query",
        )
        collection_event_id = self.repository.record_collection_event(
            event_type="COLLECTION_INGESTED",
            collector="search_adapter_v1",
            record_id=second_query,
        )
        evidence_id = self.repository.add_evidence(
            "Collected evidence",
            "https://example.test/record",
            "web_page",
            "search_adapter_v1",
        )

        with self.assertRaisesRegex(ValueError, "not associated with query"):
            self.repository.add_evidence_link(
                first_query,
                collection_event_id,
                evidence_id,
            )

    def test_annotation_can_be_retired_by_its_record_id(self):
        evidence_id = self.repository.add_evidence(
            "Evidence",
            "https://example.test/evidence",
            "web_page",
            "test",
        )
        annotation_id = self.repository.add_annotation(
            evidence_id,
            "AN-001",
            "An appended observation.",
        )

        event = self.repository.retire_record(annotation_id, "No longer current")

        self.assertEqual(event["record_id"], annotation_id)

    def test_report_and_network_include_analysis_records_and_unknown_nodes(self):
        evidence_id = self.repository.add_evidence(
            "Evidence",
            "https://example.test/evidence",
            "web_page",
            "test",
        )
        finding_id = self.repository.add_finding("A finding", [evidence_id])
        unknown_id = self.repository.add_unknown("Current employer")
        annotation_id = self.repository.add_annotation(
            evidence_id,
            "AN-001",
            "Evidence-linked analysis.",
        )
        verification_id = self.repository.add_verification(
            target_record=finding_id,
            verification_status="UNVERIFIED",
            verified_by="AN-001",
        )
        self.repository.add_relationship(evidence_id, unknown_id, "RAISES_QUESTION")

        report = evidence_report(self.repository)

        self.assertIn(
            annotation_id,
            [item["annotation_id"] for item in report["annotations"]],
        )
        self.assertIn(
            verification_id,
            [item["verification_id"] for item in report["verifications"]],
        )
        self.assertIn(
            unknown_id,
            [node["id"] for node in report["network"]["nodes"]],
        )

    def test_validation_reports_missing_schema_fields(self):
        evidence_id = self.repository.add_evidence(
            "Evidence",
            "https://example.test/evidence",
            "web_page",
            "test",
        )
        self.repository.evidence[evidence_id].pop("source_url")

        result = EvidenceValidation(self.repository).validate_evidence(evidence_id)

        self.assertFalse(result["valid"])
        self.assertTrue(
            any("Required schema fields missing: source_url" in error for error in result["errors"])
        )

    def test_append_rejects_incomplete_versioned_record(self):
        with self.assertRaisesRegex(ValueError, "v5/evidence/1 record is missing"):
            self.repository._append_event(
                "EvidenceCreated",
                "EV-000001",
                {"schema_version": "v5/evidence/1"},
            )

        with self.assertRaisesRegex(ValueError, "v5/finding/1 record is missing"):
            validate_versioned_record({"schema_version": "v5/finding/1"})
        self.assertEqual(self.repository.events, [])

    def test_analysis_rejects_empty_evidence_inputs(self):
        with self.assertRaisesRegex(ValueError, "At least one evidence ID"):
            analyze_evidence(self.repository, [], "Summarize")

        with self.assertRaisesRegex(ValueError, "At least one evidence ID"):
            create_analytical_product(
                self.repository,
                product_type="RiskAssessment",
                evidence_ids=[],
                analyst="AN-001",
                text="No evidence.",
            )


if __name__ == "__main__":
    unittest.main()
