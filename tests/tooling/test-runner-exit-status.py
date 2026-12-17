#!/usr/bin/env python3
"""Exercise the actual tests/harness/test.sh workers with controlled compiler/linker doubles."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def install_supervisors(root):
    # Isolated workers must run the production supervisors and their shared module.
    for name in ('scripts/support/watch-command.py', 'scripts/support/trace-command.py', 'scripts/support/process_watch.py', 'scripts/support/native_build.py', 'scripts/support/compiler_failure_result.py', 'scripts/support/normal_case_artifacts.py', 'scripts/support/normal_case_worker.py'):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes((Path(__file__).resolve().parents[2] / name).read_bytes())

def write_compile_double(path, code, diagnostic='plewc: error: diagnostic', domain='source'):
    # A successful negative-test double must publish the same private Source
    # receipt as the real compiler. Exit1 and rendered text alone are not proof.
    path.write_text('#!' + sys.executable + '\n' + f'''import os, sys
print({diagnostic!r}, file=sys.stderr)
domain = {domain!r}
descriptor = os.environ.get('_PLEW_COMPILER_FAILURE_FD')
identity = os.environ.get('_PLEW_COMPILER_FAILURE_ID')
if descriptor is not None and identity is not None and domain is not None:
    os.write(int(descriptor), ('plew.compiler.failure.v1\\n' + identity + '\\n' + domain + '\\n').encode())
sys.exit({code})
''')
    path.chmod(0o755)

source = (Path(__file__).resolve().parents[2] / 'tests/harness/test.sh').read_text()
# Preparation must compile once, clean up, and stop on failure (no stale object).
preparation = source.split('# One runtime object per invocation,', 1)[1].split('\nJOBS=', 1)[0]
preparation = preparation[preparation.index('\n') + 1:]
with tempfile.TemporaryDirectory(prefix='plew-runtime-preparation-') as directory:
    root = Path(directory)
    install_supervisors(root)
    tools = root / 'tools'
    tools.mkdir()
    compiler = tools / 'compiler'
    compiler.write_text('#!/bin/sh\necho runtime\n')
    compiler.chmod(0o755)
    clang = tools / 'clang'
    clang.write_text('#!/bin/sh\necho compile >> "$CALLS"\n[ "$FAIL_COMPILE" = 0 ] || exit 7\nwhile [ "$#" -gt 0 ]; do\n if [ "$1" = -o ]; then shift; touch "$1"; exit; fi\n shift\ndone\nexit 8\n')
    clang.chmod(0o755)
    for fail in ('0', '1'):
        calls = root / 'calls'
        calls.write_text('')
        env = {**os.environ, 'PATH': str(tools) + os.pathsep + os.environ['PATH'],
               'PLEWC': str(compiler), 'TMPDIR': str(root), 'CALLS': str(calls), 'FAIL_COMPILE': fail}
        result = subprocess.run(['sh', '-c', 'set -e\n' + preparation + '\ntest -f "$RUNTIME_DIR/runtime.o"\necho ready\n'],
                                cwd=root, env=env, capture_output=True, text=True)
        assert (result.returncode == 0) == (fail == '0'), result
        assert result.stdout == ('ready\n' if fail == '0' else ''), result
        assert calls.read_text() == 'compile\n'
        assert not list(root.glob('plew-test-runtime.*')), 'runtime scratch leaked'
    print('PASS runtime/once-cleanup-and-failure', flush=True)

adapter = (Path(__file__).resolve().parents[2] / 'tests/harness/case-phase.sh').read_text()
workers = {phase: 'sh ./tests/harness/case-phase.sh --worker ' + phase + ' "$1"' for phase in ('run', 'part')}

with tempfile.TemporaryDirectory(prefix='plew-runner-status-') as directory:
    root = Path(directory)
    install_supervisors(root)
    (root / 'tests/harness').mkdir(parents=True)
    (root / 'tests/harness/case-phase.sh').write_text(adapter)
    tools = root / 'tools'
    tools.mkdir()
    compiler = tools / 'compiler'
    compiler.write_text('#!/bin/sh\ncat "$1"\n')
    linker = tools / 'clang'
    linker.write_text('''#!/bin/sh
while [ "$#" -gt 0 ]; do
    case "$1" in
        *.ll) input="$1" ;;
        -o) shift; output="$1" ;;
    esac
    shift
done
cp "$input" "$output"
chmod +x "$output"
''')
    compiler.chmod(0o755)
    linker.chmod(0o755)
    env = {**os.environ, 'PATH': str(tools) + os.pathsep + os.environ['PATH'],
           'PLEWC': str(compiler), 'PLEW_RT': '', 'PLEW_LD': '', 'TMPDIR': str(root)}
    cases = [('normal', 'printf "expected\\n"', True),
             ('nonzero', 'printf "expected\\n"; exit 7', False),
             ('signal', 'printf "expected\\n"; kill -TERM $$', False),
             ('mismatch', 'printf "wrong\\n"', False)]
    for phase, worker in workers.items():
        for name, body, expected_pass in cases:
            for stdin in (False, True) if phase == 'run' else (False,):
                case = name + ('_stdin' if stdin else '')
                path = root / ('tests/fixtures/run/' + case + '.pw' if phase == 'run'
                               else 'tests/fixtures/part/' + case + '/Main.pw')
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('#!/bin/sh\n' + ('read value\n' if stdin else '') + body + '\n')
                path.with_suffix('.out').write_text('expected\n')
                if stdin:
                    path.with_suffix('.in').write_text('input\n')
                result = subprocess.run(['sh', '-c', worker, 'sh', str(path.relative_to(root))],
                                        cwd=root, env=env, text=True, capture_output=True)
                label = case if phase == 'run' else 'part/' + case
                if expected_pass:
                    assert result.stdout == f'PASS {label}\n', result
                else:
                    assert result.stdout.startswith(f'FAIL {label}'), result
                    if name in ('nonzero', 'signal'):
                        assert '(exit:' in result.stdout, result
                assert result.returncode == 0, result
                print(f'PASS {phase}/{case}', flush=True)
    # Exact output must reject missing/extra newlines and embedded NUL bytes.
    for exact in (False, True):
        for body, same in [('printf "expected\\n"', True),
                           ('printf "expected"', False),
                           ('printf "expected\\n\\n"', False),
                           ('printf "expected\\000\\n"', False)]:
            path = root / 'tests/fixtures/run/bytes.pw'
            path.write_text('#!/bin/sh\n' + body + '\n')
            path.with_suffix('.out').write_bytes(b'expected\n')
            marker = path.with_suffix('.out.exact')
            if exact:
                marker.touch()
            elif marker.exists():
                marker.unlink()
            result = subprocess.run(['sh', '-c', workers['run'].replace('/tmp/t_', str(root / 't_')), 'sh', str(path.relative_to(root))],
                                    cwd=root, env=env, capture_output=True, text=True)
            if exact:
                assert result.stdout.startswith('PASS ' if same else 'FAIL '), result
            elif '000' not in body:
                assert result.stdout.startswith('PASS '), result
            assert result.returncode == 0, result
    print('PASS run/exact-and-legacy-output', flush=True)
    gen_source = (Path(__file__).resolve().parents[2] / 'tests/harness/test-gen.sh').read_text()
    gen_worker = gen_source.split('    # 5. run + compare\n', 1)[1].split('\ndone', 1)[0]
    work = root / 'gen'
    work.mkdir()
    (work / 'App.out').write_text('expected\n')
    for name, body, expected_pass in cases:
        app = work / 'app'
        app.write_text('#!/bin/sh\n' + body + '\n')
        app.chmod(0o755)
        script = ('work=$1; dir=$1; name=fixture; pass=0; fail=0; failed=""\n'
                  'for iteration in once; do\n' + gen_worker +
                  '\ndone\nprintf "%s %s" "$pass" "$fail"\n')
        result = subprocess.run(['sh', '-c', script, 'sh', str(work)],
                                text=True, capture_output=True)
        assert result.returncode == 0, result
        assert result.stdout == ('1 0' if expected_pass else '0 1'), result
        print(f'PASS gen/{name}', flush=True)

# Exercise the actual generation compile/reject guards with controlled exits.
with tempfile.TemporaryDirectory(prefix='plew-gen-status-') as directory:
    root = Path(directory)
    compiler = root / 'compiler'
    source = (Path(__file__).resolve().parents[2] / 'tests/harness/test-gen.sh').read_text()
    blocks = {
        'harness': source.split('    # 1. harness IR\n', 1)[1].split('    # 2+3.', 1)[0],
        'app': source.split('    # 4. build the app (auto-parts App.gen.pw)\n', 1)[1].split('    if ! clang', 1)[0],
        'reject': source.split('    status=0\n    "$PLEWC" --gen', 1)[1].split('\ndone', 1)[0],
    }
    blocks['reject'] = '    status=0\n    "$PLEWC" --gen' + blocks['reject']
    for phase, block in blocks.items():
        for code in (0, 1, 7, 143):
            compiler.write_text(f'#!/bin/sh\necho diagnostic >&2\nexit {code}\n')
            compiler.chmod(0o755)
            script = ('work=$1; PLEWC=$2; name=fixture; fail=0; failed=""; rpass=0\n'
                      'for iteration in once; do\n' + block +
                      '\ndone\nprintf "%s %s" "$fail" "$rpass"\n')
            result = subprocess.run(['sh', '-c', script, 'sh', str(root), str(compiler)],
                                    capture_output=True, text=True)
            accepted = code == (1 if phase == 'reject' else 0)
            expected = ('0 1' if phase == 'reject' else '0 0') if accepted else '1 0'
            assert result.returncode == 0 and result.stdout == expected, (phase, code, result)
            print(f'PASS gen-status/{phase}/{code}', flush=True)

# Actual ASan run-status branch, without requiring a sanitizer installation.
asan = ((Path(__file__).resolve().parents[2] / 'tests/harness/asan-gate.sh').read_text() + (Path(__file__).resolve().parents[2] / 'tests/harness/asan-compile-corpus.sh').read_text())
worker = asan.split('    run_exit=0\n', 1)[1].split("\n' sh", 1)[0]
worker = '    run_exit=0\n' + worker
with tempfile.TemporaryDirectory(prefix='plew-asan-status-') as directory:
    root = Path(directory)
    install_supervisors(root)
    (root/'tests/fixtures/run').mkdir(parents=True)
    binary = root/'app'
    for name, body, expected_pass in cases:
        for stdin in (False, True):
            infile = root/'tests/fixtures/run/fixture.in'
            if stdin: infile.write_text('input\n')
            elif infile.exists(): infile.unlink()
            binary.write_text('#!/bin/sh\n' + ('read value\n' if stdin else '') + body + '\n')
            binary.chmod(0o755)
            script = 'name=fixture; bin=$1; err=$2\n' + worker
            result = subprocess.run(['sh','-c',script,'sh',str(binary),str(root/'error')],
                                    cwd=root,capture_output=True,text=True)
            # This gate checks memory/exit status; golden comparison is tests/harness/test.sh's job.
            expected = name in ('normal', 'mismatch')
            assert result.returncode == 0, result
            assert result.stdout.startswith('RAN ' if expected else 'FAIL '), result
            print(f'PASS asan-status/{name}/stdin={stdin}', flush=True)

# Compile corpus must reject only expected diagnostics, never crashes.
asan = ((Path(__file__).resolve().parents[2] / 'tests/harness/asan-gate.sh').read_text() + (Path(__file__).resolve().parents[2] / 'tests/harness/asan-compile-corpus.sh').read_text())
worker = asan.split('    compile_exit=0\n', 1)[1].split("\n' sh", 1)[0]
worker = 'compile_exit=0\n' + worker
with tempfile.TemporaryDirectory(prefix='plew-asan-compile-') as directory:
    root = Path(directory)
    install_supervisors(root)
    compiler = root/'plewc_asan'
    for reject in (False, True):
        for code in (0, 1, 7, 143):
            write_compile_double(compiler, code)
            path = 'tests/fixtures/reject/fixture.pw' if reject else 'tests/fixtures/run/fixture.pw'
            result = subprocess.run(['sh','-c','f=$1; err=$2\n'+worker,'sh',path,str(root/'error')],
                                    cwd=root,capture_output=True,text=True)
            expected = code == (1 if reject else 0)
            assert result.returncode == 0, result
            assert result.stdout.startswith('RAN ' if expected else 'FAIL '), result
            print(f'PASS asan-compile/reject={reject}/exit={code}', flush=True)

    for domain in ('input', 'internal', None):
        write_compile_double(compiler, 1, domain=domain)
        result = subprocess.run(['sh','-c','f=$1; err=$2\n'+worker,'sh','tests/fixtures/reject/fixture.pw',str(root/'error')],
                                cwd=root,capture_output=True,text=True)
        assert result.returncode == 0 and result.stdout.startswith('FAIL '), result
        print(f'PASS asan-compile/non-source={domain}', flush=True)

    write_compile_double(compiler, 1, diagnostic='[trace-phase] fixture:start')
    result = subprocess.run(['sh','-c','f=$1; err=$2\n'+worker,'sh','tests/fixtures/reject/fixture.pw',str(root/'error')],
                            cwd=root,capture_output=True,text=True)
    assert result.returncode == 0 and result.stdout.startswith('FAIL '), result
    assert 'missing rejection diagnostic' in result.stdout, result
    print('PASS asan-compile/trace-is-not-diagnostic', flush=True)

# Every preparation failure must produce a result instead of disappearing.
asan = ((Path(__file__).resolve().parents[2] / 'tests/harness/asan-gate.sh').read_text() + (Path(__file__).resolve().parents[2] / 'tests/harness/asan-compile-corpus.sh').read_text())
with tempfile.TemporaryDirectory(prefix='plew-asan-preparation-') as directory:
    root = Path(directory)
    install_supervisors(root)
    guards = [line for line in asan.splitlines()
              if 'diagnostic: $err.' in line and 'exit 0;' in line]
    assert len(guards) == 6, guards
    for index, guard in enumerate(guards):
        script = ('PLEWC=false; OPT=false; CLANG=false; f=fixture; '
                  'll=$1/input.ll; err=$1/error; bin=$1/binary; RT=; extra_c=; PLEW_LD=\n' + guard)
        result = subprocess.run(['sh','-c',script,'sh',str(root)],cwd=root,capture_output=True,text=True)
        assert result.returncode == 0 and result.stdout.startswith('FAIL '), result
        assert 'diagnostic:' in result.stdout, result
        print(f'PASS asan-preparation/{index}', flush=True)

# Dependency CLI checks must not hide a failing command behind matching stdout.
deps = (Path(__file__).resolve().parents[2] / 'tests/harness/test-deps.sh').read_text()
helpers = deps.split('fail=0\n', 1)[1].split('# --- consumer 1:', 1)[0]
for code in (0, 7, 143):
    script = 'fail=0\n' + helpers + '\ncheck_run fixture expected sh -c "printf expected; exit $1"\nexit "$fail"\n'
    result = subprocess.run(['sh','-c',script,'sh',str(code)],capture_output=True,text=True)
    assert result.returncode == (0 if code == 0 else 1), result
    print(f'PASS deps-status/{code}', flush=True)
