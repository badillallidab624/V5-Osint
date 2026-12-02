"""Immutable normalized search results."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import datetime
from math import isfinite
from typing import Any


@dataclass(frozen=True)
class SearchResult:
    url: str
    title: str
    snippet: str
    source: str
    provider: str
    discovered_at: datetime
    rank: int | None = None
    score: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("url", "title", "snippet", "source", "provider"):
            value = getattr(self, field_name)
            if not isinstance(value, str):
                raise TypeError(f"{field_name} must be a string")
        if not self.url.strip():
            raise ValueError("url must be non-empty")
        if not self.provider.strip():
            raise ValueError("provider must be non-empty")
        if not isinstance(self.discovered_at, datetime):
            raise TypeError("discovered_at must be a datetime")
        if self.discovered_at.tzinfo is None or self.discovered_at.utcoffset() is None:
            raise ValueError("discovered_at must include a timezone")
        if self.rank is not None and (
            isinstance(self.rank, bool)
            or not isinstance(self.rank, int)
            or self.rank < 1
        ):
            raise ValueError("rank must be a positive integer or None")
        if self.score is not None and (
            isinstance(self.score, bool)
            or not isinstance(self.score, (int, float))
            or not isfinite(self.score)
        ):
            raise ValueError("score must be a finite number or None")
        if not isinstance(self.metadata, dict):
            raise TypeError("metadata must be a dictionary")

        object.__setattr__(self, "metadata", deepcopy(self.metadata))

    def as_mapping(self) -> dict[str, Any]:
        """Return the legacy orchestration fields without exposing metadata state."""
        return {
            "url": self.url,
            "title": self.title,
            "snippet": self.snippet,
            "source": self.source,
        }
