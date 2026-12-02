"""Brave provider placeholder; no API credential or network client is configured."""

from .base import SearchProvider, validate_search_request
from .exceptions import ProviderNotImplementedError
from .models import SearchResult


class BraveProvider(SearchProvider):
    name = "brave"

    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        validate_search_request(query, limit)
        raise ProviderNotImplementedError(
            "Brave search is not configured; no network request was made"
        )


BraveSearchProvider = BraveProvider
