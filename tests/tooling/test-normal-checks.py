#!/usr/bin/env python3
"""Controls of the independent checks of the normal profile.

1. tests/harness/normal-checks.sh lists exactly the units it defines: a unit
   function missing from the list would never run.
2. An unknown unit name is refused.
3. The merge block of tests/harness/test.sh, run over stand-in results: each
   unit's failures and counters are added; a unit that left no result is one
   failure `check-unit:<unit>(incomplete)`.
4. The launch block of tests/harness/test.sh starts the units in the
   background with the default SIGINT and SIGQUIT dispositions, not the ignored
   ones a command started with & inherits.
"""
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CHECKS = ROOT / 'tests/harness/normal-checks.sh'


def listing():
    text = CHECKS.read_text()
    defined = re.findall(r'^unit_(\w+)\(\) \{$', text, re.M)
    env = {**os.environ, 'PLEWC': 'unused', 'LC': 'unused', 'RUNTIME_DIR': 'unused'}
    listed = subprocess.run(['sh', str(CHECKS), '--list'], cwd=ROOT, capture_output=True, text=True, env=env, check=True).stdout.split()
    assert defined and sorted(defined) == sorted(listed) and len(set(listed)) == len(listed), (set(defined) ^ set(listed))
    print('PASS normal-checks/listing', flush=True)
    unknown = subprocess.run(['sh', str(CHECKS), 'no_such_unit'], cwd=ROOT, capture_output=True, text=True, env=env)
    assert unknown.returncode == 2, unknown
    print('PASS normal-checks/unknown-unit', flush=True)


def merge():
    text = (ROOT / 'tests/harness/test.sh').read_text()
    begin, end = '# normal-checks merge: begin\n', '# normal-checks merge: end\n'
    assert text.count(begin) == 1 and text.count(end) == 1
    block = text[text.index(begin):text.index(end)]
    with tempfile.TemporaryDirectory() as directory:
        runtime = Path(directory)
        (runtime / 'checks').mkdir()
        (runtime / 'checks/units').write_text('passing\nfailing\nmissing\ncounting\n')
        (runtime / 'checks/passing.result').write_text('0\n\n3\n\n\n3\n')
        (runtime / 'checks/failing.result').write_text('2\n one(x) two\n1\n\n\n4\n')
        (runtime / 'checks/counting.result').write_text('0\n\n0\n7\n1\n5\n')
        script = ('set -e\nfail=1; failed=" earlier"; pass=10; RUNTIME_DIR="$1"\n' + block
                  + 'echo "RESULT $fail$failed|$pass|$mcpass|$mbrrpass"\n')
        done = subprocess.run(['/bin/sh', '-c', script, 'sh', str(runtime)], capture_output=True, text=True, timeout=60)
    assert done.returncode == 0 and done.stdout.splitlines()[-1:] == [
        'RESULT 4 earlier one(x) two check-unit:missing(incomplete)|14|7|1'], (done.stdout, done.stderr)
    print('PASS normal-checks/merge', flush=True)


def launch():
    text = (ROOT / 'tests/harness/test.sh').read_text()
    begin, end = '# normal-checks launch: begin\n', '# normal-checks launch: end\n'
    assert text.count(begin) == 1 and text.count(end) == 1
    block = text[text.index(begin):text.index(end)]
    probe = ('import signal, sys\n'
             'state = [signal.getsignal(s) != signal.SIG_IGN for s in (signal.SIGINT, signal.SIGQUIT)]\n'
             'open(sys.argv[2], "w").write(str(state))\n')
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'tests/harness').mkdir(parents=True)
        # The stand-in unit records whether it starts with either signal ignored (Python
        # replaces a default SIGINT with its own handler, an inherited SIG_IGN it keeps).
        (root / 'probe.py').write_text(probe)
        (root / 'tests/harness/normal-checks.sh').write_text('exec python3 "$RUNTIME_DIR/probe.py" "$1" "$RUNTIME_DIR/$1.state"\n')
        (root / 'checks').mkdir()
        (root / 'checks/units').write_text('probe\n')
        script = 'set -e\nRUNTIME_DIR="$1"; JOBS=1; export RUNTIME_DIR\n' + block + 'wait "$checks_pid"\n'
        done = subprocess.run(['/bin/sh', '-c', script, 'sh', str(root)], cwd=root, capture_output=True, text=True, timeout=60)
        assert done.returncode == 0, (done.stdout, done.stderr)
        assert (root / 'probe.state').read_text() == '[True, True]', (root / 'probe.state').read_text()
    print('PASS normal-checks/launch-signals', flush=True)


if __name__ == '__main__':
    listing()
    merge()
    launch()
