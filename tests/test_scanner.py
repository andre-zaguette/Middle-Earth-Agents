import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCANNER = Path(__file__).resolve().parent.parent / "agents/beorn/scripts/mithril-armor.py"


def scan(code, folder="src"):
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / folder).mkdir()
        (Path(tmp) / folder / "a.ts").write_text(code)
        return subprocess.run([sys.executable, str(SCANNER)], cwd=tmp,
                              capture_output=True, text=True).stdout


class ScannerTest(unittest.TestCase):
    def test_parameterized_queries_are_not_flagged(self):
        for code in ("db.query(`select * from t where id = $1`, [id])",
                     "db.query('select 1')",
                     "const passwordFile = join(dir, 'password-file')"):
            self.assertNotIn("a.ts", scan(code), code)

    def test_real_risks_are_flagged(self):
        for code in ("db.query(`select * from t where id = ${id}`)",
                     "db.query('select * from t where id = ' + id)",
                     "const password = 'abcdefgh1234'"):
            self.assertIn("a.ts", scan(code), code)

    def test_build_output_is_ignored(self):
        self.assertNotIn("a.ts", scan("eval(x)", folder="dist"))


if __name__ == "__main__":
    unittest.main()
