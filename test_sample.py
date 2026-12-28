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

    def batch(self, files, program='print(int(input()) ** 2)', timeout='4', flag='--dir'):
        for name, content in files.items():
            (self.root / name).write_text(content, encoding='utf8')
        return subprocess.run(
            [sys.executable, '-B', HERE / 'sample_lab.py', '--timeout', timeout,
             flag, self.root, '--', sys.executable, '-B', '-c', program],
            cwd=self.root, capture_output=True, timeout=15)

    def test_usaco_layouts(self):
        result = self.batch({'task.in10': '3', 'task.ou10': '9\n',
                             'task.in2': '4', 'task.ou2': '16\n',
                             'input1.txt': '5', 'output1.txt': '25\n',
                             'task.pas': 'ignored', 'dict.txt': 'ignored'}, flag='--usaco')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         [b'[input1.txt] PASS', b'[task.in2] PASS',
                          b'[task.in10] PASS', b'3/3 passed'])

    def test_usaco_missing_answer(self):
        result = self.batch({'input9.txt': '4'}, flag='--usaco')
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'missing pair: output9.txt', result.stderr)

    def test_usaco_missing_input(self):
        result = self.batch({'gift1.ou2': '1'}, flag='--usaco')
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'missing pair: gift1.in2', result.stderr)

    def test_batch_sorted(self):
        result = self.batch({'b.in': '2', 'a.in': '3', 'a.out': '9\n',
                             'b.out': '4\n', 'notes.md': 'ignored'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines(),
                         [b'[a.in] PASS', b'[b.in] PASS', b'2/2 passed'])

    def test_batch_continues_after_failures(self):
        result = self.batch({'1.in': '3', '1.out': '8\n', '2.in': 'x',
                             '2.out': '0\n', '3.in': '4', '3.out': '16\n'})
        self.assertEqual(result.returncode, 1)
        self.assertIn(b'WRONG ANSWER', result.stdout)
        self.assertIn(b'RUNTIME ERROR', result.stdout)
        self.assertIn(b'1/3 passed', result.stdout)

    def test_batch_preflight(self):
        result = self.batch({'a.in': '2', 'a.out': '4\n', 'z.in': '1'})
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'missing pair: z.out', result.stderr)
        self.assertEqual(result.stdout, b'')

    def test_orphan_output(self):
        result = self.batch({'z.out': '1'})
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'missing pair: z.in', result.stderr)

    def test_no_pairs(self):
        result = self.batch({})
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'no .in/.out', result.stderr)

    def test_batch_timeout(self):
        result = self.batch({'a.in': '2', 'a.out': '4\n'}, 'import time; time.sleep(5)', '0.2')
        self.assertEqual(result.returncode, 124)
        self.assertIn(b'0/1 passed', result.stdout)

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
