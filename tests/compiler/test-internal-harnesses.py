#!/usr/bin/env python3
"""Build and run every internal compiler harness declared in internal-harnesses.json.

A harness is a Plew program that imports or extends the compiler source and
checks an implementation contract. The manifest declares how each one is built
and every invocation with its exact expected result:

  file    path under tests/compiler
  owner   absent: compile the file where it is. A module name: append the file
          to a private copy of src/<owner>.pw and compile that copy, so the
          harness reads the module's private declarations.
  adapters names of entries in the manifest's top-level `adapters`. An
          adapter is a list of test-only edits applied to the private copy of
          the source before the harness is compiled: `append` adds text to
          the end of a module (an accessor to private state), `after` or
          `before` plus `insert` adds lines next to the one line of a module
          that equals it (an observation point inside a body). A line that
          is missing or occurs more than once fails the harness.
  cases   args, and the expected stdout/stderr either inline or as a file
          under tests/compiler. An omitted stream must be empty. exit is 0
          unless stated. A case runs under the worker watch of
          scripts/support/watch-command.py, as every worker of the suite: 60
          seconds without progress stop it (`:stalled`), and a death by
          signal n reads as exit 128+n. `timeout` takes a case that analyses
          a large input out of the watch and limits its run to that many
          seconds instead. `stdout_module: true` replaces the stdout comparison
          for a harness that prints an LLVM module whose bytes depend on the
          host: the module is linked with the runtime and run, and must exit
          0 without output.

  program path under tests/compiler of the test program the harness is a
          member of (see `programs` below). Absent: the harness is a program of
          its own, built and run alone.
  asan    true: the harness also belongs to the ASan profile. `--asan` builds
          only these, instrumented together with the runtime and the native
          backend, and runs their cases under ASan and LeakSanitizer; a report
          is runtime stderr or a wrong exit, so the same comparison fails.

  checker instead of cases: a script under tests/compiler that owns the
          cases of a probe whose inputs it generates. It runs as
          `<checker> --probe <built harness> --std std --out <directory>` and
          must exit 0 after printing at least one `PASS <case>` line and no
          `FAIL <case>` line.

The top-level `programs` declares the combined test programs: path under
tests/compiler -> {}, optionally with "owner": <module> and "asan": true (the
ASan profile builds the program instrumented and runs all its members). A program is built once and
started once per invocation of a member, with the member's stem as the first
argument and the case's args after it, so every member keeps its own process,
streams, exit status and result line. Its file holds the program's `main`,
which reads the stem and calls `test<stem>()`; the runner checks that its
dispatch lines name exactly the declared members. A member is a harness whose
`main` became `test<stem>()` (`pub` unless appended) and whose argument
indices start at 2. Without an owner, the members are modules the program
`use`s, under the program's directory. With an owner, every member and then
the program file are appended to one private copy of src/<owner>.pw. A
member has no checker, adapter or asan, and its owner is the program's. A
member that does not compile stops its whole program; such a test stays a
program of its own until it is repaired.

One result line per harness: `PASS internal/<file>` or
`FAIL internal/<file>(<stage>)`, without whitespace. A harness that does not
compile or link fails, and a fault of the runner while it handles a harness
is that harness's failure. The last line is
`internal-harnesses: declared=<n> pass=<p> fail=<f>`; a caller that does not
find it, or whose count of result lines differs, has not seen a complete run
(controls: tests/tooling/test-internal-harness-gate.py).
"""
import argparse
import collections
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

DISPATCH = re.compile(r'^    if name == "(\w+)" \{ test\1\(\) return \}$', re.M)
DISPATCH_ANY = re.compile(r'if name ==')
MAIN = re.compile(r'^\s*(pub\s+)?(async\s+)?fn main\(', re.M)
WATCH = ROOT / 'scripts/support/watch-command.py'
CHECKER_SECONDS = 900


def watched(command, environment):
    """Run one case as a watched worker; None when it made no progress for 60 seconds."""
    completed = subprocess.run([sys.executable, '-B', str(WATCH), '--', *command], cwd=ROOT,
                               capture_output=True, env=environment)
    if completed.returncode == 124 and completed.stderr.rstrip(b'\n').rsplit(b'\n', 1)[-1].startswith(b'trace-command: state=stalled '):
        return None
    return completed


