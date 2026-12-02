"""Environment-backed, opt-in configuration for SearXNG validation tests."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from urllib.parse import urlsplit


def _read_boolean(env: Mapping[str, str], key: str, default: bool) -> bool:
    value = env.get(key)
    if value is None:
        return default
    if not isinstance(value, str):
        raise ValueError(f"{key} must be 'true' or 'false'")
    normalized = value.strip().casefold()
    if normalized == "true":
        return True
    if normalized == "false":
        return False
    raise ValueError(f"{key} must be 'true' or 'false'")


def _validate_url(url: str) -> None:
    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("SEARXNG_URL must be a valid absolute HTTP(S) URL") from exc
    if (
        parsed.scheme.casefold() not in {"http", "https"}
        or not hostname
        or any(character.isspace() for character in url)
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
    ):
        raise ValueError(
            "SEARXNG_URL must be an absolute HTTP(S) URL without credentials, "
            "query, or fragment"
        )


@dataclass(frozen=True)
class SearXNGConfig:
    """Configuration for opt-in SearXNG live tests; no transport is created."""

    url: str = ""
    timeout_seconds: int = 10
    verify_tls: bool = True
    live_tests_enabled: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.url, str):
            raise ValueError("SEARXNG_URL must be a string")
        normalized_url = self.url.strip()
        object.__setattr__(self, "url", normalized_url)

        if (
            isinstance(self.timeout_seconds, bool)
            or not isinstance(self.timeout_seconds, int)
            or self.timeout_seconds <= 0
        ):
            raise ValueError("SEARXNG_TIMEOUT must be a positive integer")
        if not isinstance(self.verify_tls, bool):
            raise ValueError("SEARXNG_VERIFY_TLS must be a boolean")
        if not isinstance(self.live_tests_enabled, bool):
            raise ValueError("SEARXNG_LIVE_TESTS must be a boolean")
        if normalized_url:
            _validate_url(normalized_url)
        elif self.live_tests_enabled:
            raise ValueError("SEARXNG_URL is required when live tests are enabled")

    @classmethod
    def from_env(
        cls,
        env: Mapping[str, str] | None = None,
    ) -> SearXNGConfig:
        """Read and validate SearXNG settings from a mapping or process env."""
        values = os.environ if env is None else env
        url = values.get("SEARXNG_URL", "")
        if not isinstance(url, str):
            raise ValueError("SEARXNG_URL must be a string")

        timeout_value = values.get("SEARXNG_TIMEOUT", "10")
        if not isinstance(timeout_value, str):
            raise ValueError("SEARXNG_TIMEOUT must be a positive integer")
        try:
            timeout_seconds = int(timeout_value.strip())
        except ValueError as exc:
            raise ValueError("SEARXNG_TIMEOUT must be a positive integer") from exc

        return cls(
            url=url,
            timeout_seconds=timeout_seconds,
            verify_tls=_read_boolean(values, "SEARXNG_VERIFY_TLS", True),
            live_tests_enabled=_read_boolean(values, "SEARXNG_LIVE_TESTS", False),
        )
