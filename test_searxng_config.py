import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from orchestration.providers import SearXNGConfig


class SearXNGConfigTest(unittest.TestCase):
    def test_defaults_are_offline_and_match_env_example(self):
        config = SearXNGConfig.from_env({})

        self.assertEqual(config.url, "")
        self.assertEqual(config.timeout_seconds, 10)
        self.assertTrue(config.verify_tls)
        self.assertFalse(config.live_tests_enabled)
        self.assertEqual(
            (Path(__file__).parent / ".env.example").read_text(encoding="utf-8"),
            (
                "SEARXNG_URL=\n"
                "SEARXNG_TIMEOUT=10\n"
                "SEARXNG_VERIFY_TLS=true\n"
                "SEARXNG_LIVE_TESTS=false\n"
            ),
        )

    def test_valid_config_parses_values_and_is_immutable(self):
        config = SearXNGConfig.from_env(
            {
                "SEARXNG_URL": " https://searxng.internal/base ",
                "SEARXNG_TIMEOUT": "15",
                "SEARXNG_VERIFY_TLS": "false",
                "SEARXNG_LIVE_TESTS": "true",
            }
        )

        self.assertEqual(config.url, "https://searxng.internal/base")
        self.assertEqual(config.timeout_seconds, 15)
        self.assertFalse(config.verify_tls)
        self.assertTrue(config.live_tests_enabled)
        with self.assertRaises(FrozenInstanceError):
            config.timeout_seconds = 20

    def test_live_tests_require_a_url(self):
        with self.assertRaisesRegex(ValueError, "required when live tests are enabled"):
            SearXNGConfig.from_env({"SEARXNG_LIVE_TESTS": "true"})

    def test_invalid_urls_are_rejected_even_when_live_tests_are_disabled(self):
        for url in (
            "not a URL",
            "ftp://searxng.internal",
            "https://user:password@searxng.internal",
            "https://searxng.internal:99999",
            "https://searxng.internal/search?q=private",
            "https://searxng.internal/#fragment",
        ):
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    SearXNGConfig.from_env({"SEARXNG_URL": url})

    def test_invalid_timeouts_are_rejected(self):
        for timeout in ("", "zero", "1.5", "0", "-1"):
            with self.subTest(timeout=timeout):
                with self.assertRaisesRegex(ValueError, "positive integer"):
                    SearXNGConfig.from_env({"SEARXNG_TIMEOUT": timeout})

    def test_invalid_boolean_values_are_rejected(self):
        for key in ("SEARXNG_VERIFY_TLS", "SEARXNG_LIVE_TESTS"):
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "'true' or 'false'"):
                    SearXNGConfig.from_env({key: "enabled"})

    def test_direct_construction_validates_values(self):
        for options in (
            {"timeout_seconds": True},
            {"timeout_seconds": 0},
            {"verify_tls": "true"},
            {"live_tests_enabled": 1},
            {"url": "not-a-url"},
            {"url": "", "live_tests_enabled": True},
        ):
            with self.subTest(options=options):
                with self.assertRaises(ValueError):
                    SearXNGConfig(**options)


if __name__ == "__main__":
    unittest.main()
