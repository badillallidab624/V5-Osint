"""Common Crawl provider placeholder; no index client is configured."""

from .base import SearchProvider, validate_search_request
from .exceptions import ProviderNotImplementedError
from .models import SearchResult


class CommonCrawlProvider(SearchProvider):
    name = "commoncrawl"

    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        validate_search_request(query, limit)
        raise ProviderNotImplementedError(
            "Common Crawl search is not configured; no network request was made"
        )
