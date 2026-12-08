
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class CommandLineTests(unittest.TestCase):

    def test_cli_writes_toml_to_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.cfg"
            source.write_text("{ PORT = 8080 }", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "src.main", str(source)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "PORT = 8080\n")
        self.assertEqual(result.stderr, "")

    def test_cli_reports_syntax_error(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "broken.cfg"
            source.write_text("{ PORT = 0 }", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "src.main", str(source)],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("Синтаксическая ошибка", result.stderr)


if __name__ == "__main__":
    unittest.main()
