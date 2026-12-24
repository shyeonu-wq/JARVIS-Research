"""Static syntax checks without executing research modules."""

import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TestSyntax(unittest.TestCase):

    def test_python_source_syntax(self):
        files = []

        for directory in ("src", "tools", "tests"):
            for path in (ROOT / directory).rglob("*.py"):
                name = path.name.lower()

                if (
                    "backup" in name
                    or name.startswith(("saved_", "rollback_"))
                    or "__pycache__" in path.parts
                ):
                    continue

                files.append(path)

        self.assertTrue(files)

        for path in sorted(files):
            with self.subTest(
                file=str(path.relative_to(ROOT))
            ):
                ast.parse(
                    path.read_text(encoding="utf-8-sig"),
                    filename=str(path),
                )


if __name__ == "__main__":
    unittest.main()
