#!/usr/bin/env python3
"""Build and run every internal compiler harness declared in internal-harnesses.json.

A harness is a Plew program that imports or extends the compiler source and
checks an implementation contract. The manifest declares how each one is built
and every invocation with its exact expected result:

  file    path under tests/compiler
  owner   absent: compile the file where it is. A module name: append the file
          to a private copy of src/<owner>.pw and compile that copy, so the
          harness reads the module's private declarations.
  cases   args, and the expected stdout/stderr either inline or as a file
          under tests/compiler. An omitted stream must be empty. exit is 0
          unless stated.

One result line per harness: `PASS internal/<file>` or
`FAIL internal/<file>(<stage>)`. A harness that does not compile or link fails.
"""
import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'tests/compiler'
sys.path.insert(0, str(ROOT / 'scripts/support'))
import clang_environment
import llvm_link
import native_build

RUN_SECONDS = 120


def load(manifest):
    """Return the declared harnesses, or raise ValueError naming the first invalid entry."""
    data = json.loads(manifest.read_text())
    harnesses = data.get('harnesses')
    if not isinstance(harnesses, list) or not harnesses:
        raise ValueError('no harness is declared')
    seen = set()
    for harness in harnesses:
        name = harness.get('file')
        if not isinstance(name, str) or not (BASE / name).is_file():
            raise ValueError(f'declared harness is missing: {name}')
        if name in seen:
            raise ValueError(f'harness is declared twice: {name}')
        seen.add(name)
        if set(harness) - {'file', 'owner', 'cases'}:
            raise ValueError(f'unknown key in {name}')
        owner = harness.get('owner')
        if owner is not None and not (ROOT / 'src' / (str(owner) + '.pw')).is_file():
            raise ValueError(f'owning module of {name} is missing: {owner}')
        cases = harness.get('cases')
        if not isinstance(cases, list) or not cases:
            raise ValueError(f'{name} declares no case')
        arguments = set()
        for case in cases:
            if set(case) - {'args', 'stdout', 'stdout_file', 'stderr', 'stderr_file', 'exit'}:
                raise ValueError(f'unknown case key in {name}')
            args = case.get('args', [])
            if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
                raise ValueError(f'invalid arguments in {name}')
            if tuple(args) in arguments:
                raise ValueError(f'{name} declares one invocation twice: {args}')
            arguments.add(tuple(args))
            for stream in ('stdout', 'stderr'):
                if stream in case and stream + '_file' in case:
                    raise ValueError(f'{name} gives {stream} twice')
                if stream in case and not isinstance(case[stream], str):
                    raise ValueError(f'invalid {stream} in {name}')
                expected = case.get(stream + '_file')
                if expected is not None and not (BASE / expected).is_file():
                    raise ValueError(f'expected {stream} of {name} is missing: {expected}')
            if not isinstance(case.get('exit', 0), int):
                raise ValueError(f'invalid exit in {name}')
    return harnesses


def expected(case, stream):
    if stream + '_file' in case:
        return (BASE / case[stream + '_file']).read_bytes()
    return case.get(stream, '').encode()


