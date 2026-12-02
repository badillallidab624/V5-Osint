"""Provider contracts and offline implementations for discovery-only search."""

from .base import SearchProvider
from .brave import BraveProvider, BraveSearchProvider
from .commoncrawl import CommonCrawlProvider
from .config import SearXNGConfig
from .exceptions import (
    InvalidSearchResultError,
    ProviderAuthenticationError,
    ProviderConfigurationError,
    ProviderConnectionError,
    ProviderError,
    ProviderNotFoundError,
    ProviderNotImplementedError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderTimeoutError,
)
from .microsoft import MicrosoftProvider, MicrosoftSearchProvider
from .mock import MockSearchProvider
from .models import SearchResult
from .registry import ProviderRegistry
from .searxng import (
    SearXNGProvider,
    SearXNGSearchProvider,
    SearXNGTransport,
    SearXNGTransportResponse,
)
from .serpapi import SerpAPIProvider, SerpApiProvider

__all__ = [
    "BraveProvider",
    "BraveSearchProvider",
    "CommonCrawlProvider",
    "InvalidSearchResultError",
    "MicrosoftProvider",
    "MicrosoftSearchProvider",
    "MockSearchProvider",
    "ProviderAuthenticationError",
    "ProviderConfigurationError",
    "ProviderConnectionError",
    "ProviderError",
    "ProviderNotFoundError",
    "ProviderNotImplementedError",
    "ProviderRateLimitError",
    "ProviderRegistry",
    "ProviderResponseError",
    "ProviderTimeoutError",
    "SearXNGProvider",
    "SearXNGSearchProvider",
    "SearXNGConfig",
    "SearXNGTransport",
    "SearXNGTransportResponse",
    "SearchProvider",
    "SearchResult",
    "SerpAPIProvider",
    "SerpApiProvider",
]
