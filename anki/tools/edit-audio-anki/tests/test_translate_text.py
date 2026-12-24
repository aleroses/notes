"""Unit tests for translation helpers that do not call the network."""

from __future__ import annotations

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from translate_text import (
    build_engine,
    deepl_client_class,
    deepl_source,
    deepl_target,
    error_line,
    scrub,
)


class TranslateHelperTests(unittest.TestCase):
    def test_deepl_aliases(self):
        self.assertEqual(deepl_target("en"), "EN-US")
        self.assertEqual(deepl_target("pt"), "PT-BR")
        self.assertEqual(deepl_target("zh"), "ZH-HANS")
        self.assertEqual(deepl_target("es"), "ES")

    def test_deepl_source_auto_is_none(self):
        self.assertIsNone(deepl_source("auto"))
        self.assertEqual(deepl_source("en-us"), "EN")

    def test_scrub_hides_the_key(self):
        self.assertEqual(scrub("bad key-123", "key-123"), "bad ***")

    def test_error_line_keeps_the_first_line(self):
        self.assertEqual(error_line(RuntimeError("first\nsecond")), "first")

    def test_deepl_2_uses_deepl_client(self):
        module = SimpleNamespace(DeepLClient=object)
        self.assertIs(deepl_client_class(module), object)

    def test_deepl_1_still_uses_translator(self):
        module = SimpleNamespace(Translator=object)
        self.assertIs(deepl_client_class(module), object)

    def test_missing_deepl_client_is_rejected(self):
        with self.assertRaises(RuntimeError):
            deepl_client_class(SimpleNamespace())

    def test_build_engine_uses_the_installed_deepl_client(self):
        class FakeClient:
            def __init__(self, key):
                self.key = key

        fake = SimpleNamespace(DeepLClient=FakeClient)
        with patch("translate_text.load_deepl", return_value=fake):
            engine = build_engine("deepl", "en", "es", "dummy-key:fx")
        self.assertEqual(engine["kind"], "deepl")
        self.assertEqual(engine["client"].key, "dummy-key:fx")


if __name__ == "__main__":
    unittest.main()
