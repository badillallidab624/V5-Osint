"""Opt-in live smoke test; the transport exists only in this test module."""

from __future__ import annotations

import os
import ssl
import unittest
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from orchestration.providers import (
    SearXNGConfig,
    SearXNGProvider,
    SearXNGTransportResponse,
    SearchResult,
)


class _StandardLibrarySearXNGTransport:
    """Test-only HTTP transport injected into SearXNGProvider."""

    def __init__(self, config: SearXNGConfig) -> None:
        self.config = config

    def __call__(self, query: str, limit: int) -> SearXNGTransportResponse:
        del limit
        url = f"{self.config.url.rstrip('/')}/search?{urlencode({'q': query, 'format': 'json'})}"
        request = Request(url, headers={"Accept": "application/json"})
        context = (
            ssl.create_default_context()
            if self.config.verify_tls
            else ssl._create_unverified_context()
        )
        try:
            with urlopen(
                request,
                timeout=self.config.timeout_seconds,
                context=context,
            ) as response:
                return SearXNGTransportResponse(response.status, response.read())
        except HTTPError as exc:
            return SearXNGTransportResponse(exc.code, exc.read())
        except URLError as exc:
            raise ConnectionError("SearXNG live-test transport failed") from exc


LIVE_ENABLED = (
    os.environ.get("SEARXNG_LIVE_TESTS", "").lower()
    == "true"
)


@unittest.skipUnless(
    LIVE_ENABLED,
    "Live SearXNG tests disabled",
)
class SearXNGLiveTest(unittest.TestCase):
    def test_live_search_returns_normalized_results(self):
        config = SearXNGConfig.from_env()
        provider = SearXNGProvider(_StandardLibrarySearXNGTransport(config))

        results = provider.search("test", limit=3)

        self.assertLessEqual(len(results), 3)
        self.assertTrue(all(isinstance(result, SearchResult) for result in results))


if __name__ == "__main__":
    unittest.main()
