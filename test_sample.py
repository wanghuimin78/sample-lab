from sample_lab import difference
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=HERE)
        self.root = Path(temp.name).resolve()
        self.assertEqual(self.root.parent, HERE)
        self.addCleanup(temp.cleanup)

    def test_lines(self):
        self.assertFalse(difference(b'x\r\n', b'x\n'))
        self.assertIn('<EOF>', difference(b'x\n', b'x'))
        self.assertIn('line 2', difference(b'x\n ', b'x\n'))

    def check(self, code, status, message, timeout='4'):
        (self.root / 'input').write_bytes(b'2\n')
        (self.root / 'expected').write_bytes(b'4\n')
        result = subprocess.run(
            [sys.executable, '-B', HERE / 'sample_lab.py', '--timeout', timeout,
             'input', 'expected', '--', sys.executable, '-B', '-c', code, 'a & b'],
            cwd=self.root, capture_output=True, timeout=12)
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertIn(message, result.stdout + result.stderr)

    def test_pass(self):
        self.check("import sys; assert sys.argv[1]=='a & b'; print(int(input())**2)", 0, b'PASS')

    def test_wrong(self):
        self.check('print(3)', 1, b"- expected b'4'")

    def test_exit(self):
        self.check('raise SystemExit(7)', 3, b'exit 7')

    def test_timeout(self):
        self.check('import time; time.sleep(5)', 124, b'TIMEOUT', '0.2')

    def test_invalid(self):
        self.check('pass', 2, b'positive', 'nan')
