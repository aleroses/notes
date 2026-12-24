"""Unit tests for the extras menu mapping, without opening a menu."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from terminal_ui import (
    NONE_LABEL,
    TSV_ONLY_LABEL,
    TSV_TRANSLATE_LABEL,
    ZIP_LABEL,
    ask_cut_outputs,
)


def ask_with(choice):
    with patch("terminal_ui.ask_select", return_value=choice) as select:
        result = ask_cut_outputs()
    return select, result


class OutputMenuTests(unittest.TestCase):
    def test_menu_lists_tsv_translation_zip_and_none(self):
        select, _result = ask_with(TSV_ONLY_LABEL)
        select.assert_called_once_with(
            "¿Qué quieres crear?",
            [TSV_ONLY_LABEL, TSV_TRANSLATE_LABEL, ZIP_LABEL, NONE_LABEL],
        )

    def test_tsv_only_writes_tsv_without_translation_or_zip(self):
        _select, (create_tsv, translate, create_zip) = ask_with(TSV_ONLY_LABEL)
        self.assertTrue(create_tsv)
        self.assertFalse(translate)
        self.assertFalse(create_zip)

    def test_tsv_with_translation_writes_tsv_without_zip(self):
        _select, (create_tsv, translate, create_zip) = ask_with(TSV_TRANSLATE_LABEL)
        self.assertTrue(create_tsv)
        self.assertTrue(translate)
        self.assertFalse(create_zip)

    def test_zip_writes_translated_tsv_and_zip(self):
        _select, (create_tsv, translate, create_zip) = ask_with(ZIP_LABEL)
        self.assertTrue(create_tsv)
        self.assertTrue(translate)
        self.assertTrue(create_zip)

    def test_none_creates_only_mp3s(self):
        _select, (create_tsv, translate, create_zip) = ask_with(NONE_LABEL)
        self.assertFalse(create_tsv)
        self.assertFalse(translate)
        self.assertFalse(create_zip)

    def test_unknown_choice_is_rejected(self):
        with self.assertRaises(RuntimeError):
            ask_with("otra opción")


if __name__ == "__main__":
    unittest.main()
