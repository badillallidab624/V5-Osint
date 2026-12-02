"""Standardized search result provider interface."""

from abc import ABC, abstractmethod
from typing import TypedDict


class SearchResult(TypedDict):
    title: str
    url: str
    snippet: str
    source: str


class SearchProvider(ABC):
    @abstractmethod
    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        """Return standardized search results without modifying or interpreting evidence."""
