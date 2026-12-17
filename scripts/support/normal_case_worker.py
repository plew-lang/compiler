#!/usr/bin/env python3
"""Run one normal case in one process: `normal_case_worker.py PHASE SOURCE`.

tests/harness/case-phase.sh --worker hands each case to this script; the
dispatch (normal-case-dispatch.py) starts one per case and owns unexpected
exits and missing or malformed results. The steps of a case are those the
shell worker ran, each under the same supervision (process_watch: 60 seconds
without progress stop a step), with the same artifacts and result line; the
supervision, link progress, artifact and failure classification code runs
here as functions instead of one Python process per step (com-2ctw).

A case prints one line, `PASS <label>` or `FAIL <label>(<reason>)`, after its
receipt is published, and exits 0; it exits 1 when its scratch cannot be
owned or published, and 0 without a line when its expectation file is absent.
"""
import contextlib
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import types

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import compiler_failure_result
import native_build
import normal_case_artifacts
import process_watch

SANITIZER = re.compile(rb'ERROR: (Address|Leak)Sanitizer|AddressSanitizer:DEADLYSIGNAL')


class Interrupted(Exception):
    pass


def interrupt(number, frame):
    raise Interrupted(number)


class Result(Exception):
    def __init__(self, line):
        super().__init__(line)
        self.line = line


@contextlib.contextmanager
def redirected(stdin=None, stderr=None):
    """Point this process's standard input and error at files for one step, as `<` and `2>` did."""
    saved = []
    try:
        for descriptor, path, mode in ((0, stdin, os.O_RDONLY), (2, stderr, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)):
            if path is None:
                continue
            sys.stderr.flush()
            opened = os.open(path, mode, 0o644)
            saved.append((descriptor, os.dup(descriptor)))
            os.dup2(opened, descriptor)
            os.close(opened)
        yield
    finally:
        sys.stderr.flush()
        for descriptor, copy in reversed(saved):
            os.dup2(copy, descriptor)
            os.close(copy)


def watched(command, *, stdout=None, stdin=None, stderr=None):
    """`watch-command.py -- COMMAND`: the exit status, 124 for a stall, 128+n for a signal."""
    with open(os.devnull if stdout is None else stdout, 'wb') as output, redirected(stdin, stderr):
        return process_watch.run(list(map(str, command)), stdout=output, forward_signal=True)


def linked(command, log, stderr):
    """`native_build.py --clang --log LOG -- COMMAND`."""
    with redirected(None, stderr):
        return process_watch.run(native_build.prepared(command, clang=True), log_path=log, traced=True,
                                 forward_signal=True)


def source_rejection(command, stderr):
    """`watch-command.py -- compiler_failure_result.py --require-source-rejection -- COMMAND`."""
    def runner(command, *, env, pass_fds, **options):
        with open(os.devnull, 'wb') as output:
            return types.SimpleNamespace(returncode=process_watch.run(command, env=env, pass_fds=pass_fds, stdout=output,
                                                                               forward_signal=True),
                                         stdout=None, stderr=None)
    with redirected(None, stderr):
        try:
            result = compiler_failure_result.run_compiler(list(map(str, command)), runner=runner)
        except (OSError, ValueError) as error:
            print(f'compiler-result: {error}', file=sys.stderr)
            return 125
    if result.source_rejection:
        return 0
    return 1 if result.returncode == 0 else result.returncode


def read(path):
    """`$(cat PATH)`: the bytes without trailing newlines (the shell drops NUL bytes), and whether cat
    succeeded. Goldens are read through cat as the shell worker did: its read errors reach stderr and
    tests/tooling/test-required-goldens.py controls them there."""
    done = subprocess.run(['cat', str(path)], stdout=subprocess.PIPE)
    return done.stdout.replace(b'\0', b'').rstrip(b'\n'), done.returncode == 0


def text(path):
    return read(path)[0]


def contains(path, pattern):
    """`grep -qF PATTERN PATH`: some line of the file contains one of the pattern's lines."""
    lines = Path(path).read_bytes().split(b'\n')
    if lines and lines[-1] == b'':
        lines.pop()
    return any(part in line for line in lines for part in pattern.split(b'\n'))


def linker_inputs():
    return [os.environ.get('PLEW_RT', ''), *os.environ.get('PLEW_LD', '').split()]


def run_case(source, scratch):
    compiler = os.environ['PLEWC']
    name = Path(source).stem
    out = ROOT / 'tests/fixtures/run' / (name + '.out')
    if not out.is_file():
        return None
    ll, binary = scratch / f't_{name}.ll', scratch / f't_{name}'
    if watched([compiler, source], stdout=ll, stderr=scratch / 'compile.stderr'):
        raise Result(f'FAIL {name}(reject)')
    # A run test may pin a backend-facing invariant whose observable runtime
    # behaviour is intentionally identical to an older lowering. `.ll.expect`
    # contains one stable literal required in the generated LLVM.
    expect = ROOT / 'tests/fixtures/run' / (name + '.ll.expect')
    if expect.is_file() and not contains(ll, text(expect)):
        raise Result(f'FAIL {name}(ir)')
    # Runtime output cannot detect an unnecessary metadata read. Check the
    # final-owner release branches in the actual generated LLVM for this fixture.
    if name == 'array_drop_count' and subprocess.run(
            ['python3', './tests/compiler/codegen/test-array-release-count.py', ll], stdout=subprocess.DEVNULL).returncode:
        raise Result(f'FAIL {name}(release-count-ir)')
    extra = ROOT / 'tests/fixtures/run' / (name + '.c')
    extra = [f'tests/fixtures/run/{name}.c'] if extra.is_file() else []
    if linked(['clang', '-w', ll, *linker_inputs()[:1], *extra, *linker_inputs()[1:], '-o', binary],
              f'{binary}.link.trace.log', scratch / 'link.stderr'):
        raise Result(f'FAIL {name}(link)')
    infile = ROOT / 'tests/fixtures/run' / (name + '.in')
    status = watched([binary], stdout=f'{binary}.stdout', stdin=infile if infile.is_file() else None,
                     stderr=scratch / 'run.stderr')
    if status:
        raise Result(f'FAIL {name}(exit:{status})')
    # An .out.exact companion opts into byte equality, including trailing newlines.
    if Path(str(out) + '.exact').is_file():
        same = Path(f'{binary}.stdout').read_bytes() == out.read_bytes()
    else:
        same = text(f'{binary}.stdout') == text(out)
    raise Result(f'PASS {name}' if same else f'FAIL {name}')