class Runner:
    def __init__(self, compiler, config, out):
        self.compiler, self.config, self.out = compiler, config, out
        self.lock = threading.Lock()

    def stage(self, work, name, command, *, clang=False, output=None):
        completed = native_build.logged(command, stdout_path=output or work / (name + '.stdout'),
                                        stderr_path=work / (name + '.stderr'),
                                        trace_log=work / (name + '.trace.log'), clang=clang,
                                        cwd=ROOT, check=False)
        return completed.returncode == 0

    def prepare(self, reuse=None):
        self.out.mkdir(parents=True, exist_ok=True)
        self.clang = llvm_link.selected_clang(self.config)
        self.libdir = subprocess.check_output([self.config, '--libdir'], text=True).strip()
        if reuse is not None:
            self.runtime = reuse / 'runtime.o'
            self.backend = json.loads((reuse / 'backend.json').read_text())
            return self.runtime.is_file()
        shared = self.out / 'shared'
        if shared.exists():
            shutil.rmtree(shared)
        shared.mkdir()
        runtime = shared / 'runtime.c'
        if not self.stage(shared, 'runtime', [self.compiler, '--runtime'], output=runtime):
            return False
        self.runtime = shared / 'runtime.o'
        if not self.stage(shared, 'runtime-object', [self.clang, '-w', '-c', runtime, '-o', self.runtime], clang=True):
            return False
        self.backend = llvm_link.compiler_backend(self.config, shared / 'backend.o')
        (shared / 'backend.json').write_text(json.dumps(self.backend))
        return True

    def build(self, harness, work):
        source = BASE / harness['file']
        owner = harness.get('owner')
        if owner is None:
            entry = source.relative_to(ROOT)
        else:
            snapshot = work / 'source'
            shutil.copytree(ROOT / 'src', snapshot / 'src')
            entry = snapshot / 'src' / (owner + '.pw')
            original = entry.read_bytes()
            entry.write_bytes(original + b'\n' + source.read_bytes())
            manifest = (ROOT / 'Plew.toml').read_text()
            manifest = re.sub(r'path\s*=\s*"([^"]+)"',
                              lambda m: 'path = ' + json.dumps(os.path.relpath((ROOT / m[1]).resolve(), snapshot)), manifest)
            (snapshot / 'Plew.toml').write_text(manifest)
            if (ROOT / 'Plew.lock').exists():
                shutil.copy2(ROOT / 'Plew.lock', snapshot / 'Plew.lock')
        ir = work / 'harness.ll'
        if not self.stage(work, 'compile', [self.compiler, '--trace-phases', entry], output=ir):
            return 'compile'
        if owner is not None:
            # The compiler read the copy; the tracked module must be what it extends.
            if not entry.read_bytes().startswith((ROOT / 'src' / (owner + '.pw')).read_bytes() + b'\n'):
                return 'owner-changed'
            shutil.rmtree(work / 'source')
        if not self.stage(work, 'link', [self.clang, '-O0', '-w', ir, self.runtime, *self.backend,
                                         '-L' + self.libdir, '-lLLVM', '-o', work / 'harness'], clang=True):
            return 'link'
        ir.unlink()
        return None

    def run_case(self, harness, work, index, case):
        # Result labels carry no whitespace: the harness splits failures on it.
        args = case.get('args', [])
        label = '+'.join(re.sub(r'\s', '_', a) for a in args) if args else 'no-arguments'
        try:
            completed = subprocess.run([str(work / 'harness'), *args], cwd=ROOT, capture_output=True, timeout=RUN_SECONDS)
        except subprocess.TimeoutExpired:
            return f'{label}:timeout'
        (work / f'case-{index}.stdout').write_bytes(completed.stdout)
        (work / f'case-{index}.stderr').write_bytes(completed.stderr)
        if completed.returncode != case.get('exit', 0):
            return f'{label}:exit={completed.returncode}'
        if completed.stdout != expected(case, 'stdout'):
            return f'{label}:stdout'
        if completed.stderr != expected(case, 'stderr'):
            return f'{label}:stderr'
        return None

    def one(self, harness):
        name = harness['file']
        work = self.out / name[:-3].replace('/', '__')
        if work.exists():
            shutil.rmtree(work)
        work.mkdir(parents=True)
        failure = self.build(harness, work)
        if failure is None:
            failures = [f for f in (self.run_case(harness, work, i, c) for i, c in enumerate(harness['cases'])) if f]
            failure = ','.join(failures) if failures else None
        if failure is None:
            shutil.rmtree(work)
            line = f'PASS internal/{name}'
        else:
            (work / 'failure.txt').write_text(failure + '\n')
            line = f'FAIL internal/{name}({failure})'
        with self.lock:
            print(line, flush=True)
            print(f'plewc: internal harness {name} finished', file=sys.stderr, flush=True)
        return failure is None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--manifest', type=Path, default=BASE / 'internal-harnesses.json')
    parser.add_argument('--out', type=Path, default=ROOT / 'tmp/internal-harnesses')
    parser.add_argument('--only', action='append', default=[], help='run the harness with this file or stem')
    parser.add_argument('--shared', type=Path,
                        help='reuse the runtime and backend objects a previous run left in this directory '
                             '(focused reruns with the same compiler; the harness never passes it)')
    parser.add_argument('--jobs', type=int,
                        default=int(os.environ.get('PLEW_TEST_JOBS') or os.environ.get('JOBS') or '1'))
    args = parser.parse_args()
    try:
        harnesses = load(args.manifest)
    except (ValueError, OSError, json.JSONDecodeError) as error:
        print(f'FAIL internal-harnesses(manifest: {error})', flush=True)
        return 1
    if args.only:
        selected = [h for h in harnesses if h['file'] in args.only or Path(h['file']).stem in args.only]
        if len(selected) != len(set(args.only)):
            print('FAIL internal-harnesses(selection: an --only name matches no declared harness)', flush=True)
            return 1
        harnesses = selected
    if args.jobs <= 0:
        print('FAIL internal-harnesses(invalid worker count)', flush=True)
        return 1
    clang_environment.apply()
    compiler = Path(os.environ.get('PLEWC', ROOT / 'bin/plewc')).absolute()
    config = os.environ.get('LLVM_CONFIG', '/opt/homebrew/opt/llvm/bin/llvm-config')
    runner = Runner(compiler, config, args.out.resolve())
    print(f'plewc: internal harnesses started ({len(harnesses)} harnesses; {args.jobs} workers)', file=sys.stderr, flush=True)
    if not runner.prepare(args.shared.resolve() if args.shared else None):
        print('FAIL internal-harnesses(shared runtime)', flush=True)
        return 1
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(runner.one, harnesses))
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
