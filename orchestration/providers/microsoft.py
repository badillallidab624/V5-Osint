"""Microsoft search provider placeholder; no live integration is configured."""

from .base import SearchProvider, validate_search_request
from .exceptions import ProviderNotImplementedError
from .models import SearchResult


class MicrosoftProvider(SearchProvider):
    name = "microsoft"

    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        validate_search_request(query, limit)
        raise ProviderNotImplementedError(
            "Microsoft search is not configured; no network request was made"
        )


MicrosoftSearchProvider = MicrosoftProvider
