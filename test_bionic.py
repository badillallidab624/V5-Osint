import json
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import preflight
import v5_cli


class LMStudioPreflightTest(unittest.TestCase):
    def setUp(self):
        self.settings = patch(
            "preflight.settings",
            SimpleNamespace(
                model_name="test-model",
                lm_studio_endpoint="http://127.0.0.1:8080/",
                lm_studio_timeout_seconds=5,
            ),
        )
        self.settings.start()
        self.addCleanup(self.settings.stop)

    @patch("preflight.urllib.request.urlopen")
    def test_check_lm_studio_returns_ready_for_configured_model(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps(
            {"choices": [{"message": {"content": "READY"}}]}
        ).encode("utf-8")

        self.assertEqual(preflight.check_lm_studio(), "READY")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:8080/v1/chat/completions")
        self.assertEqual(json.loads(request.data)["model"], "test-model")

    @patch("preflight.urllib.request.urlopen")
    def test_check_lm_studio_rejects_missing_model_without_network(self, urlopen):
        preflight.settings.model_name = ""

        with self.assertRaisesRegex(RuntimeError, "V5_MODEL_NAME"):
            preflight.check_lm_studio()

        urlopen.assert_not_called()

    @patch("preflight.urllib.request.urlopen")
    def test_check_lm_studio_rejects_unexpected_response(self, urlopen):
        response = urlopen.return_value.__enter__.return_value
        response.read.return_value = json.dumps(
            {"choices": [{"message": {"content": "not ready"}}]}
        ).encode("utf-8")

        with self.assertRaisesRegex(RuntimeError, "did not return READY"):
            preflight.check_lm_studio()

    def test_cli_runs_requested_preflight(self):
        with tempfile.TemporaryDirectory() as storage:
            with patch(
                "sys.argv",
                ["v5_cli.py", "--storage", storage, "--preflight"],
            ), patch("v5_cli.check_lm_studio") as check_lm_studio:
                self.assertEqual(v5_cli.main(), 0)

        check_lm_studio.assert_called_once_with()

    def test_cli_does_not_require_preflight_by_default(self):
        with tempfile.TemporaryDirectory() as storage:
            with patch(
                "sys.argv",
                ["v5_cli.py", "--storage", storage],
            ), patch("v5_cli.check_lm_studio") as check_lm_studio:
                self.assertEqual(v5_cli.main(), 0)

        check_lm_studio.assert_not_called()


if __name__ == "__main__":
    unittest.main()
