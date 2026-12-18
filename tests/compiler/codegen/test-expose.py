#!/usr/bin/env python3
"""Named C entries retain ordinary Plew bodies and external-only roots."""
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import shutil

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--asan', action='store_true')
options = parser.parse_args()
root = Path(__file__).resolve().parents[3]
compiler = Path(os.environ.get('PLEWC', root / 'bin/plewc')).absolute()
sys.path.insert(0, str(root / 'scripts/support'))
import llvm_link
import native_build
import compiler_failure_result as failure_result
config = os.environ.get("LLVM_CONFIG") or ("/opt/homebrew/opt/llvm@22/bin/llvm-config" if options.asan else shutil.which("llvm-config") or "/opt/homebrew/opt/llvm/bin/llvm-config")

def build(*args, clang=False):
    log_root = root / 'tmp/value-abi/expose-build'
    log_root.mkdir(parents=True, exist_ok=True)
    return native_build.run(args, trace_prefix=log_root / 'build',
                            clang=clang, check=True, capture_output=True)

def run(*args):
    return subprocess.run(list(map(str, args)), check=True, capture_output=True, timeout=55)

fixture = root / 'tests/compiler/codegen/Expose.pw'
compile_flags = ['--asan'] if options.asan else []
raw = run(compiler, *compile_flags, '--require-mid', fixture).stdout
for name in ['exposedAdd', 'exposedFloat', 'exposedEmpty', 'exposedWrite', 'exposedSignedByte', 'exposedUnsignedShort', 'exposedBoolean', 'exposedSingle', 'exposedMutateSingle', 'exposedHandle', 'exposedPointer', 'exposedImported']:
    assert re.search(rb'^define (?!internal)[^\n]*@' + name.encode() + rb'\(', raw, re.M), name
assert b'@exposedImported.' not in raw
# Use the selected target's C compiler as an ABI reference: successful low-bit
# roundtrips alone do not prove the upper-register extension contract.
c_reference = build(llvm_link.selected_clang(config), '-S', '-emit-llvm', '-O0', fixture.with_suffix('.c'), '-o', '-', clang=True).stdout
for imported, exposed in [('cSignedByte', 'exposedSignedByte'), ('cUnsignedShort', 'exposedUnsignedShort'), ('cBoolean', 'exposedBoolean')]:
    reference = re.search(rb'^define[^\n]*@' + imported.encode() + rb'\([^\n]*', c_reference, re.M)
    assert reference, imported
    expected = re.findall(rb'\b(?:signext|zeroext)\b', reference.group())
    for marker, name in [(b'define', exposed), (b'declare', imported), (b'call', imported)]:
        signature = re.search(rb'[^\n]*\b' + marker + rb'[^\n]*@' + name.encode() + rb'\([^\n]*', raw)
        assert signature, (marker, name)
        assert re.findall(rb'\b(?:signext|zeroext)\b', signature.group()) == expected, signature.group()
# A temporary used by a loop call must not allocate more stack per iteration.
block = None
float_allocas = 0
for line in raw.splitlines():
    label = re.match(rb'^([A-Za-z0-9_.]+):', line)
    if label:
        block = label.group(1)
    if b'alloca float' in line:
        assert block == b'entry', line
        float_allocas += 1
assert float_allocas >= 1
with tempfile.TemporaryDirectory(prefix='plew-expose-') as folder:
    directory = Path(folder)
    source = directory / 'source.ll'
    source.write_bytes(raw)
    link_flags = []
    if options.asan:
        bindir = Path(run(config, '--bindir').stdout.decode().strip())
        instrumented = build(bindir / 'opt', '-debug-pass-manager', '-passes=asan', '-S', source, '-o', '-').stdout
        assert b'__asan_' in instrumented
        source.write_bytes(instrumented)
        link_flags = ['-fsanitize=address', '-fno-omit-frame-pointer']
        os.environ['ASAN_OPTIONS'] = 'detect_leaks=1:halt_on_error=1'
        os.environ['LSAN_OPTIONS'] = 'exitcode=23'
    runtime = directory / 'runtime.c'
    runtime.write_bytes(run(compiler, '--runtime').stdout)
    for level in ['-O0', '-O2']:
        executable = directory / ('test' + level)
        build(llvm_link.selected_clang(config), level, *link_flags, source, runtime, fixture.with_suffix('.c'), '-o', executable, clang=True)
        execution = run(executable)
        assert execution.stdout == b''
        assert execution.stderr == b'', execution.stderr