def load(manifest):
    """Return the declared harnesses, or raise ValueError naming the first invalid entry."""
    data = json.loads(manifest.read_text())
    harnesses = data.get('harnesses')
    adapters = data.get('adapters', {})
    if not isinstance(adapters, dict):
        raise ValueError('adapters is not a table')
    for adapter, edits in adapters.items():
        if not isinstance(edits, list) or not edits:
            raise ValueError(f'adapter {adapter} has no edit')
        for edit in edits:
            if not isinstance(edit, dict) or set(edit) not in ({'module', 'append'}, {'module', 'after', 'insert'}, {'module', 'before', 'insert'}):
                raise ValueError(f'invalid edit in adapter {adapter}')
            if not all(isinstance(v, str) and v for v in edit.values()):
                raise ValueError(f'invalid edit in adapter {adapter}')
            if not (ROOT / 'src' / (edit['module'] + '.pw')).is_file():
                raise ValueError(f'module of adapter {adapter} is missing: {edit["module"]}')
    programs = data.get('programs', {})
    if not isinstance(programs, dict):
        raise ValueError('programs is not a table')
    for path, program in programs.items():
        if not isinstance(program, dict) or set(program) - {'owner', 'asan'} or program.get('asan', True) is not True:
            raise ValueError(f'invalid program {path}')
        if not (BASE / path).is_file() or BASE.resolve() not in (BASE / path).resolve().parents:
            raise ValueError(f'program is missing: {path}')
        owner = program.get('owner')
        if owner is not None and not (ROOT / 'src' / (str(owner) + '.pw')).is_file():
            raise ValueError(f'owning module of program {path} is missing: {owner}')
    used = set()
    if not isinstance(harnesses, list) or not harnesses:
        raise ValueError('no harness is declared')
    seen = set()
    for harness in harnesses:
        name = harness.get('file')
        if not isinstance(name, str) or not (BASE / name).is_file():
            raise ValueError(f'declared harness is missing: {name}')
        if BASE.resolve() not in (BASE / name).resolve().parents:
            raise ValueError(f'declared harness is outside tests/compiler: {name}')
        if name in seen:
            raise ValueError(f'harness is declared twice: {name}')
        seen.add(name)
        if set(harness) - {'file', 'owner', 'adapters', 'cases', 'checker', 'asan', 'program'}:
            raise ValueError(f'unknown key in {name}')
        owner = harness.get('owner')
        if owner is not None and not (ROOT / 'src' / (str(owner) + '.pw')).is_file():
            raise ValueError(f'owning module of {name} is missing: {owner}')
        names = harness.get('adapters', [])
        if not isinstance(names, list) or len(set(names)) != len(names) or not all(n in adapters for n in names):
            raise ValueError(f'{name} names an undeclared adapter or one twice')
        if names and owner is None:
            raise ValueError(f'{name} uses an adapter without an owning module')
        used.update(names)
        harness['edits'] = [edit for n in names for edit in adapters[n]]
        if harness.get('asan', True) is not True:
            raise ValueError(f'invalid asan in {name}')
        if 'program' in harness:
            program = harness['program']
            if program not in programs:
                raise ValueError(f'{name} names an undeclared program')
            if names or 'checker' in harness or 'asan' in harness or programs[program].get('owner') != harness.get('owner'):
                raise ValueError(f'{name} cannot be a member of {program}')
            if owner is None and BASE.resolve() / Path(program).parent not in (BASE / name).resolve().parents:
                raise ValueError(f'{name} is outside the directory of {program}')
        checker = harness.get('checker')
        if checker is not None:
            if 'asan' in harness or 'cases' in harness or not isinstance(checker, str) or not (BASE / checker).is_file():
                raise ValueError(f'invalid checker of {name}')
            continue
        cases = harness.get('cases')
        if not isinstance(cases, list) or not cases:
            raise ValueError(f'{name} declares no case')
        arguments = set()
        for case in cases:
            if set(case) - {'args', 'stdout', 'stdout_file', 'stdout_module', 'stderr', 'stderr_file', 'exit', 'timeout'}:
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
            if 'stdout_module' in case and (case['stdout_module'] is not True or 'stdout' in case or 'stdout_file' in case):
                raise ValueError(f'invalid stdout_module in {name}')
            if not isinstance(case.get('exit', 0), int) or isinstance(case.get('exit', 0), bool):
                raise ValueError(f'invalid exit in {name}')
            limit = case.get('timeout', 1)
            if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
                raise ValueError(f'invalid timeout in {name}')
    if set(adapters) - used:
        raise ValueError(f'adapter is declared and unused: {sorted(set(adapters) - used)[0]}')
    for path, program in programs.items():
        members = [h for h in harnesses if h.get('program') == path]
        stems = [Path(h['file']).stem for h in members]
        if not members or len(set(stems)) != len(stems):
            raise ValueError(f'program {path} has no member or two with one stem')
        text = (BASE / path).read_text()
        if sorted(DISPATCH.findall(text)) != sorted(stems) or len(DISPATCH_ANY.findall(text)) != len(stems):
            raise ValueError(f'the main of {path} does not dispatch exactly its members')
        for member in members:
            source = (BASE / member['file']).read_text()
            stem = Path(member['file']).stem
            if MAIN.search(source) or not re.search(r'^(pub )?fn test' + stem + r'\(\) \{', source, re.M):
                raise ValueError(f'member {member["file"]} has a main or no test{stem}()')
        program['members'] = members
    return harnesses, programs


