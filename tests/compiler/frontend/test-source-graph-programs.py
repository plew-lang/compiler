#!/usr/bin/env python3
"""Real-CLI results of the committed frontend source graphs that are whole programs.

The internal harnesses read these graphs for admission and identity; this
checker runs the same files through the compiler as a user would. Each entry
names a file under fixtures/ and its declared result:

  prints(text)   `--check` accepts without output; `--run` exits 0 and prints
                 exactly text.
  checks()       `--check` accepts without output. The program has nothing to
                 execute: the control is the whole-source check.
  rejects(text)  `--check` and `--run` both exit 1 as a source rejection whose
                 diagnostics contain every given text.

One result line per file: `PASS source-graph/<file>` or
`FAIL source-graph/<file>(<mode>:<reason>,...)`. No fixture is copied or changed.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / 'tests/compiler/frontend/fixtures'
sys.path.insert(0, str(ROOT / 'scripts/support'))
from compiler_failure_result import run_compiler

MODES = {'check': ['--check'], 'run': ['--run']}


def prints(text):
    return {'check': ('accept', b''), 'run': ('accept', text.encode())}


def checks():
    return {'check': ('accept', b'')}


def rejects(*texts):
    expected = ('reject', tuple(text.encode() for text in texts))
    return {'check': expected, 'run': expected}


MISMATCH = "type mismatch: this value's type does not match the type required here"
COLLISION = 'duplicate module binding name (spec/15): only valid free-function overloads may share a name'
CASES = {
    # Published overload routes: the visible I64 overload, and the private one only through its own module.
    'ModuleBindings/MixedAlias': prints('11\n22\n'),
    'ModuleBindings/MixedReexport': prints('11\n22\n'),
    'ModuleBindings/MixedNamespace': prints('11\n22\n'),
    'ModuleBindings/SameNamespacePaths': prints('11\n22\n'),
    'ModuleBindings/LocalImportedOverloads': prints('11\n33\n'),
    'ModuleBindings/ExternSeparateNames': prints(''),
    'ModuleBindings/MixedAliasPrivate': rejects('MixedAliasPrivate.pw:2: ' + MISMATCH),
    'ModuleBindings/MixedReexportPrivate': rejects('MixedReexportPrivate.pw:2: ' + MISMATCH),
    'ModuleBindings/MixedNamespacePrivate': rejects('MixedNamespacePrivate.pw:2: ' + MISMATCH),
    'ModuleBindings/ExternFunctionValueCollision': rejects('ExternFunctionValueCollision.pw:2: ' + COLLISION,
                                                           'ExternFunctionValueCollision.pw:1: previous binding is here'),
    'ModuleBindings/ExternTypeTraitCollision': rejects('ExternTypeTraitCollision.pw:2: ' + COLLISION,
                                                       'ExternTypeTraitCollision.pw:1: previous binding is here'),
    # A projection input whose defining predicate waits for a later binder, and one whose
    # unrelated predicate has a result-only binder: both calls are admitted by the whole check.
    'ProjectionMembers/ProjectionOutputPendingBinder': checks(),
    'ProjectionMembers/ProjectionUnrelatedResultBinder': checks(),
    # Same-spelled trait and extension owners: the printed number names the selected body.
    'ViewSourceOwners/TraitOnly': prints('11\n'),
    'ViewSourceOwners/ExtensionOnly': prints('22\n'),
    'ViewSourceOwners/DistinctSourceKinds': prints('11\n22\n'),
    'ViewSourceOwners/DistinctExtensionOwners': prints('22\n33\n'),
    # Two fragments of one extension reached through an alias and a republication: a value
    # call into each fragment, then an associated call into the second.
    'ViewSourceOwners/FragmentAliasUse': prints('41\n42\n'),
    'ViewSourceOwners/FragmentAssociatedUse': prints('41\n42\n'),
    # Two same-spelled extensions that only add conformances: the views exist and nothing is printed.
    'ViewSourceOwners/ConformanceOnly/_': prints(''),
}


def verdict(mode, expected, result):
    """Return None, or why the result of one mode is not the declared one."""
    kind, value = expected
    if kind == 'accept':
        if result.returncode != 0:
            return f'{mode}:exit={result.returncode}'
        return None if result.stdout == value else f'{mode}:stdout'
    if result.returncode != 1:
        return f'{mode}:exit={result.returncode}'
    if not result.source_rejection:
        return f'{mode}:domain={result.failure_domain}'
    if result.stdout:
        return f'{mode}:stdout'
    return None if all(text in result.stderr for text in value) else f'{mode}:diagnostic'


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--carrier', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    carrier = args.carrier.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)

    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    inputs = {str(p): sha(p) for p in [carrier, Path(__file__), ROOT / 'Plew.toml', ROOT / 'Plew.lock',
                                       *sorted(carrier.with_name('std').rglob('*.pw'))]}
    for name in CASES:
        inputs.update({str(p): sha(p) for p in sorted((FIXTURES / name).parent.rglob('*.pw'))})
    rows = []
    passed = True
    for name, modes in CASES.items():
        source = FIXTURES / (name + '.pw')
        failures = []
        if not source.is_file():
            failures.append('missing')
        for mode, expected in (modes.items() if source.is_file() else ()):
            result = run_compiler([str(carrier), *MODES[mode], str(source.relative_to(ROOT))],
                                  capture_output=True, timeout=120, cwd=ROOT)
            prefix = out / (name.replace('/', '__') + '.' + mode)
            Path(str(prefix) + '.stdout').write_bytes(result.stdout)
            Path(str(prefix) + '.stderr').write_bytes(result.stderr)
            failure = verdict(mode, expected, result)
            rows.append({'case': name, 'mode': mode, 'expected': expected[0], 'failure': failure, **result.record()})
            if failure:
                failures.append(failure)
        passed = passed and not failures
        print(f'FAIL source-graph/{name}({",".join(failures)})' if failures else f'PASS source-graph/{name}', flush=True)
    unchanged = all(sha(Path(path)) == value for path, value in inputs.items())
    (out / 'result.json').write_text(json.dumps({'cases': rows, 'inputs': inputs, 'inputs_unchanged': unchanged}, indent=2) + '\n')
    if not unchanged:
        print('FAIL source-graph(inputs-changed)', flush=True)
    return 0 if passed and unchanged else 1


if __name__ == '__main__':
    sys.exit(main())
