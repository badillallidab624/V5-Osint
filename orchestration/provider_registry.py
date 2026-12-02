"""Compatibility imports for the provider layer."""

from .providers.base import SearchProvider
from .providers.mock import MockSearchProvider
from .providers.models import SearchResult
from .providers.registry import ProviderRegistry

__all__ = ["MockSearchProvider", "ProviderRegistry", "SearchProvider", "SearchResult"]
