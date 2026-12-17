#!/usr/bin/env python3
"""Exercise private Frontend proof and callable checks in one native program."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[3]
compiler = Path(os.environ.get('PLEWC', root / 'bin/plewc')).absolute()
config = os.environ.get('LLVM_CONFIG', '/opt/homebrew/opt/llvm/bin/llvm-config')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--profile', choices=('provided-source-endpoints', 'call-inference', 'obligation-evidence'),
                    default='provided-source-endpoints')
parser.add_argument('--mode', choices=('native', 'compile-only', 'asan'), default='native')
args = parser.parse_args()
profile = args.profile
out = root / 'tmp/frontend' / profile
if args.mode != 'native':
    out = out.with_name(out.name + '-' + args.mode)
out.mkdir(parents=True, exist_ok=True)
(out / 'summary.json').unlink(missing_ok=True)
snapshot = out / 'source'
if snapshot.exists():
    shutil.rmtree(snapshot)
shutil.copytree(root / 'src', snapshot / 'src')
original = (root / 'src/Frontend.pw').read_bytes()
test_dir = root / 'tests/compiler/frontend'
if profile == 'call-inference':
    names = ('CallInferenceMain', 'AssociatedLiteralSignatureChecks', 'CallTypeArgumentConstraintChecks',
             'OperandRefusalChecks', 'RawDictionaryIndexChecks', 'MatchCoverageChecks', 'CallableCollisionChecks', 'ReturnTargetChecks',
             'GiveTargetChecks', 'ImplicitCallConstraintChecks', 'ForwardingReceiverChecks', 'ProjectedResultSelectorChecks')
    scope = 'selected signatures and call type argument constraints'
elif profile == 'obligation-evidence':
    test_dir /= 'obligation'
    names = ('ObligationEvidenceMain', *(p.stem for p in sorted(test_dir.glob('*.pw'))
                                         if p.stem != 'ObligationEvidenceMain'))
    scope = 'declaration obligations, retained evidence and source ownership'
else:
    names = ('ProvidedSourceEndpointMain',)
    scope = 'private endpoint and argument guards, exact instances, strict receivers and generic/associated frontend checks'
tests = [test_dir / (name + '.pw') for name in names]
golden = test_dir / (names[0] + '.out')
test = b'\n'.join(path.read_bytes() for path in tests)
entry = snapshot / 'src/Frontend.pw'
entry.write_bytes(original + b'\n' + test)
assert entry.read_bytes()[:len(original)] == original
manifest = (root / 'Plew.toml').read_text()
manifest = re.sub(r'path\s*=\s*"([^"]+)"', lambda m: 'path = ' + json.dumps(os.path.relpath((root / m[1]).resolve(), snapshot)), manifest)
(snapshot / 'Plew.toml').write_text(manifest)
if (root / 'Plew.lock').exists():
    shutil.copy2(root / 'Plew.lock', snapshot / 'Plew.lock')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

inputs = {str(p.relative_to(root / 'src')): sha(p) for p in (root / 'src').rglob('*') if p.is_file()}
(out / 'inputs.json').write_text(json.dumps(inputs, indent=2) + '\n')
support_paths = {compiler.resolve(), root / 'Plew.toml', root / 'Plew.lock', golden, Path(__file__).resolve()}
support_paths.update(tests)
if profile == 'provided-source-endpoints':
    for fixture in ('traitprovidedblanketgeneric', 'traitprovidedblanketassociated'):
        support_paths.update((root / 'tests/fixtures/part' / fixture).iterdir())
elif profile == 'call-inference':
    support_paths.add(root / 'tests/fixtures/run/associated_output_expected_result_view.pw')
    for fixture in ('abstract_provided_projected_operand_wrong_type', 'direct_method_projected_operand_wrong_type',
                    'direct_projected_operand_wrong_type', 'deferred_branch_call_context_wrong_type', 'try_non_result_return',
                    'try_on_optional', 'try_from_generic_arg_mismatch', 'factory_memberwise_collision',
                    'extern_c_function_duplicate_same_signature', 'cast_from_ambiguous_array',
                    'let_scalar_as_array', 'return_scalar_as_array', 'let_nominal_call_as_array',
                    'let_nominal_field_as_array', 'let_extension_result_as_array',
                    'default_parameter_scalar_as_array', 'default_field_scalar_as_array',
                    'default_field_unit_as_i64', 'default_generic_parameter_unit_as_i64',
                    'dict_key_type_mismatch', 'assign_void_result', 'nested_assignment_unit_rhs'):
        support_paths.add(root / 'tests/fixtures/reject' / (fixture + '.pw'))
elif profile == 'obligation-evidence':
    support_paths.add(test_dir / 'fixtures/interface_final_evidence.pw')
for name in ('llvm_backend.cpp', 'compiler_callbacks.cpp', 'compiler_execution.cpp', 'llvm_pipeline.h'):
    support_paths.add(root / 'native' / name)
for name in ('native_build.py', 'llvm_link.py', 'process_watch.py', 'clang_environment.py'):
    support_paths.add(root / 'scripts/support' / name)
for tree in (root / 'std', compiler.parent / 'std'):
    if tree.exists():
        support_paths.update(tree.resolve().rglob('*.pw'))
for match in re.finditer(r'path\s*=\s*"([^\"]+)"', (root / 'Plew.toml').read_text()):
    dependency = (root / match[1]).resolve()
    support_paths.update((dependency / 'src').rglob('*.pw'))
    support_paths.add(dependency / 'Plew.toml')
support_inputs = {str(path.resolve()): sha(path) for path in support_paths if path.is_file()}
(out / 'support-inputs.json').write_text(json.dumps(support_inputs, indent=2) + '\n')

sys.path.insert(0, str(root / 'scripts/support'))
import clang_environment
import llvm_link
import native_build
clang_environment.apply()
os.chdir(root)

def stage(name, command, *, clang=False, output=None):
    print('[trace-phase] ' + profile + ':' + name, file=sys.stderr, flush=True)
    native_build.logged(command, stdout_path=output or out / (name + '.stdout'), stderr_path=out / (name + '.stderr'), trace_log=out / (name + '.trace.log'), clang=clang)

def verify_inputs():
    assert all(sha(root / 'src' / p) == value for p, value in inputs.items()), 'source inputs changed during validation'
    assert entry.read_bytes() == original + b'\n' + test
    assert all(sha(Path(path)) == value for path, value in support_inputs.items()), 'support inputs changed during validation'


asan = args.mode == 'asan'
ir = out / 'harness.ll'
stage('compile', [compiler, '--trace-phases', *(['--asan'] if asan else []), entry],
      output=Path(os.devnull) if args.mode == 'compile-only' else ir)
compiler_stderr = (out / 'compile.stderr').read_bytes()
assert not any(marker in compiler_stderr for marker in
               (b'ERROR: AddressSanitizer', b'ERROR: LeakSanitizer', b'AddressSanitizer:DEADLYSIGNAL'))
if args.mode == 'compile-only':
    verify_inputs()
    print('PASS private Frontend ' + profile + ' compile-only')
    sys.exit(0)

if asan:
    clang = Path(llvm_link.selected_clang(config))
    instrumented = out / 'harness.inst.bc'
    stage('instrument', [clang.with_name('opt'), '-debug-pass-manager', '-passes=asan',
                         ir, '-o', instrumented])
    ir = instrumented
stage('runtime', [compiler, '--runtime'], output=out / 'runtime.c')
backend = llvm_link.compiler_backend(config, out / 'backend.o', sanitize=asan, shared=True)
clang = llvm_link.selected_clang(config)
libdir = subprocess.check_output([config, '--libdir'], text=True).strip()
link_flags = ['-O0', '-w']
if asan:
    link_flags.extend(['-fsanitize=address', '-fno-omit-frame-pointer', '-mllvm',
                       '-debug-pass=Executions'])
stage('link', [clang, *link_flags, ir, out / 'runtime.c', *backend, '-L' + libdir,
               '-lLLVM', '-o', out / 'harness'], clang=True)
run_env = {**os.environ, 'ASAN_OPTIONS': 'detect_leaks=1:abort_on_error=0'} if asan else None
with (out / 'run.stdout').open('wb') as stdout, (out / 'run.stderr').open('wb') as stderr:
    subprocess.run([str(out / 'harness')], stdout=stdout, stderr=stderr, env=run_env, timeout=60, check=True)
assert (out / 'run.stdout').read_bytes() == golden.read_bytes()
assert not (out / 'run.stderr').read_bytes()
verify_inputs()
(out / 'summary.json').write_text(json.dumps({'status': 'passed', 'mode': args.mode, 'source_inputs': inputs, 'support_inputs': support_inputs, 'frontend_prefix_unchanged': True, 'frontend_prefix_sha256': hashlib.sha256(original).hexdigest(), 'test_main_sha256': hashlib.sha256(test).hexdigest(), 'compiler_sha256': sha(compiler), 'scope': scope}, indent=2) + '\n')
print('PASS private Frontend ' + profile)
