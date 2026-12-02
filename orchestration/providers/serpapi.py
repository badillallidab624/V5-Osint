"""SerpAPI provider placeholder; no credential or network client is configured."""

from .base import SearchProvider, validate_search_request
from .exceptions import ProviderNotImplementedError
from .models import SearchResult


class SerpAPIProvider(SearchProvider):
    name = "serpapi"

    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        validate_search_request(query, limit)
        raise ProviderNotImplementedError(
            "SerpAPI search is not configured; no network request was made"
        )


SerpApiProvider = SerpAPIProvider
