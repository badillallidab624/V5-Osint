"""Abstract search-only provider contract."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .models import SearchResult


def validate_search_request(query: str, limit: int) -> None:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer")


class SearchProvider(ABC):
    """A provider only discovers and normalizes results; it never stores them."""

    name = "search_provider"

    @abstractmethod
    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        """Return normalized results without accessing repository or analysis APIs."""
