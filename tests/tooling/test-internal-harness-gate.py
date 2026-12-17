#!/usr/bin/env python3
"""Controls of the internal harness gate: what its runner reports and what the normal harness counts.

1. The aggregation block of tests/harness/test.sh, run with stand-in runners:
   complete results are counted as they are; a runner that stops before its
   final line, prints nothing, states another total, or exits against its own
   results adds `internal-harnesses(incomplete)`.
2. The block that counts program preparation (a unit of
   tests/harness/normal-checks.sh), the same way: each failing case
   once, and `program-preparation(incomplete)` for a run that stops in a later
   section, runs no case, or exits against its own lines.
3. The runner itself on a scratch copy of the committed manifest: of five
   members of one combined program that does not import the compiler
   (tests/compiler/frontend/GateControl/Tests.pw), built once, a correct declaration passes
   while a wrong stdout, a wrong exit, a member that panics and a fault inside
   the runner each give their own FAIL line without whitespace; an adapter
   whose anchor line is absent fails its own harness; the final line adds up
   and the exit is 1. A program that does not build fails each member with
   the program's stage, and a main that does not dispatch exactly the
   declared members fails the manifest.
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


def block_of(begin, end, profile='test.sh'):
    text = (ROOT / 'tests/harness' / profile).read_text()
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
    block = block_of('# program-preparation gate: begin\n', '# program-preparation gate: end\n', 'normal-checks.sh')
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
    # Five members of tests/compiler/frontend/GateControl/Tests.pw, a combined program that does not import the
    # compiler, and one harness appended alone to its owning module. Each member prints its own name, so a member
    # started under another name fails.
    program = 'frontend/GateControl/Tests.pw'
    assert program not in manifest['programs'], program
    manifest['programs'][program] = {}

    def member(stem, case):
        harness = {'file': f'frontend/GateControl/{stem}.pw', 'program': program, 'cases': [case]}
        manifest['harnesses'].append(harness)
        return harness
    good = member('Passes', {'stdout': 'Passes\n'})
    stdout = member('PrintsOther', {'stdout': 'not printed\n'})
    code = member('ExitsOther', {'stdout': 'ExitsOther\n', 'exit': 3})
    # A member that panics ends its own process, not the program's other runs.
    panic = member('Panics', {})
    fault = member('RunnerFault', {'stdout': 'RunnerFault\n', 'args': ['\x00']})
    anchor = next(h for h in manifest['harnesses'] if 'owner' in h and 'program' not in h and 'adapters' not in h and 'cases' in h)
    anchor['adapters'] = ['absent-anchor']
    manifest['adapters']['absent-anchor'] = [{'module': anchor['owner'], 'after': 'no line of the module is this text',
                                              'insert': '// never inserted'}]
    chosen = [good, stdout, code, panic, fault, anchor]
    print('check internal-harness-gate: runner controls build one program and one harness', flush=True)
    with tempfile.TemporaryDirectory() as directory:
        path, out = Path(directory) / 'manifest.json', Path(directory) / 'out'

        def run(control, names, environment=None, extra=()):
            path.write_text(json.dumps(control))
            only = [a for n in names for a in ('--only', n)]
            return subprocess.run([sys.executable, '-B', str(RUNNER), '--manifest', str(path), '--out', str(out), *only, *extra],
                                  cwd=ROOT, capture_output=True, text=True, timeout=1800, env={**os.environ, **(environment or {})})

        done = run(manifest, [h['file'] for h in chosen])
        expected = sorted([
            f'PASS internal/{good["file"]}',
            f'FAIL internal/{stdout["file"]}(no-arguments:stdout)',
            f'FAIL internal/{code["file"]}(no-arguments:exit=0)',
            f'FAIL internal/{panic["file"]}(no-arguments:exit=134)',
            f'FAIL internal/{fault["file"]}(runner:ValueError)',
            f'FAIL internal/{anchor["file"]}(adapter:{anchor["owner"]})',
        ])
        lines = done.stdout.splitlines()
        assert done.returncode == 1, (done.returncode, done.stdout, done.stderr[-2000:])
        assert sorted(lines[:-1]) == expected and lines[-1] == 'internal-harnesses: declared=6 pass=1 fail=5', (lines, done.stderr[-2000:])
        assert not any(' ' in line[5:] for line in lines[:-1]), lines
        assert done.stderr.count(f'check internal/{program}: built') == 1, done.stderr[-2000:]
        print('PASS internal-harness-gate/runner', flush=True)

        # A program that does not build fails each selected member under its own name, with the program's stage.
        failed = run(manifest, [good['file'], stdout['file']], {'PLEWC': '/usr/bin/false'}, ('--shared', str(out / 'shared')))
        assert failed.returncode == 1 and sorted(failed.stdout.splitlines()) == sorted([
            f'FAIL internal/{good["file"]}(program:compile)', f'FAIL internal/{stdout["file"]}(program:compile)',
            'internal-harnesses: declared=2 pass=0 fail=2']), (failed.stdout, failed.stderr[-2000:])
        print('PASS internal-harness-gate/program-build-failure', flush=True)

        # The main of a program dispatches exactly its declared members.
        manifest['harnesses'] = [h for h in manifest['harnesses'] if h is not good]
        dropped = run(manifest, [stdout['file']])
        assert dropped.returncode == 1 and dropped.stdout.splitlines() == [
            f'FAIL internal-harnesses(manifest:the_main_of_{program}_does_not_dispatch_exactly_its_members)'], dropped.stdout
        print('PASS internal-harness-gate/program-dispatch', flush=True)


if __name__ == '__main__':
    aggregation()
    preparation()
    runner()