for name in ['expose_labels', 'expose_duplicate', 'expose_generic', 'expose_method', 'expose_associated', 'expose_main']:
    source = root / 'tests/fixtures/reject' / (name + '.pw')
    result = failure_result.run_compiler([str(compiler), str(source)], capture_output=True, timeout=55)
    assert result.source_rejection, (name, result.record())
    assert not any(marker in result.stderr for marker in [b'ERROR: AddressSanitizer', b'ERROR: LeakSanitizer', b'AddressSanitizer:DEADLYSIGNAL']), result.stderr
    assert source.with_suffix('.err').read_bytes().strip() in result.stderr, result.stderr
# Separate modules may declare the same external name, but cannot silently
# change its ABI. I8/U8 share an LLVM type and differ in extension attributes.
with tempfile.TemporaryDirectory(prefix='plew-expose-collision-') as folder:
    directory = Path(folder)
    (directory / 'Library.pw').write_text('pub expose fn entry(value~: I8) -> I8 { return value }\n')
    for parameter, result in [('I64', 'I8'), ('I8', 'I64'), ('U8', 'I8'), ('I8', 'U8')]:
        source = directory / 'Main.pw'
        source.write_text('use ./Library as Library\nextern(c) { fn entry(value~: ' + parameter + ') -> ' + result + ' }\nfn main() { val value = entry(1' + parameter + ') }\n')
        execution = failure_result.run_compiler([str(compiler), str(source)], capture_output=True, timeout=55)
        assert execution.source_rejection, (parameter, result, execution.record())
        assert not any(marker in execution.stderr for marker in [b'ERROR: AddressSanitizer', b'ERROR: LeakSanitizer', b'AddressSanitizer:DEADLYSIGNAL']), execution.stderr
        # Namespace-only imports do not contribute bare-call candidates. The
        # local extern call is type-correct; the external ABI conflict is the error.
        expected = b'conflicting C function ABI for external name'
        assert expected in execution.stderr, execution.stderr
# Choose a generated private name from real compiler output, then publish
# exactly that spelling. Private naming must not constrain source API names.
private = re.search(rb'^define internal[^\n]*@plew\.body\.(gf[0-9]+)\(', raw, re.M)
assert private, 'generated bodies use a namespace outside source identifiers'
with tempfile.TemporaryDirectory(prefix='plew-expose-private-name-') as folder:
    source = Path(folder) / 'Main.pw'
    name = private.group(1).decode()
    source.write_text('expose fn ' + name + '() -> I32 { return 42I32 }\nfn main() {}\n')
    output = run(compiler, source).stdout
    assert re.search(rb'^define i32 @' + name.encode() + rb'\(', output, re.M)
# These eight shapes are outside the implemented C ABI/ownership subset,
# not established language-invalid declarations. Require Limit (met-2qbc),
# never arbitrary failure or Source. Keep parameters and results distinct.
with tempfile.TemporaryDirectory(prefix='plew-expose-managed-') as folder:
    source = Path(folder) / 'Main.pw'
    for type_name in ['Buffer[I64]', 'Ref[I64]', 'String', 'Array[I64]']:
        imports = 'use @Std/Core only { Buffer, Ref }\n'
        for declaration, diagnostic in [
            ('expose fn entry(value~: ' + type_name + ') {}', b'expose parameter ABI is not supported'),
            ('expose fn entry() -> ' + type_name + ' { panic "unreachable" }', b'expose return ABI is not supported'),
        ]:
            source.write_text(imports + declaration + '\nfn main() {}\n')
            execution = failure_result.run_compiler([str(compiler), str(source)], capture_output=True, timeout=55)
            # unimplemented-owner: met-2qbc (spec 15 leaves managed boundary eligibility undecided; com-6k7i)
            assert execution.unimplemented, (type_name, declaration, execution.record())
            assert not any(marker in execution.stderr for marker in [b'ERROR: AddressSanitizer', b'ERROR: LeakSanitizer', b'AddressSanitizer:DEADLYSIGNAL']), execution.stderr
            assert diagnostic in execution.stderr, execution.stderr
print('PASS expose: C and Plew calls, external-only roots, integer/float/void/inout ABI, labels and name collisions')
