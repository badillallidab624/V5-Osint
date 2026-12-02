"""Record integrity and linkage checks.

These checks do not validate or invalidate evidence as truth. They only verify
that preserved repository records are complete, internally linked, hashed,
and schema-compatible.
"""

from __future__ import annotations

from repository.api import Repository
from schema.evidence_v1 import EVIDENCE_V1
from schema.finding_v1 import FINDING_V1
from schema import missing_required_fields


class EvidenceValidation:
    """Preservation and citation integrity checks, never truth judgments."""
    def __init__(self, repository: Repository) -> None:
        self.repository = repository

    def validate_evidence(self, evidence_id: str) -> dict:
        if evidence_id not in self.repository.evidence:
            return {"evidence_id": evidence_id, "valid": False, "errors": ["Evidence does not exist"]}

        errors: list[str] = []
        record = self.repository.get_evidence(evidence_id)
        missing_fields = missing_required_fields(record, EVIDENCE_V1)
        if missing_fields:
            errors.append(f"Required schema fields missing: {', '.join(missing_fields)}")
        if not record.get("source_url"):
            errors.append("Source URL missing")
        if not record.get("source_type"):
            errors.append("Source type missing")
        if not record.get("collector"):
            errors.append("Collector missing")
        if not record.get("collected_at"):
            errors.append("Collection timestamp missing")
        if not record.get("hash"):
            errors.append("Hash missing")
        if not isinstance(record.get("content"), str):
            errors.append("Evidence content missing or invalid")
        elif record.get("hash") and not self.repository.verify_evidence(evidence_id):
            errors.append("SHA-256 hash mismatch")
        if record.get("schema_version") != EVIDENCE_V1["schema_version"]:
            errors.append("Unsupported evidence schema")

        return {
            "evidence_id": evidence_id,
            "valid": not errors,
            "errors": errors,
        }

    def validate_finding(self, finding_id: str) -> dict:
        if finding_id not in self.repository.findings:
            return {"finding_id": finding_id, "valid": False, "errors": ["Finding does not exist"]}

        errors: list[str] = []
        finding = self.repository.get_finding(finding_id)
        missing_fields = missing_required_fields(finding, FINDING_V1)
        if missing_fields:
            errors.append(f"Required schema fields missing: {', '.join(missing_fields)}")
        if not finding.get("claim"):
            errors.append("Claim missing")
        evidence_ids = finding.get("evidence_ids")
        if not isinstance(evidence_ids, list):
            errors.append("Evidence citations must be a list")
            evidence_ids = []
        if not evidence_ids:
            errors.append("No evidence citations")
        for evidence_id in evidence_ids:
            if evidence_id not in self.repository.evidence:
                errors.append(f"Cited evidence does not exist: {evidence_id}")
        if finding.get("schema_version") != FINDING_V1["schema_version"]:
            errors.append("Unsupported finding schema")

        return {
            "finding_id": finding_id,
            "valid": not errors,
            "errors": errors,
        }
