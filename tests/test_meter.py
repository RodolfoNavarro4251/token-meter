import tempfile
import unittest
from pathlib import Path

from token_meter.cli import collect_text, estimate_tokens


class TestTokenMeter(unittest.TestCase):
    def test_empty_string_returns_zero(self):
        self.assertEqual(estimate_tokens(""), 0)

    def test_estimates_english_prompt_tokens(self):
        prompt = "Summarize the architectural trade-offs of microservices."
        tokens = estimate_tokens(prompt)
        self.assertGreater(tokens, 5)
        self.assertLess(tokens, 25)

    def test_collects_directory_and_ignores_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "main.py").write_text("print('hello world')\n", encoding="utf-8")
            git_dir = root / ".git"
            git_dir.mkdir()
            (git_dir / "config").write_text("secret internal git data", encoding="utf-8")

            text, count = collect_text(root)
            self.assertEqual(count, 1)
            self.assertIn("hello world", text)
            self.assertNotIn("secret internal", text)


if __name__ == "__main__":
    unittest.main()
