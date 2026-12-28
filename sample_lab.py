"""Run one trusted solution against one sample or a directory of pairs."""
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


def pairs(directory):
    """Validate both sides before starting any child process."""
    files = [p for p in directory.iterdir() if p.is_file()]
    inputs = {p.stem: p for p in files if p.suffix == '.in'}
    outputs = {p.stem: p for p in files if p.suffix == '.out'}
    unmatched = inputs.keys() ^ outputs.keys()
    if unmatched:
        name = min(unmatched)
        missing = '.out' if name in inputs else '.in'
        raise ValueError(f'missing pair: {name}{missing}')
    if not inputs:
        raise ValueError('no .in/.out pairs found')
    return [(inputs[k], outputs[k]) for k in sorted(inputs)]


def run_case(input_path, output_path, command, timeout):
    expected = output_path.read_bytes()
    try:
        result = subprocess.run(command, shell=False, input=input_path.read_bytes(),
                                capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        print(f'TIMEOUT after {timeout}s')
        return 124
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


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        usage='%(prog)s [--timeout SEC] (INPUT EXPECTED | --dir DIR) -- COMMAND [ARG ...]')
    parser.add_argument('--timeout', type=float, default=2, help='seconds per case (default 2)')
    parser.add_argument('--dir', type=Path, help='run pairs in this directory, sorted by name')
    parser.add_argument('paths', nargs='*', help='single input and expected answer')
    # Keep program flags independent of runner flags.
    argv = sys.argv[1:]
    split = argv.index('--') if '--' in argv else len(argv)
    args = parser.parse_args(argv[:split])
    required = 0 if args.dir is not None else 2
    command = argv[split + 1:]
    if split == len(argv):  # Also support the original command without a separator.
        command = args.paths[required:]
        args.paths = args.paths[:required]
    if len(args.paths) != required or not command:
        parser.error('provide one pair or --dir DIR, followed by -- COMMAND')
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('timeout must be finite and positive')
    if command[0].lower().endswith(('.bat', '.cmd')):
        parser.error('batch scripts are unsupported')
    try:
        if args.dir is None:
            return run_case(Path(args.paths[0]), Path(args.paths[1]), command, args.timeout)
        cases = pairs(args.dir)
        passed = first_failure = 0
        for inp, out in cases:
            print(f'[{inp.name}]', end=' ', flush=True)
            status = run_case(inp, out, command, args.timeout)
            if status == 0:
                passed += 1
            elif first_failure == 0:
                first_failure = status
        print(f'{passed}/{len(cases)} passed')
        return first_failure
    except (OSError, OverflowError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    sys.exit(main())
