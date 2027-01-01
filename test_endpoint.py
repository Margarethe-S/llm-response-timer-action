import tempfile
import unittest
from pathlib import Path

from endpoint import resolve_api_url


class EndpointTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workspace = Path(directory.name)
        self.config = self.workspace / "llm_config.txt"

    def test_explicit_url_ignores_file(self):
        url = "http://localhost:8080/v1/chat/completions"
        self.config.write_text("API_URL=invalid", encoding="utf-8")
        self.assertEqual(resolve_api_url(url, self.workspace), url)

    def test_config_in_workspace(self):
        url = "http://127.0.0.1:11434/v1/chat/completions"
        self.config.write_text(f"# Lokal\n\nAPI_URL = {url}\n", encoding="utf-8-sig")
        self.assertEqual(resolve_api_url("@config", self.workspace), url)

    def test_missing_file_uses_lm_studio(self):
        self.assertEqual(
            resolve_api_url("@config", self.workspace),
            "http://localhost:1234/v1/chat/completions",
        )

    def test_invalid_file_does_not_fall_back(self):
        for text in (
            "",
            "API_URL=",
            "URL=http://wrong",
            "API_URL=http://host:bad",
            "API_URL=http://one\nAPI_URL=http://two",
            "API_URL=file:///tmp",
            "API_URL=https://example.org/v1?x=y",
            "API_URL=http://user@host",
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.config.write_text(text, encoding="utf-8")
                resolve_api_url("@config", self.workspace)
