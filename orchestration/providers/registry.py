"""Named registry for interchangeable search providers."""

from __future__ import annotations

from typing import Protocol

from ..exceptions import ProviderNotFoundError


class _Searchable(Protocol):
    def search(self, query: str, limit: int = 20) -> list:
        ...


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, _Searchable] = {}

    def register(self, name: str, provider: _Searchable) -> None:
        if not isinstance(name, str):
            raise TypeError("Provider name must be a string")
        normalized_name = name.strip().casefold()
        if not normalized_name:
            raise ValueError("Provider name must be non-empty")
        if normalized_name in self._providers:
            raise ValueError(f"Provider already registered: {normalized_name}")
        if not callable(getattr(provider, "search", None)):
            raise TypeError("Provider must implement search(query, limit)")
        self._providers[normalized_name] = provider

    def get(self, name: str) -> _Searchable:
        if not isinstance(name, str):
            raise TypeError("Provider name must be a string")
        normalized_name = name.strip().casefold()
        try:
            return self._providers[normalized_name]
        except KeyError as exc:
            raise ProviderNotFoundError(
                f"No search provider registered as {normalized_name!r}"
            ) from exc

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._providers))
