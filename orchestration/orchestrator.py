"""Connect search, collection, validation, analysis, and report projections."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from uuid import uuid4

from analysis.analytical_products import create_analytical_product
from analysis.network import build_network as project_network
from analysis.timeline import build_timeline as project_timeline
from collector.fetcher import PageFetcher
from reporting.report import evidence_report
from repository.api import Repository
from validation.evidence_validation import EvidenceValidation

from .collection_job import CollectionJob, CollectionStatus, new_job_id
from .exceptions import CollectionOrchestrationError, InvalidSearchResultError
from .providers.base import SearchProvider
from .providers.mock import MockSearchProvider
from .providers.models import SearchResult


FetchFunction = Callable[[str], tuple[str, str]]
AnalysisFunction = Callable[[Repository, list[str], str], str]


def canonicalize_url(url: str) -> str:
    """Normalize URL variants used for result deduplication."""
    if not isinstance(url, str) or not url.strip():
        raise InvalidSearchResultError("Search result URL must be a non-empty string")
    try:
        parts = urlsplit(url.strip())
        hostname = parts.hostname
        port = parts.port
    except ValueError as exc:
        raise InvalidSearchResultError(f"Invalid search result URL: {url}") from exc

    scheme = parts.scheme.lower()
    if scheme not in {"http", "https"} or not hostname or parts.username or parts.password:
        raise InvalidSearchResultError(f"Unsupported search result URL: {url}")

    hostname = hostname.lower()
    if ":" in hostname:
        hostname = f"[{hostname}]"
    if port is not None and not (
        (scheme == "http" and port == 80)
        or (scheme == "https" and port == 443)
    ):
        hostname = f"{hostname}:{port}"

    path = parts.path.rstrip("/") or "/"
    query = urlencode(sorted(parse_qsl(parts.query, keep_blank_values=True)))
    return urlunsplit((scheme, hostname, path, query, ""))


def _normalize_result(result: Any, default_source: str) -> dict[str, str]:
    if isinstance(result, SearchResult):
        result = result.as_mapping()
    if not isinstance(result, Mapping):
        raise InvalidSearchResultError("Search provider results must be mappings")
    url = canonicalize_url(result.get("url"))
    title = result.get("title", "")
    snippet = result.get("snippet", "")
    source = result.get("source", default_source)
    if not all(isinstance(value, str) for value in (title, snippet, source)):
        raise InvalidSearchResultError("Search result text fields must be strings")
    return {"url": url, "title": title, "snippet": snippet, "source": source}


class MockPageFetcher:
    """Persist deterministic fixture pages without making network requests."""

    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def fetch(self, url: str) -> tuple[str, str]:
        html = (
            "<html><body><h1>Synthetic mock page</h1>"
            f"<p>Fixture content for {url}</p></body></html>"
        )
        evidence_id = self.repository.add_evidence(
            content=html,
            source_url=url,
            source_type="mock_web_page",
            collector="mock_fetcher",
            metadata={"fixture": True},
        )
        self.repository.record_event(
            "PAGE_FETCHED",
            evidence_id,
            {"requested_url": url, "final_url": url, "mock": True},
        )
        return evidence_id, f"Synthetic mock page\nFixture content for {url}"


def mock_analysis(repository: Repository, evidence_ids: list[str], query: str) -> str:
    del repository, evidence_ids, query
    return "Synthetic offline analysis fixture; no real-world conclusion is asserted."


class CollectionOrchestrator:
    def __init__(
        self,
        repository: Repository,
        provider: SearchProvider,
        *,
        provider_name: str = "search_provider",
        fetcher: FetchFunction | PageFetcher | MockPageFetcher | None = None,
        analyzer: AnalysisFunction | None = None,
    ) -> None:
        self.repository = repository
        self.provider = provider
        self.provider_name = provider_name
        if fetcher is None:
            if isinstance(provider, MockSearchProvider):
                self.fetch_page = MockPageFetcher(repository).fetch
            else:
                self.fetch_page = PageFetcher(repository).fetch
        elif callable(fetcher):
            self.fetch_page = fetcher
        else:
            self.fetch_page = fetcher.fetch
        self.analyzer = analyzer
        self.validator = EvidenceValidation(repository)
        self.jobs: dict[str, CollectionJob] = {}

    def _transition(self, job: CollectionJob, status: CollectionStatus) -> None:
        previous_status = job.status.value
        job.transition(status)
        self.repository.record_event(
            "COLLECTION_STATUS_CHANGED",
            job.query_id,
            {
                "job_id": job.job_id,
                "from_status": previous_status,
                "to_status": job.status.value,
            },
        )

    def create_investigation(self, target: str) -> CollectionJob:
        if not isinstance(target, str) or not target.strip():
            raise ValueError("target must be a non-empty string")

        job_id = new_job_id()
        target_id = f"TGT-{uuid4().hex}"
        manifest_id = self.repository.add_target_manifest(
            [{
                "target_id": target_id,
                "type": "SEARCH_QUERY",
                "display_name": target.strip(),
                "aliases": [],
            }],
            submitted_by="collection_orchestrator",
        )
        query_id = self.repository.add_search_query(
            manifest_id=manifest_id,
            target_id=target_id,
            query_text=target.strip(),
            collector=self.provider_name,
        )
        job = CollectionJob(
            job_id=job_id,
            query_id=query_id,
            target=target.strip(),
            manifest_id=manifest_id,
        )
        job.statistics["records_created"] = 3
        self.jobs[job.job_id] = job
        self.repository.record_event(
            "QUERY_CREATED",
            query_id,
            {
                "job_id": job_id,
                "manifest_id": manifest_id,
                "target_id": target_id,
                "query": job.target,
                "status": job.status.value,
            },
        )
        return job

    def discover(self, job: CollectionJob, limit: int = 20) -> list[dict[str, str]]:
        if not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")
        self._transition(job, CollectionStatus.SEARCHING)
        self.repository.record_event(
            "SEARCH_STARTED",
            job.query_id,
            {"job_id": job.job_id, "limit": limit, "provider": self.provider_name},
        )
        results = self.provider.search(job.target, limit)
        if not isinstance(results, list):
            raise InvalidSearchResultError("Search provider must return a list")
        job.statistics["urls_discovered"] = len(results)

        normalized: dict[str, dict[str, str]] = {}
        for index, result in enumerate(results):
            try:
                item = _normalize_result(result, self.provider_name)
            except InvalidSearchResultError as exc:
                job.statistics["urls_failed"] += 1
                self.repository.record_event(
                    "SEARCH_RESULT_NORMALIZATION_FAILED",
                    job.query_id,
                    {"job_id": job.job_id, "result_index": index, "error": str(exc)},
                )
                continue

            duplicate_of = normalized.get(item["url"])
            self.repository.record_event(
                "SEARCH_RESULT_DISCOVERED",
                job.query_id,
                {
                    "job_id": job.job_id,
                    "result_index": index,
                    **item,
                    "duplicate": duplicate_of is not None,
                },
            )
            if duplicate_of is None:
                normalized[item["url"]] = item

        job.discovered_results = list(normalized.values())
        self.repository.record_event(
            "SEARCH_COMPLETED",
            job.query_id,
            {
                "job_id": job.job_id,
                "urls_discovered": job.statistics["urls_discovered"],
                "unique_urls": len(job.discovered_results),
            },
        )
        return list(job.discovered_results)

    def collect(self, job: CollectionJob) -> list[str]:
        self._transition(job, CollectionStatus.FETCHING)
        for result in job.discovered_results:
            url = result["url"]
            job.statistics["urls_processed"] += 1
            self.repository.record_event(
                "FETCH_STARTED",
                job.query_id,
                {"job_id": job.job_id, "url": url},
            )
            try:
                evidence_id, _parsed_text = self.fetch_page(url)
                if evidence_id not in self.repository.evidence:
                    raise ValueError(f"Fetcher returned unknown evidence ID: {evidence_id}")
            except Exception as exc:
                job.statistics["urls_failed"] += 1
                self.repository.record_event(
                    "FETCH_FAILED",
                    job.query_id,
                    {
                        "job_id": job.job_id,
                        "url": url,
                        "error_type": type(exc).__name__,
                        "error": str(exc),
                    },
                )
                self.repository.record_collection_event(
                    event_type="COLLECTION_FAILED",
                    collector=self.provider_name,
                    record_id=job.query_id,
                    query=job.target,
                    metadata={"url": url, "error_type": type(exc).__name__},
                )
                job.statistics["records_created"] += 1
                continue

            job.evidence_ids.append(evidence_id)
            job.statistics["evidence_created"] += 1
            job.statistics["records_created"] += 1
            collection_event_id = self.repository.record_collection_event(
                event_type="COLLECTION_INGESTED",
                collector=self.provider_name,
                record_id=job.query_id,
                query=job.target,
                result_count=1,
                evidence_ids=[evidence_id],
                metadata={"url": url},
            )
            job.statistics["records_created"] += 1
            self.repository.add_evidence_link(
                query_id=job.query_id,
                collection_event_id=collection_event_id,
                evidence_id=evidence_id,
            )
            job.statistics["records_created"] += 1
            self.repository.record_event(
                "FETCH_COMPLETED",
                job.query_id,
                {"job_id": job.job_id, "url": url, "evidence_id": evidence_id},
            )
        return list(job.evidence_ids)

    def validate(self, job: CollectionJob) -> list[dict[str, Any]]:
        self._transition(job, CollectionStatus.VALIDATING)
        for evidence_id in job.evidence_ids:
            self.repository.record_event(
                "VALIDATION_STARTED",
                job.query_id,
                {"job_id": job.job_id, "evidence_id": evidence_id},
            )
            try:
                result = self.validator.validate_evidence(evidence_id)
            except Exception as exc:
                result = {
                    "evidence_id": evidence_id,
                    "valid": False,
                    "errors": [f"{type(exc).__name__}: {exc}"],
                }
            job.validation_results.append(result)
            if result["valid"]:
                job.validated_evidence_ids.append(evidence_id)
                self.repository.record_event(
                    "VALIDATION_COMPLETED",
                    job.query_id,
                    {"job_id": job.job_id, "evidence_id": evidence_id, "valid": True},
                )
            else:
                job.statistics["evidence_rejected"] += 1
                self.repository.record_event(
                    "VALIDATION_FAILED",
                    job.query_id,
                    {
                        "job_id": job.job_id,
                        "evidence_id": evidence_id,
                        "errors": result["errors"],
                    },
                )
        return list(job.validation_results)

    def store(self, job: CollectionJob) -> list[str]:
        self._transition(job, CollectionStatus.STORING)
        for result in job.validation_results:
            self.repository.record_event(
                "EVIDENCE_STORED",
                job.query_id,
                {
                    "job_id": job.job_id,
                    "evidence_id": result["evidence_id"],
                    "validation_valid": result["valid"],
                },
            )
        return list(job.evidence_ids)

    def analyze(self, job: CollectionJob) -> list[str]:
        self._transition(job, CollectionStatus.ANALYZING)
        self.repository.record_event(
            "ANALYSIS_STARTED",
            job.query_id,
            {
                "job_id": job.job_id,
                "evidence_ids": list(job.validated_evidence_ids),
            },
        )
        if self.analyzer and job.validated_evidence_ids:
            analysis_text = self.analyzer(
                self.repository,
                list(job.validated_evidence_ids),
                job.target,
            )
            if analysis_text:
                annotation_id = create_analytical_product(
                    self.repository,
                    product_type="OSINTAnalysis",
                    evidence_ids=list(job.validated_evidence_ids),
                    analyst="collection_orchestrator",
                    text=analysis_text,
                )
                job.analysis_record_ids.append(annotation_id)
                job.statistics["records_created"] += 1
        self.repository.record_event(
            "ANALYSIS_COMPLETED",
            job.query_id,
            {
                "job_id": job.job_id,
                "analysis_record_ids": list(job.analysis_record_ids),
                "skipped": not bool(job.analysis_record_ids),
            },
        )
        return list(job.analysis_record_ids)

    def build_timeline(self, job: CollectionJob) -> list[dict[str, Any]]:
        job.timeline = project_timeline(self.repository)
        self.repository.record_event(
            "TIMELINE_GENERATED",
            job.query_id,
            {"job_id": job.job_id, "event_count": len(job.timeline)},
        )
        return list(job.timeline)

    def build_network(self, job: CollectionJob) -> dict[str, Any]:
        job.network = project_network(self.repository)
        self.repository.record_event(
            "NETWORK_GENERATED",
            job.query_id,
            {
                "job_id": job.job_id,
                "node_count": len(job.network["nodes"]),
                "edge_count": len(job.network["edges"]),
            },
        )
        return job.network

    def generate_report(self, job: CollectionJob) -> dict[str, Any]:
        self._transition(job, CollectionStatus.REPORTING)
        job.report = evidence_report(self.repository, record_id=job.query_id)
        return job.report

    def run(self, target: str, limit: int = 20) -> CollectionJob:
        if not isinstance(limit, int) or limit < 1:
            raise ValueError("limit must be a positive integer")
        job = self.create_investigation(target)
        try:
            self.discover(job, limit)
            self.collect(job)
            self.validate(job)
            self.store(job)
            self.analyze(job)
            self.build_timeline(job)
            self.build_network(job)
            self.generate_report(job)
            self._transition(job, CollectionStatus.COMPLETED)
            self.repository.record_event(
                "INVESTIGATION_COMPLETED",
                job.query_id,
                {
                    "job_id": job.job_id,
                    "statistics": dict(job.statistics),
                    "completed_at": job.completed_at,
                },
            )
            return job
        except Exception as exc:
            previous_status = job.status.value
            job.fail(str(exc))
            if job.status == CollectionStatus.FAILED:
                self.repository.record_event(
                    "COLLECTION_STATUS_CHANGED",
                    job.query_id,
                    {
                        "job_id": job.job_id,
                        "from_status": previous_status,
                        "to_status": job.status.value,
                    },
                )
            self.repository.record_event(
                "INVESTIGATION_FAILED",
                job.query_id,
                {
                    "job_id": job.job_id,
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                    "completed_at": job.completed_at,
                },
            )
            raise CollectionOrchestrationError(
                f"Investigation {job.job_id} failed: {exc}"
            ) from exc
