"""Deterministic synthetic provider with no network access."""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any

from ..exceptions import InvalidSearchResultError
from .base import SearchProvider, validate_search_request
from .models import SearchResult


_FIXTURE_DISCOVERED_AT = datetime(2026, 1, 1, tzinfo=timezone.utc)


class MockSearchProvider(SearchProvider):
    name = "mock"

    def __init__(
        self,
        results: (
            list[SearchResult | Mapping[str, Any]]
            | Mapping[str, list[SearchResult | Mapping[str, Any]]]
            | None
        ) = None,
    ) -> None:
        self._results = deepcopy(results)

    def _normalize(self, result: SearchResult | Mapping[str, Any], index: int) -> SearchResult:
        if isinstance(result, SearchResult):
            return result
        if not isinstance(result, Mapping):
            raise InvalidSearchResultError("Mock results must be mappings or SearchResult values")

        required = ("url", "title", "snippet")
        missing = [field for field in required if field not in result]
        if missing:
            raise InvalidSearchResultError(
                f"Mock result is missing required fields: {', '.join(missing)}"
            )
        try:
            return SearchResult(
                url=result["url"],
                title=result["title"],
                snippet=result["snippet"],
                source=result.get("source", "mock"),
                provider=result.get("provider", self.name),
                discovered_at=result.get("discovered_at", _FIXTURE_DISCOVERED_AT),
                rank=result.get("rank", index + 1),
                score=result.get("score"),
                metadata=result.get("metadata", {}),
            )
        except (TypeError, ValueError) as exc:
            raise InvalidSearchResultError(f"Invalid mock search result: {exc}") from exc

    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        validate_search_request(query, limit)

        if isinstance(self._results, Mapping):
            results = self._results.get(query, [])
        elif self._results is not None:
            results = self._results
        else:
            results = [
                {
                    "title": "Synthetic record one",
                    "url": "https://example.test/records/one/?b=2&a=1#fixture",
                    "snippet": f"Offline synthetic result for {query}",
                    "source": "mock",
                },
                {
                    "title": "Duplicate synthetic record one",
                    "url": "https://EXAMPLE.test/records/one?a=1&b=2",
                    "snippet": f"Duplicate offline result for {query}",
                    "source": "mock",
                },
                {
                    "title": "Synthetic record two",
                    "url": "https://example.test/records/two/",
                    "snippet": f"Second offline synthetic result for {query}",
                    "source": "mock",
                },
            ]

        if not isinstance(results, list):
            raise InvalidSearchResultError("Mock provider results must be a list")
        return [self._normalize(result, index) for index, result in enumerate(results[:limit])]
