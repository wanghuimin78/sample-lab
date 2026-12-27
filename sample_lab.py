"""Run one trusted solution against one sample."""
import argparse
import math
from pathlib import Path
import subprocess
import sys


def difference(expected, actual):
    def lines(data):
        return data.replace(b'\r\n', b'\n').split(b'\n')

    left, right = lines(expected), lines(actual)
    for i in range(max(len(left), len(right))):
        a = repr(left[i]) if i < len(left) else '<EOF>'
        b = repr(right[i]) if i < len(right) else '<EOF>'
        if a != b:
            return f'line {i+1}\n- expected {a}\n+ actual   {b}'
    return ''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--timeout', type=float, default=2)
    parser.add_argument('input', type=Path)
    parser.add_argument('expected', type=Path)
    parser.add_argument('command', nargs='+')
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('timeout must be finite and positive')
    if args.command[0].lower().endswith(('.bat', '.cmd')):
        parser.error('batch scripts are unsupported')
    try:
        expected = args.expected.read_bytes()
        result = subprocess.run(args.command, shell=False, input=args.input.read_bytes(),
                                capture_output=True, timeout=args.timeout)
    except subprocess.TimeoutExpired:
        print(f'TIMEOUT after {args.timeout}s')
        return 124
    except (OSError, OverflowError, ValueError) as exc:
        parser.error(str(exc))
    if result.stderr:
        print('stderr:', repr(result.stderr), file=sys.stderr)
    if result.returncode:
        print('RUNTIME ERROR exit', result.returncode)
        return 3
    diff = difference(expected, result.stdout)
    if diff:
        print('WRONG ANSWER', diff, sep='\n')
        return 1
    print('PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