def panic_case(source, scratch):
    if not Path(source).is_file():
        return None
    name = Path(source).stem
    want = text(ROOT / 'tests/fixtures/panic' / (name + '.panic'))
    ll, binary, errors = scratch / f't_panic_{name}.ll', scratch / f't_panic_{name}', scratch / f't_panic_{name}.err'
    if watched([os.environ['PLEWC'], source], stdout=ll, stderr=scratch / 'compile.stderr'):
        raise Result(f'FAIL panic/{name}(reject)')
    if linked(['clang', '-w', ll, *linker_inputs(), '-o', binary], f'{binary}.link.trace.log', scratch / 'link.stderr'):
        raise Result(f'FAIL panic/{name}(link)')
    code = watched([binary], stderr=errors)
    if code == 134 and contains(errors, want):
        raise Result(f'PASS panic/{name}')
    raise Result(f'FAIL panic/{name}(exit={code})')


def reject_case(source, scratch, label, want):
    errors = scratch / f't_{label.replace("/", "_")}.err'
    code = source_rejection([os.environ['PLEWC'], source], errors)
    if code >= 128:
        raise Result(f'FAIL {label}(crash={code})')
    if code:
        raise Result(f'FAIL {label}(classification={code})')
    if SANITIZER.search(Path(errors).read_bytes()):
        raise Result(f'FAIL {label}(sanitizer)')
    if want.is_file() and not contains(errors, text(want)):
        raise Result(f'FAIL {label}(diagnostic)')
    raise Result(f'PASS {label}')


def part_case(source, scratch):
    if not Path(source).is_file():
        return None
    directory = Path(source).parent
    name = directory.name
    ll, binary = scratch / f't_part_{name}.ll', scratch / f't_part_{name}'
    if watched([os.environ['PLEWC'], source], stdout=ll, stderr=scratch / 'compile.stderr'):
        raise Result(f'FAIL part/{name}(reject)')
    if linked(['clang', '-w', ll, *linker_inputs(), '-o', binary], f'{binary}.link.trace.log', scratch / 'link.stderr'):
        raise Result(f'FAIL part/{name}(link)')
    raw = Path(f'{binary}.stdout')
    status = watched([binary], stdout=raw, stderr=scratch / 'run.stderr')
    got = text(raw)
    raw.unlink()
    Path(f'{binary}.stdout.normalized').write_bytes(got)
    if status:
        raise Result(f'FAIL part/{name}(exit:{status})')
    expected, readable = read(directory / 'Main.out')
    if not readable:
        raise Result(f'FAIL part/{name}(golden)')
    raise Result(f'PASS part/{name}' if got == expected else f'FAIL part/{name}')


def case(phase, source, scratch):
    if phase == 'run':
        return run_case(source, scratch)
    if phase == 'panic':
        return panic_case(source, scratch)
    if phase == 'part':
        return part_case(source, scratch)
    if not Path(source).is_file():
        return None
    if phase == 'reject':
        name = Path(source).stem
        return reject_case(source, scratch, f'reject/{name}', ROOT / 'tests/fixtures/reject' / (name + '.err'))
    name = Path(source).parent.name
    return reject_case(source, scratch, f'partreject/{name}', Path(source).parent / 'Main.err')


def judged(phase, source):
    parent = os.environ.get('_PLEW_NORMAL_CASE_ROOT') or ROOT / 'tmp/normal-cases'
    try:
        scratch = normal_case_artifacts.begin(parent, phase, Path(source))
    except (OSError, ValueError, KeyError) as error:
        print(f'plewc: normal case artifact error: {error}', file=sys.stderr)
        return 1
    os.environ['TMPDIR'] = f'{scratch}/'
    try:
        case(phase, source, scratch)
        return 0
    except Result as result:
        try:
            normal_case_artifacts.finish(scratch, result.line)
        except (OSError, ValueError, KeyError) as error:
            print(f'plewc: normal case artifact error: {error}', file=sys.stderr)
            return 1
        print(result.line, flush=True)
        return 0


def main(phase, source):
    os.chdir(ROOT)
    # The signals process_watch stops a step for; any other ends the process, as it ended the shell.
    for number in (signal.SIGINT, signal.SIGTERM):
        signal.signal(number, interrupt)
    try:
        return judged(phase, source)
    except Interrupted as interruption:
        # A cancelled case publishes no result, as the shell worker that the signal ended did not.
        return 128 + interruption.args[0]


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('run', 'panic', 'reject', 'part', 'partreject'):
        print(f'unknown normal worker: {" ".join(sys.argv[1:2])}', file=sys.stderr)
        raise SystemExit(1)
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
