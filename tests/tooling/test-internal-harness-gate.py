#!/usr/bin/env python3
"""Controls of the internal harness gate: what its runner reports and what the normal harness counts.

1. The aggregation block of tests/harness/test.sh, run with stand-in runners:
   complete results are counted as they are; a runner that stops before its
   final line, prints nothing, states another total, or exits against its own
   results adds `internal-harnesses(incomplete)`.
2. The block that counts program preparation, the same way: each failing case
   once, and `program-preparation(incomplete)` for a run that stops in a later
   section, runs no case, or exits against its own lines.
3. The runner itself on a scratch manifest of committed harnesses: a correct
   declaration passes; a wrong stdout, a wrong exit, an adapter whose anchor
   line is absent and a fault inside the runner each give their own FAIL line
   without whitespace; the final line adds up and the exit is 1.
"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / 'tests/compiler/test-internal-harnesses.py'
BEGIN, END = '# internal-harness gate: begin\n', '# internal-harness gate: end\n'


def block_of(begin, end):
    text = (ROOT / 'tests/harness/test.sh').read_text()
    assert text.count(begin) == 1 and text.count(end) == 1
    return text[text.index(begin):text.index(end)]


def aggregation():
    block = block_of(BEGIN, END)
    stub = ('import os, sys\n'
            'sys.stdout.write(os.environ["STUB_LINES"])\n'
            'sys.stdout.flush()\n'
            'os._exit(int(os.environ["STUB_EXIT"]))\n')
    scenarios = [
        ('complete', 'PASS internal/a.pw\nPASS internal/b.pw\ninternal-harnesses: declared=2 pass=2 fail=0\n', 0, 2, []),
        ('one failure', 'PASS internal/a.pw\nFAIL internal/b.pw(no-arguments:stdout)\ninternal-harnesses: declared=2 pass=1 fail=1\n', 1,
         1, ['internal/b.pw(no-arguments:stdout)']),
        ('stops before its final line', 'PASS internal/a.pw\n', 1, 1, ['internal-harnesses(incomplete)']),
        ('prints nothing', '', 0, 0, ['internal-harnesses(incomplete)']),
        ('declares nothing', 'internal-harnesses: declared=0 pass=0 fail=0\n', 0, 0, ['internal-harnesses(incomplete)']),
        ('states another total', 'PASS internal/a.pw\nPASS internal/b.pw\ninternal-harnesses: declared=3 pass=2 fail=0\n', 0,
         2, ['internal-harnesses(incomplete)']),
        ('fails without a failing harness', 'PASS internal/a.pw\ninternal-harnesses: declared=1 pass=1 fail=0\n', 1,
         1, ['internal-harnesses(incomplete)']),
        ('succeeds with a failing harness', 'FAIL internal/a.pw(compile)\ninternal-harnesses: declared=1 pass=0 fail=1\n', 0,
         0, ['internal/a.pw(compile)', 'internal-harnesses(incomplete)']),
    ]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'tests/compiler').mkdir(parents=True)
        (root / 'tests/compiler/test-internal-harnesses.py').write_text(stub)
        for name, lines, code, passed, failed in scenarios:
            script = ('set -e\nfail=0; failed=""; PLEWC=unused; LC=unused; RUNTIME_DIR="$PWD"\n' + block
                      + 'echo "RESULT $ipass $fail$failed"\n')
            done = subprocess.run(['/bin/sh', '-c', script], cwd=root, capture_output=True, text=True, timeout=60,
                                  env={**os.environ, 'STUB_LINES': lines, 'STUB_EXIT': str(code)})
            expected = f'RESULT {passed} {len(failed)}' + ''.join(' ' + n for n in failed)
            assert done.returncode == 0 and done.stdout.splitlines()[-1:] == [expected], (name, expected, done.stdout, done.stderr)
            print('PASS internal-harness-gate/aggregation/' + name.replace(' ', '-'), flush=True)


def preparation():
    """The block that counts program preparation: each FAIL line once, and one more entry for a run that does not end as it says."""
    block = block_of('# program-preparation gate: begin\n', '# program-preparation gate: end\n')
    stub = ('import os, sys\n'
            'sys.stdout.write(os.environ["STUB_LINES"])\n'
            'sys.stdout.flush()\n'
            'os._exit(int(os.environ["STUB_EXIT"]))\n')
    scenarios = [
        ('complete', 'PASS a\nprogram-preparation: cases=1 fail=0\n', 0, []),
        ('one failing case', 'FAIL program-preparation/a\nPASS b\nprogram-preparation: cases=2 fail=1\n', 1, ['program-preparation/a']),
        ('a later section stops it', 'FAIL program-preparation/a\nPASS b\n', 1,
         ['program-preparation/a', 'program-preparation(incomplete)']),
        ('stops without a failing case', 'PASS a\n', 1, ['program-preparation(incomplete)']),
        ('prints nothing', '', 0, ['program-preparation(incomplete)']),
        ('runs no case', 'program-preparation: cases=0 fail=0\n', 0, ['program-preparation(incomplete)']),
        ('states another count', 'FAIL program-preparation/a\nprogram-preparation: cases=2 fail=2\n', 1,
         ['program-preparation/a', 'program-preparation(incomplete)']),
        ('fails after its final line', 'PASS a\nprogram-preparation: cases=1 fail=0\n', 1, ['program-preparation(incomplete)']),
        ('succeeds with a failing case', 'FAIL program-preparation/a\nprogram-preparation: cases=1 fail=1\n', 0,
         ['program-preparation/a', 'program-preparation(incomplete)']),
    ]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / 'tests/compiler/frontend').mkdir(parents=True)
        (root / 'tests/compiler/frontend/test-program-preparation.py').write_text(stub)
        for name, lines, code, failed in scenarios:
            script = 'set -e\nfail=0; failed=""; PLEWC=unused; RUNTIME_DIR="$PWD"\n' + block + 'echo "RESULT $fail$failed"\n'
            done = subprocess.run(['/bin/sh', '-c', script], cwd=root, capture_output=True, text=True, timeout=60,
                                  env={**os.environ, 'STUB_LINES': lines, 'STUB_EXIT': str(code)})
            expected = f'RESULT {len(failed)}' + ''.join(' ' + n for n in failed)
            assert done.returncode == 0 and done.stdout.splitlines()[-1:] == [expected], (name, expected, done.stdout, done.stderr)
            assert ('PASS program-preparation' in done.stdout.splitlines()) == (not failed), (name, done.stdout)
            print('PASS internal-harness-gate/program-preparation/' + name.replace(' ', '-'), flush=True)


def runner():
    manifest = json.loads((ROOT / 'tests/compiler/internal-harnesses.json').read_text())
    declared = {h['file']: h for h in manifest['harnesses']}
    # Four standalone harnesses that pass as declared, and one that is appended to its owning module.
    good, stdout, code, fault = (json.loads(json.dumps(declared[name])) for name in (
        'frontend/ArrayViewAdmission.pw', 'frontend/AssignmentFailureDomains.pw',
        'frontend/AuthoredTypeUseProvenance.pw', 'frontend/AssociatedReceiverApplicability.pw'))
    for harness in (good, stdout, code, fault):
        assert set(harness) == {'file', 'cases'} and len(harness['cases']) == 1 and not harness['cases'][0].get('args'), harness
    owned = [h for h in manifest['harnesses'] if 'owner' in h and 'adapters' not in h and 'cases' in h]
    stdout['cases'][0].pop('stdout_file', None)
    stdout['cases'][0]['stdout'] = 'not printed\n'
    code['cases'][0]['exit'] = 3
    fault['cases'][0]['args'] = ['\x00']
    anchor = dict(owned[0], adapters=['absent-anchor'])
    control = {'adapters': {'absent-anchor': [{'module': anchor['owner'], 'after': 'no line of the module is this text',
                                               'insert': '// never inserted'}]},
               'harnesses': [good, stdout, code, fault, anchor]}
    print('check internal-harness-gate: runner controls build four harnesses', flush=True)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'manifest.json'
        path.write_text(json.dumps(control))
        done = subprocess.run([sys.executable, '-B', str(RUNNER), '--manifest', str(path), '--out', str(Path(directory) / 'out')],
                              cwd=ROOT, capture_output=True, text=True, timeout=900)
    expected = sorted([
        f'PASS internal/{good["file"]}',
        f'FAIL internal/{stdout["file"]}(no-arguments:stdout)',
        f'FAIL internal/{code["file"]}(no-arguments:exit=0)',
        f'FAIL internal/{fault["file"]}(runner:ValueError)',
        f'FAIL internal/{anchor["file"]}(adapter:{anchor["owner"]})',
    ])
    lines = done.stdout.splitlines()
    assert done.returncode == 1, (done.returncode, done.stdout, done.stderr[-2000:])
    assert sorted(lines[:-1]) == expected and lines[-1] == 'internal-harnesses: declared=5 pass=1 fail=4', (lines, done.stderr[-2000:])
    assert not any(' ' in line[5:] for line in lines[:-1]), lines
    print('PASS internal-harness-gate/runner', flush=True)


if __name__ == '__main__':
    aggregation()
    preparation()
    runner()
