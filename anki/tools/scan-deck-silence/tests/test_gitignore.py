"""Unit tests for the scan-deck-silence ignore rules."""

from __future__ import annotations

import unittest
from pathlib import Path

GITIGNORE = Path(__file__).resolve().parents[1] / ".gitignore"


class GitignoreTest(unittest.TestCase):
    def test_input_mp3s_are_ignored_and_gitkeep_is_kept(self) -> None:
        lines = GITIGNORE.read_text(encoding="utf-8").splitlines()
        self.assertIn("input/*", lines)
        self.assertIn("!input/.gitkeep", lines)
        self.assertIn("data/*", lines)
        self.assertIn("!data/.gitkeep", lines)


if __name__ == "__main__":
    unittest.main()
