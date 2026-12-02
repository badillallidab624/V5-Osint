"""Small v5 operational entry point."""

from __future__ import annotations

import argparse
import json

from config.settings import settings
from orchestration import (
    CollectionOrchestrator,
    MockPageFetcher,
    MockSearchProvider,
    ProviderRegistry,
    mock_analysis,
)
from preflight import check_lm_studio
from reporting.report import evidence_report
from repository.api import Repository
from validation.evidence_validation import EvidenceValidation


def main() -> int:
    parser = argparse.ArgumentParser(description="Evidence-first v5 repository")
    parser.add_argument("--storage", default=settings.repository_dir)
    parser.add_argument("--report", action="store_true")
    parser.add_argument("--verify-all", action="store_true")
    parser.add_argument("--timeline", action="store_true")
    parser.add_argument("--network", action="store_true")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("command", nargs="?", choices=["investigate"])
    parser.add_argument("target", nargs="?")
    parser.add_argument("--provider", default="mock")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()

    if args.preflight:
        check_lm_studio()
        print("LM Studio preflight: READY")

    repository = Repository(args.storage)
    validator = EvidenceValidation(repository)

    if args.command == "investigate":
        if not args.target:
            parser.error("investigate requires a target")
        providers = ProviderRegistry()
        providers.register("mock", MockSearchProvider())
        try:
            provider = providers.get(args.provider)
        except LookupError as exc:
            parser.error(str(exc))

        orchestrator = CollectionOrchestrator(
            repository,
            provider,
            provider_name=args.provider,
            fetcher=MockPageFetcher(repository),
            analyzer=mock_analysis,
        )
        job = orchestrator.run(args.target, limit=args.limit)
        print(
            json.dumps(
                {"job": job.to_dict(), "report": job.report},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.verify_all:
        evidence_results = [
            validator.validate_evidence(evidence_id)
            for evidence_id in repository.evidence
        ]
        finding_results = [
            validator.validate_finding(finding_id)
            for finding_id in repository.findings
        ]
        print(
            {
                "event_log_valid": repository.verify_event_log(),
                "evidence": evidence_results,
                "findings": finding_results,
            }
        )

    if args.report:
        print(evidence_report(repository))
    if args.timeline:
        from analysis.timeline import build_timeline
        print(build_timeline(repository))
    if args.network:
        from analysis.network import build_network
        print(build_network(repository))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
