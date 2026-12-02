"""SearXNG result normalization over a caller-supplied transport."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
from typing import Any, Protocol

from .base import SearchProvider, validate_search_request
from .exceptions import (
    ProviderAuthenticationError,
    ProviderConnectionError,
    ProviderError,
    ProviderNotImplementedError,
    ProviderRateLimitError,
    ProviderResponseError,
    ProviderTimeoutError,
)
from .models import SearchResult


@dataclass(frozen=True)
class SearXNGTransportResponse:
    """Transport result envelope; the provider itself never performs I/O."""

    status_code: int
    body: Mapping[str, Any] | str | bytes


class SearXNGTransport(Protocol):
    """Injected callable that returns decoded JSON or a response envelope."""

    def __call__(
        self,
        query: str,
        limit: int,
    ) -> Mapping[str, Any] | str | bytes | SearXNGTransportResponse:
        ...


def _is_json_value(value: Any) -> bool:
    if value is None or isinstance(value, (str, bool, int)):
        return True
    if isinstance(value, float):
        return isfinite(value)
    if isinstance(value, list):
        return all(_is_json_value(item) for item in value)
    if isinstance(value, dict):
        return all(
            isinstance(key, str) and _is_json_value(item)
            for key, item in value.items()
        )
    return False


def _normalize_text(value: Any, field: str, index: int) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ProviderResponseError(
            f"SearXNG result {index} field {field!r} must be a string"
        )
    return " ".join(value.split())


class SearXNGProvider(SearchProvider):
    name = "searxng"
    provider_name = name
    capabilities = frozenset({"web_search"})

    def __init__(self, transport: SearXNGTransport | None = None) -> None:
        if transport is not None and not callable(transport):
            raise TypeError("SearXNG transport must be callable")
        self._transport = transport

    def health(self) -> bool:
        """Report local configuration only; never call the transport."""
        return self._transport is not None

    def search(self, query: str, limit: int = 20) -> list[SearchResult]:
        validate_search_request(query, limit)
        if self._transport is None:
            raise ProviderNotImplementedError(
                "SearXNG search requires an injected transport"
            )

        try:
            response = self._transport(query, limit)
        except ProviderError:
            raise
        except TimeoutError as exc:
            raise ProviderTimeoutError("SearXNG transport timed out") from exc
        except ConnectionError as exc:
            raise ProviderConnectionError("SearXNG transport connection failed") from exc
        except OSError as exc:
            raise ProviderConnectionError("SearXNG transport connection failed") from exc
        except Exception as exc:
            raise ProviderError("SearXNG transport failed") from exc

        payload = self._decode_response(response)
        raw_results = payload.get("results")
        if not isinstance(raw_results, list):
            raise ProviderResponseError("SearXNG response must contain a results list")

        discovered_at = datetime.now(timezone.utc)
        return [
            self._normalize_result(result, index, discovered_at)
            for index, result in enumerate(raw_results[:limit])
        ]

    def _decode_response(self, response: Any) -> Mapping[str, Any]:
        if isinstance(response, SearXNGTransportResponse):
            status_code = response.status_code
            if isinstance(status_code, bool) or not isinstance(status_code, int):
                raise ProviderResponseError("SearXNG transport status must be an integer")
            if status_code in {401, 403}:
                raise ProviderAuthenticationError(
                    f"SearXNG transport returned status {status_code}"
                )
            if status_code == 429:
                raise ProviderRateLimitError("SearXNG transport returned status 429")
            if status_code in {408, 504}:
                raise ProviderTimeoutError(
                    f"SearXNG transport returned status {status_code}"
                )
            if not 200 <= status_code < 300:
                raise ProviderResponseError(
                    f"SearXNG transport returned status {status_code}"
                )
            response = response.body

        if isinstance(response, (str, bytes)):
            try:
                response = json.loads(response)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ProviderResponseError("SearXNG response contains malformed JSON") from exc
        if not isinstance(response, Mapping):
            raise ProviderResponseError("SearXNG response must be a JSON object")
        return response

    def _normalize_result(
        self,
        result: Any,
        index: int,
        discovered_at: datetime,
    ) -> SearchResult:
        if not isinstance(result, Mapping):
            raise ProviderResponseError(f"SearXNG result {index} must be an object")

        url = result.get("url")
        if not isinstance(url, str) or not url.strip():
            raise ProviderResponseError(
                f"SearXNG result {index} must contain a non-empty URL"
            )
        title = _normalize_text(result.get("title"), "title", index)
        snippet = _normalize_text(
            result.get("content", result.get("snippet")),
            "content",
            index,
        )

        engines = result.get("engines", [])
        if not isinstance(engines, list) or not all(
            isinstance(engine, str) and engine.strip() for engine in engines
        ):
            raise ProviderResponseError(
                f"SearXNG result {index} engines must be a list of non-empty strings"
            )
        engines = [engine.strip() for engine in engines]
        category = _normalize_text(result.get("category"), "category", index)
        published_date = result.get("publishedDate")
        if published_date is not None and not isinstance(published_date, str):
            raise ProviderResponseError(
                f"SearXNG result {index} publishedDate must be a string"
            )
        if published_date is not None:
            published_date = " ".join(published_date.split())

        metadata = result.get("metadata", {})
        if not isinstance(metadata, Mapping) or not _is_json_value(dict(metadata)):
            raise ProviderResponseError(
                f"SearXNG result {index} metadata must contain JSON values"
            )
        normalized_metadata = dict(metadata)
        normalized_metadata["engines"] = list(engines)
        if category:
            normalized_metadata["category"] = category
        if published_date is not None:
            normalized_metadata["published_date"] = published_date

        score = result.get("score")
        try:
            return SearchResult(
                url=url.strip(),
                title=title,
                snippet=snippet,
                source=", ".join(engines) or "searxng",
                provider=self.provider_name,
                discovered_at=discovered_at,
                rank=index + 1,
                score=score,
                metadata=normalized_metadata,
            )
        except (TypeError, ValueError) as exc:
            raise ProviderResponseError(
                f"SearXNG result {index} is invalid: {exc}"
            ) from exc


SearXNGSearchProvider = SearXNGProvider