def composed(owner, sources, edits):
    """Return {module: bytes} of every module the harness changes, or the module whose insertion line is not unique."""
    texts = {}

    def text(module):
        if module not in texts:
            texts[module] = (ROOT / 'src' / (module + '.pw')).read_text()
        return texts[module]

    for edit in edits:
        current = text(edit['module'])
        if 'append' in edit:
            continue
        lines = current.split('\n')
        anchor = edit.get('after', edit.get('before'))
        if lines.count(anchor) != 1:
            return edit['module']
        at = lines.index(anchor) + ('after' in edit)
        texts[edit['module']] = '\n'.join(lines[:at] + [edit['insert']] + lines[at:])
    for edit in edits:
        if 'append' in edit:
            texts[edit['module']] = text(edit['module']) + '\n' + edit['append'] + '\n'
    texts[owner] = text(owner) + ''.join('\n' + source.read_text() for source in sources)
    return {module: value.encode() for module, value in texts.items()}


def expected(case, stream):
    if stream + '_file' in case:
        return (BASE / case[stream + '_file']).read_bytes()
    return case.get(stream, '').encode()


class Runner:
    def __init__(self, compiler, config, out, asan=False):
        self.compiler, self.config, self.out, self.asan = compiler, config, out, asan
        self.sanitize = ['-fsanitize=address', '-fno-omit-frame-pointer'] if asan else []
        # LeakSanitizer reports at exit; without it a leaked failure event would pass.
        self.environment = dict(os.environ, ASAN_OPTIONS='detect_leaks=1:abort_on_error=0') if asan else None
        self.lock = threading.Lock()
        self.done, self.total, self.passed = 0, 0, 0
        self.programs, self.outcome = {}, {}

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
        if not self.stage(shared, 'runtime-object', [self.clang, '-w', *self.sanitize, '-c', runtime, '-o', self.runtime], clang=True):
            return False
        self.backend = llvm_link.compiler_backend(self.config, shared / 'backend.o', sanitize=self.asan, shared=True)
        (shared / 'backend.json').write_text(json.dumps(self.backend))
        return True

    def build(self, harness, work):
        return self.build_from(harness.get('owner'), [BASE / harness['file']], harness['edits'], work)

    def build_from(self, owner, sources, edits, work, combined=False):
        """Build the program whose last source is its entry (or, with an owner, is appended last)."""
        if owner is None:
            entry = sources[-1].relative_to(ROOT)
        else:
            snapshot = work / 'source'
            shutil.copytree(ROOT / 'src', snapshot / 'src')
            entry = snapshot / 'src' / (owner + '.pw')
            changed = composed(owner, sources, edits)
            if isinstance(changed, str):
                return 'adapter:' + changed
            for module, content in changed.items():
                (snapshot / 'src' / (module + '.pw')).write_bytes(content)
            manifest = (ROOT / 'Plew.toml').read_text()
            manifest = re.sub(r'path\s*=\s*"([^"]+)"',
                              lambda m: 'path = ' + json.dumps(os.path.relpath((ROOT / m[1]).resolve(), snapshot)), manifest)
            (snapshot / 'Plew.toml').write_text(manifest)
            if (ROOT / 'Plew.lock').exists():
                shutil.copy2(ROOT / 'Plew.lock', snapshot / 'Plew.lock')
        ir = work / 'harness.ll'
        if not self.stage(work, 'compile', [self.compiler, '--trace-phases', *(['--asan'] if self.asan else []), entry], output=ir):
            return 'compile'
        if owner is not None:
            # The compiler read the copies; the tracked modules must still be what they extend.
            again = composed(owner, sources, edits)
            if again != changed or any((snapshot / 'src' / (m + '.pw')).read_bytes() != c for m, c in changed.items()):
                return 'owner-changed'
            shutil.rmtree(work / 'source')
        module = ir
        if self.asan:
            # `--asan` only marks the definitions; the pass that adds the checks runs here.
            module = work / 'harness.inst.bc'
            if not self.stage(work, 'instrument', [Path(self.clang).with_name('opt'), '-debug-pass-manager', '-passes=asan',
                                                   ir, '-o', module]):
                return 'instrument'
            ir.unlink()
        # The machine code of a combined program reports no IR pass and takes up to a minute idle,
        # two to three times that in the suite: its machine passes are the progress the supervisor
        # needs (com-siw1).
        detail = ['-mllvm', '-debug-pass=Executions'] if combined else []
        if not self.stage(work, 'link', [self.clang, '-O0', '-w', *detail, *self.sanitize, module, self.runtime, *self.backend,
                                         '-L' + self.libdir, '-lLLVM', '-o', work / 'harness'], clang=True):
            return 'link'
        module.unlink()
        return None

    def run_case(self, harness, work, index, case, binary=None, prefix=()):
        # Result labels carry no whitespace: the harness splits failures on it.
        args = case.get('args', [])
        label = '+'.join(re.sub(r'\s', '_', a) for a in args) if args else 'no-arguments'
        command = [str(binary or work / 'harness'), *prefix, *args]
        if 'timeout' in case:
            try:
                completed = subprocess.run(command, cwd=ROOT, capture_output=True, env=self.environment,
                                           timeout=case['timeout'])
            except subprocess.TimeoutExpired:
                return f'{label}:timeout'
        else:
            completed = watched(command, self.environment)
            if completed is None:
                return f'{label}:stalled'
        (work / f'case-{index}.stdout').write_bytes(completed.stdout)
        (work / f'case-{index}.stderr').write_bytes(completed.stderr)
        if completed.returncode != case.get('exit', 0):
            return f'{label}:exit={completed.returncode}'
        if completed.stderr != expected(case, 'stderr'):
            return f'{label}:stderr'
        if not case.get('stdout_module'):
            return None if completed.stdout == expected(case, 'stdout') else f'{label}:stdout'
        module = work / f'case-{index}.ll'
        module.write_bytes(completed.stdout)
        program = work / f'case-{index}.module'
        if not self.stage(work, f'case-{index}.module-link', [self.clang, '-w', *self.sanitize, module, self.runtime, '-o', program], clang=True):
            return f'{label}:module-link'
        ran = watched([str(program)], None)
        if ran is None:
            return f'{label}:module-stalled'
        if ran.returncode != 0 or ran.stdout or ran.stderr:
            return f'{label}:module-run'
        return None

    def run_checker(self, harness, work):
        command = [sys.executable, '-B', str(BASE / harness['checker']), '--probe', str(work / 'harness'),
                   '--std', str(ROOT / 'std'), '--out', str(work / 'checker')]
        # The checker's own result lines are this harness's progress; they go to stderr under its name.
        passed = failed = 0
        with (work / 'checker.stdout').open('wb') as kept, (work / 'checker.stderr').open('wb') as error:
            process = subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=error)
            expired = threading.Event()
            timer = threading.Timer(CHECKER_SECONDS, lambda: (expired.set(), process.kill()))
            timer.start()
            try:
                for raw in process.stdout:
                    kept.write(raw)
                    text = raw.decode(errors='replace').rstrip()
                    if text.startswith(('PASS ', 'FAIL ')):
                        passed, failed = passed + text.startswith('PASS '), failed + text.startswith('FAIL ')
                        with self.lock:
                            print(f'check internal/{harness["file"]}: {text}', file=sys.stderr, flush=True)
                code = process.wait()
            finally:
                timer.cancel()
        if expired.is_set():
            return 'checker:timeout'
        if code != 0:
            return f'checker:exit={code}'
        # A checker that reports no case, or a failed one with exit 0, has not checked the probe.
        return None if passed and not failed else f'checker:pass={passed},fail={failed}'

    def build_program(self, path, program):
        """Build a combined program once; its members' result lines carry a failure of this build."""
        work = self.out / ('program__' + path[:-3].replace('/', '__'))
        try:
            if work.exists():
                shutil.rmtree(work)
            work.mkdir(parents=True)
            sources = [BASE / m['file'] for m in program['members']] if program.get('owner') else []
            failure = self.build_from(program.get('owner'), sources + [BASE / path], [], work, combined=True)
        except Exception as error:
            failure = 'runner:' + type(error).__name__
            with self.lock:
                print(f'internal/{path}: {error!r}'[:2000], file=sys.stderr, flush=True)
        if failure is not None:
            (work / 'failure.txt').write_text(failure + '\n')
        with self.lock:
            print(f'check internal/{path}: ' + ('built' if failure is None else f'failed({failure})'), file=sys.stderr, flush=True)
        self.programs[path] = (work / 'harness', failure)

    def member(self, harness):
        """Run the cases of a member of a combined program, in a process of their own each."""
        return self.one(harness, member=True)

    def one(self, harness, member=False):
        name = harness['file']
        try:
            failure = self.judge_member(harness) if member else self.judge(harness)
        except Exception as error:  # A runner fault is this harness's failure, never a missing line.
            failure = 'runner:' + type(error).__name__
            with self.lock:
                print(f'internal/{name}: {error!r}'[:2000], file=sys.stderr, flush=True)
        line = f'PASS internal/{name}' if failure is None else f'FAIL internal/{name}({failure})'
        with self.lock:
            self.done += 1
            self.passed += failure is None
            self.outcome[name] = failure is None
            print(line, flush=True)
            print(f'plewc: internal-harnesses {self.done}/{self.total} complete: {line.split(" ", 1)[1]}', file=sys.stderr, flush=True)
        return failure is None

    def judge_member(self, harness):
        binary, failure = self.programs[harness['program']]
        if failure is not None:
            return 'program:' + failure
        work = self.out / harness['file'][:-3].replace('/', '__')
        if work.exists():
            shutil.rmtree(work)
        work.mkdir(parents=True)
        stem = Path(harness['file']).stem
        failures = [f for f in (self.run_case(harness, work, i, c, binary, [stem]) for i, c in enumerate(harness['cases'])) if f]
        failure = ','.join(failures) if failures else None
        if failure is None:
            shutil.rmtree(work)
        else:
            (work / 'failure.txt').write_text(failure + '\n')
        return failure

    def judge(self, harness):
        name = harness['file']
        work = self.out / name[:-3].replace('/', '__')
        if work.exists():
            shutil.rmtree(work)
        work.mkdir(parents=True)
        failure = self.build(harness, work)
        if failure is None:
            with self.lock:
                print(f'check internal/{name}: built', file=sys.stderr, flush=True)
        if failure is None and 'checker' in harness:
            failure = self.run_checker(harness, work)
        elif failure is None:
            failures = [f for f in (self.run_case(harness, work, i, c) for i, c in enumerate(harness['cases'])) if f]
            failure = ','.join(failures) if failures else None
        if failure is None:
            shutil.rmtree(work)
        else:
            (work / 'failure.txt').write_text(failure + '\n')
        return failure


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--manifest', type=Path, default=BASE / 'internal-harnesses.json')
    parser.add_argument('--out', type=Path, default=ROOT / 'tmp/internal-harnesses')
    parser.add_argument('--only', action='append', default=[], help='run the harness with this file or stem')
    parser.add_argument('--shared', type=Path,
                        help='reuse the runtime and backend objects a previous run left in this directory '
                             '(focused reruns with the same compiler; the harness never passes it)')
    parser.add_argument('--asan', action='store_true',
                        help='the ASan profile: only the harnesses that declare `asan` and the members of programs that do, '
                             'instrumented, under ASan and LeakSanitizer')
    parser.add_argument('--jobs', type=int,
                        default=int(os.environ.get('PLEW_TEST_JOBS') or os.environ.get('JOBS') or '1'))
    args = parser.parse_args()
    try:
        harnesses, programs = load(args.manifest)
    except (ValueError, OSError, json.JSONDecodeError) as error:
        print('FAIL internal-harnesses(manifest:' + re.sub(r'\s+', '_', str(error)) + ')', flush=True)
        return 1
    if args.asan:
        harnesses = [h for h in harnesses if h.get('asan') or programs.get(h.get('program'), {}).get('asan')]
        if not harnesses or args.shared:
            reason = 'reused_objects_are_not_instrumented' if args.shared else 'no_harness_declares_it'
            print(f'FAIL internal-harnesses(asan:{reason})', flush=True)
            return 1
    if args.only:
        selected = [h for h in harnesses if h['file'] in args.only or Path(h['file']).stem in args.only]
        if len(selected) != len(set(args.only)):
            print('FAIL internal-harnesses(selection:an_--only_name_matches_no_declared_harness)', flush=True)
            return 1
        harnesses = selected
    if args.jobs <= 0:
        print('FAIL internal-harnesses(invalid-worker-count)', flush=True)
        return 1
    clang_environment.apply()
    compiler = Path(os.environ.get('PLEWC', ROOT / 'bin/plewc')).absolute()
    config = os.environ.get('LLVM_CONFIG', '/opt/homebrew/opt/llvm/bin/llvm-config')
    runner = Runner(compiler, config, args.out.resolve(), args.asan)
    runner.total = len(harnesses)
    print(f'plewc: internal-harnesses started ({len(harnesses)} harnesses; {args.jobs} workers)', file=sys.stderr, flush=True)
    if not runner.prepare(args.shared.resolve() if args.shared else None):
        print('FAIL internal-harnesses(shared-runtime)', flush=True)
        return 1
    needed = sorted({h['program'] for h in harnesses if 'program' in h}, key=lambda p: -len(programs[p]['members']))
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        # The combined programs are the longest builds: they start first. A program's members are
        # ready when its build ends, in whatever order the builds end, and a free worker takes a
        # ready member before a standalone harness (com-ydsa).
        running = {pool.submit(runner.build_program, path, programs[path]): path for path in needed}
        members = collections.deque()
        standalone = collections.deque(h for h in harnesses if 'program' not in h)
        results = []
        while running or members or standalone:
            while len(running) < args.jobs and (members or standalone):
                harness = members.popleft() if members else standalone.popleft()
                running[pool.submit(runner.member if 'program' in harness else runner.one, harness)] = None
            done, _ = concurrent.futures.wait(running, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                path = running.pop(future)
                if path is None:
                    results.append(future.result())
                else:
                    future.result()
                    members.extend(h for h in harnesses if h.get('program') == path)
    for path in needed:
        binary, failure = runner.programs[path]
        if failure is None and all(runner.outcome[m['file']] for m in programs[path]['members'] if m in harnesses):
            shutil.rmtree(binary.parent)
    # The caller checks this line: a run that ends without it, or whose result lines do not add up, is not a result.
    print(f'internal-harnesses: declared={len(harnesses)} pass={runner.passed} fail={len(harnesses) - runner.passed}', flush=True)
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
