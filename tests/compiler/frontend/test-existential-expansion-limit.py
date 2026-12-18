#!/usr/bin/env python3
"""A growing supertrait chain reaches the fixed existential expansion limit.

Spec 06 lets the compiler refuse at a fixed analysis limit, as `Limit`, never
as a source contradiction. Written `any` types are admitted by building their
interface (spec 08 merged bindings, com-6k7i), so reaching the limit must stay
cheap: ancestor identity is not compared pairwise across the whole chain.
The unused and the used form must both refuse within the time budget."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/support'))
from compiler_failure_result import run_compiler

PREFIX = '''trait Grow[A]: Grow[Array[A]] {
    fn size() -> I64
}
'''
CASES = {
    'unused': PREFIX + 'fn ignore(source: any Grow[I32]) {}\nfn main() {}\n',
    'used': PREFIX + 'fn read(source: any Grow[I32]) -> I64 { return source.size() }\nfn main() {}\n',
}
REASON = b'existential interface expansion exceeds the implementation limit'
BUDGET_SECONDS = 20


def main():
    compiler = os.environ.get('PLEWC', str(ROOT / 'bin/plewc'))
    failures = []
    with tempfile.TemporaryDirectory(prefix='existential-expansion-') as directory:
        for name, source in CASES.items():
            path = Path(directory) / f'{name}.pw'
            path.write_text(source)
            started = time.monotonic()
            try:
                result = run_compiler([compiler, '--check', str(path)], capture_output=True, timeout=BUDGET_SECONDS)
            except subprocess.TimeoutExpired:
                failures.append(f'{name}: no refusal within {BUDGET_SECONDS}s')
                continue
            elapsed = time.monotonic() - started
            if not result.implementation_limit or REASON not in (result.stderr or b''):
                failures.append(f'{name}: rc={result.returncode} domain={result.failure_domain} stderr={(result.stderr or b"")[-300:]!r}')
            else:
                print(f'PASS {name} limit {elapsed:.2f}s')
    for failure in failures:
        print(f'FAIL {failure}')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
