#!/usr/bin/env python3
"""Rejection-domain controls of free-function ambiguity; selection semantics stay unchanged."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/support'))
from compiler_failure_result import run_compiler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiler', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--reference', type=Path)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    fixtures = [
        'reject/closure_overload_later_match.pw',
        'reject/closure_overload_later_if.pw',
        'reject/contextual_construction_ambiguous.pw',
        'reject/contextual_construction_if_ambiguous.pw',
        'partreject/import_local_overload_ambiguous/Main.pw',
        'partreject/import_same_local_name/Main.pw',
    ]
    fixtures = [ROOT / 'tests/fixtures' / fixture for fixture in fixtures]
    fixtures.append(ROOT / 'tests/compiler/frontend/FreeCallAmbiguityInputs/Zero.pw')
    reason = b'ambiguous call: multiple visible function declarations match the argument labels and types'
    rows = []
    errors = []
    for index, fixture in enumerate(fixtures):
        source = fixture
        for mode, flags in [('check', ['--check']), ('aot', []), ('orc', ['--run'])]:
            label = f'{index}-{mode}'
            result = run_compiler([str(args.compiler.resolve()), *flags, str(source)],
                                  capture_output=True, timeout=60, cwd=ROOT)
            (out / (label + '.stdout')).write_bytes(result.stdout)
            (out / (label + '.stderr')).write_bytes(result.stderr)
            row = {'fixture': str(fixture.relative_to(ROOT)), 'mode': mode, **result.record()}
            rows.append(row)
            if result.returncode != 1 or result.channel != 'complete' or reason not in result.stderr:
                errors.append(label + ': not the intended ambiguity refusal')
            if result.failure_domain != 'source':
                errors.append(label + ': expected Source, observed ' + str(result.failure_domain))
            if args.reference:
                for stream in ('stdout', 'stderr'):
                    assert (out / (label + '.' + stream)).read_bytes() == (args.reference / (label + '.' + stream)).read_bytes(), (label, stream)
    (out / 'result.json').write_text(json.dumps({'cases': rows, 'errors': errors}, indent=2) + '\n')
    for error in errors:
        print(error, file=sys.stderr)
    print(f'{len(rows)} ambiguity controls; {len(errors)} unmet assertions')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
