"""Unit tests for the AI Director provider adapter (no Blender required)."""
import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from providers import PROVIDERS, ProviderError, ask


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self, _limit=-1):
        return self.payload


class ProviderTests(unittest.TestCase):
    def test_provider_configuration_uses_https_and_environment_keys(self):
        self.assertEqual(set(PROVIDERS), {"GEMINI", "GROQ", "GROK"})
        for _label, url, env_name, model in PROVIDERS.values():
            self.assertTrue(url.startswith("https://"))
            self.assertTrue(env_name.endswith("_API_KEY"))
            self.assertTrue(model)

    @patch("providers.urllib.request.urlopen")
    def test_builds_openai_compatible_request(self, urlopen):
        urlopen.return_value = FakeResponse(json.dumps({
            "choices": [{"message": {"content": "Create a cube."}}]
        }).encode())
        result = ask(
            "https://example.test/v1", "secret-test-key", "model-x",
            "Create a cube", "System instructions",
        )
        self.assertEqual(result, "Create a cube.")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "https://example.test/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer secret-test-key")
        sent = json.loads(request.data.decode())
        self.assertEqual(sent["model"], "model-x")
        self.assertEqual(sent["messages"][1]["content"], "Create a cube")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 45)

    def test_rejects_missing_key(self):
        with self.assertRaisesRegex(ProviderError, "No API key"):
            ask("https://example.test/v1", "", "m", "p", "s")

    def test_rejects_non_https_endpoint(self):
        with self.assertRaisesRegex(ProviderError, "HTTPS"):
            ask("http://example.test/v1", "k", "m", "p", "s")

    @patch("providers.urllib.request.urlopen")
    def test_rejects_malformed_response(self, urlopen):
        urlopen.return_value = FakeResponse(b'{"choices":[]}')
        with self.assertRaisesRegex(ProviderError, "unexpected response"):
            ask("https://example.test/v1", "k", "m", "p", "s")

    @patch("providers.urllib.request.urlopen")
    def test_provider_http_error_is_sanitized(self, urlopen):
        urlopen.side_effect = __import__("urllib.error").error.HTTPError(
            "https://example.test", 401, "unauthorized", {}, None
        )
        with self.assertRaisesRegex(ProviderError, "HTTP 401"):
            ask("https://example.test/v1", "secret", "m", "p", "s")

    @patch("providers.urllib.request.urlopen")
    def test_rejects_invalid_json(self, urlopen):
        urlopen.return_value = FakeResponse(b"not-json")
        with self.assertRaisesRegex(ProviderError, "invalid JSON"):
            ask("https://example.test/v1", "k", "m", "p", "s")


if __name__ == "__main__":
    unittest.main()
