"""In-memory lifecycle state for one append-only collection investigation."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from .exceptions import InvalidStatusTransitionError


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class CollectionStatus(str, Enum):
    PENDING = "PENDING"
    SEARCHING = "SEARCHING"
    FETCHING = "FETCHING"
    VALIDATING = "VALIDATING"
    STORING = "STORING"
    ANALYZING = "ANALYZING"
    REPORTING = "REPORTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


_ALLOWED_TRANSITIONS = {
    CollectionStatus.PENDING: {CollectionStatus.SEARCHING, CollectionStatus.FAILED},
    CollectionStatus.SEARCHING: {CollectionStatus.FETCHING, CollectionStatus.FAILED},
    CollectionStatus.FETCHING: {CollectionStatus.VALIDATING, CollectionStatus.FAILED},
    CollectionStatus.VALIDATING: {CollectionStatus.STORING, CollectionStatus.FAILED},
    CollectionStatus.STORING: {CollectionStatus.ANALYZING, CollectionStatus.FAILED},
    CollectionStatus.ANALYZING: {CollectionStatus.REPORTING, CollectionStatus.FAILED},
    CollectionStatus.REPORTING: {CollectionStatus.COMPLETED, CollectionStatus.FAILED},
    CollectionStatus.COMPLETED: set(),
    CollectionStatus.FAILED: set(),
}


def new_job_id() -> str:
    return f"JOB-{uuid4().hex}"


@dataclass
class CollectionJob:
    """Track one run; records_created counts persisted domain records, not audit events."""

    job_id: str
    query_id: str
    target: str
    created_at: str = field(default_factory=utc_now)
    started_at: str | None = None
    completed_at: str | None = None
    status: CollectionStatus = CollectionStatus.PENDING
    statistics: dict[str, int] = field(
        default_factory=lambda: {
            "urls_discovered": 0,
            "urls_processed": 0,
            "urls_failed": 0,
            "evidence_created": 0,
            "evidence_rejected": 0,
            "records_created": 0,
        }
    )
    # Validation failures exclude evidence from analysis but never remove it.
    manifest_id: str | None = None
    discovered_results: list[dict[str, str]] = field(default_factory=list)
    evidence_ids: list[str] = field(default_factory=list)
    validated_evidence_ids: list[str] = field(default_factory=list)
    validation_results: list[dict[str, Any]] = field(default_factory=list)
    analysis_record_ids: list[str] = field(default_factory=list)
    timeline: list[dict[str, Any]] = field(default_factory=list)
    network: dict[str, Any] = field(default_factory=dict)
    report: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    def transition(self, status: CollectionStatus) -> None:
        if status not in _ALLOWED_TRANSITIONS[self.status]:
            raise InvalidStatusTransitionError(
                f"Cannot move collection job from {self.status.value} to {status.value}"
            )
        self.status = status
        if status == CollectionStatus.SEARCHING and self.started_at is None:
            self.started_at = utc_now()
        if status in {CollectionStatus.COMPLETED, CollectionStatus.FAILED}:
            self.completed_at = utc_now()

    def fail(self, error: str) -> None:
        if self.status not in {CollectionStatus.COMPLETED, CollectionStatus.FAILED}:
            self.error = error
            self.transition(CollectionStatus.FAILED)

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "query_id": self.query_id,
            "target": self.target,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "completed_at": self.completed_at,
            "status": self.status.value,
            "statistics": dict(self.statistics),
            "manifest_id": self.manifest_id,
            "evidence_ids": list(self.evidence_ids),
            "validated_evidence_ids": list(self.validated_evidence_ids),
            "analysis_record_ids": list(self.analysis_record_ids),
            "error": self.error,
        }
