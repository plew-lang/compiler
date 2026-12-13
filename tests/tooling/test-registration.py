#!/usr/bin/env python3
"""Every committed test is reached from a standard profile; none is manual.

Checked over the tree at --root (default: this checkout):

1. Each `.pw` directly under tests/compiler/{frontend,codegen,mid} is declared
   in tests/compiler/internal-harnesses.json: as a harness the internal runner
   builds and runs, or under `consumed` with the registered consumers that
   read it: a checker script, a declared harness, or another consumed file
   whose own consumers are registered (a module a harness imports). A consumer
   must name the file.
2. Each input directory below those three is named by a registered consumer.
3. Each `test-*.py` / `test-*.sh` under tests/ outside tests/harness is named
   by a profile entry (tests/harness/*, scripts/**), by a script that is, or
   as the `checker` of a declared harness once the internal runner is reached.

A violation names the file. `--self-test` runs the controls of these rules on
miniature trees first.
"""
import argparse
import json
from pathlib import Path
import re
import sys
import tempfile

AREAS = ('frontend', 'codegen', 'mid')


def names(text, name):
    return re.search(r'(?<![A-Za-z0-9_])' + re.escape(name) + r'(?![A-Za-z0-9_])', text) is not None


def check(root):
    problems = []
    tests = root / 'tests'
    base = tests / 'compiler'

    def read(path):
        return path.read_text(errors='replace')

    # Rule 3: checker scripts.
    scripts = sorted(p for p in tests.rglob('test-*') if p.is_file() and p.suffix in ('.py', '.sh')
                     and tests / 'harness' not in p.parents)
    entries = [p for p in sorted((tests / 'harness').glob('*')) if p.is_file()]
    if (root / 'scripts').is_dir():
        entries += [p for p in sorted((root / 'scripts').rglob('*')) if p.is_file() and p.suffix in ('.py', '.sh', '')]
    reached = {p: read(p) for p in entries}
    pending = list(scripts)
    runner = base / 'test-internal-harnesses.py'
    manifest_path = base / 'internal-harnesses.json'
    progressed = True
    while progressed:
        progressed = False
        for script in list(pending):
            if any(owner != script and script.name in text for owner, text in reached.items()):
                reached[script] = read(script)
                pending.remove(script)
                progressed = True
        if runner in reached and manifest_path not in reached and manifest_path.is_file():
            try:
                checkers = [h.get('checker') for h in json.loads(read(manifest_path)).get('harnesses', [])]
            except json.JSONDecodeError:
                checkers = []
            reached[manifest_path] = '\n'.join(c for c in checkers if isinstance(c, str))
            progressed = True
    problems += [f'checker script is reached from no profile: {p.relative_to(root)}' for p in pending]
    registered_scripts = {p for p in scripts if p in reached}

    # Rule 1: harness files.
    try:
        manifest = json.loads(read(manifest_path))
    except (OSError, json.JSONDecodeError) as error:
        return problems + [f'harness manifest is unreadable: {error}']
    declared = {}
    for harness in manifest.get('harnesses', []):
        name = harness.get('file')
        if name in declared:
            problems.append(f'harness is declared twice: {name}')
        declared[name] = harness
    consumed = manifest.get('consumed', {})
    for name in sorted(set(declared) | set(consumed)):
        if not (base / name).is_file():
            problems.append(f'declared file is missing: {name}')
    for name in sorted(set(declared) & set(consumed)):
        problems.append(f'file is both a harness and a consumed input: {name}')
    consumers = {}  # text of everything that may legitimately read an input
    if (base / 'test-internal-harnesses.py') in registered_scripts:
        for name, harness in declared.items():
            if (base / name).is_file():
                arguments = ' '.join(a for case in harness.get('cases', []) for a in case.get('args', []))
                consumers[name] = read(base / name) + '\n' + arguments
    elif declared:
        problems.append('the internal harness runner is reached from no profile')
    for script in registered_scripts:
        consumers[str(script.relative_to(base)) if base in script.parents else str(script.relative_to(root))] = reached[script]
    waiting = dict(sorted(consumed.items()))
    for name, users in list(waiting.items()):
        if not isinstance(users, list) or not users:
            problems.append(f'consumed input names no consumer: {name}')
            del waiting[name]
    progressed = True
    while progressed:
        # A consumed file becomes a consumer once every consumer it names is one.
        progressed = False
        for name, users in list(waiting.items()):
            if all(user in consumers for user in users):
                del waiting[name]
                progressed = True
                missing = [user for user in users if not names(consumers[user], Path(name).stem)]
                problems += [f'consumer {user} does not name {name}' for user in missing]
                if not missing and (base / name).is_file():
                    consumers[name] = read(base / name)
    for name, users in waiting.items():
        problems += [f'consumer of {name} is not registered: {user}' for user in users if user not in consumers]
    for area in AREAS:
        for path in sorted((base / area).glob('*.pw')):
            name = str(path.relative_to(base))
            if name not in declared and name not in consumed:
                problems.append(f'test file is declared by no gate: tests/compiler/{name}')

    # Rule 2: input directories.
    everything = '\n'.join(consumers.values())
    for area in AREAS:
        if not (base / area).is_dir():
            continue
        groups = []
        for directory in sorted(p for p in (base / area).iterdir() if p.is_dir()):
            if directory.name == '__pycache__':
                continue
            # `fixtures/` only groups input directories; any other directory is one.
            groups += sorted(p for p in directory.iterdir() if p.is_dir()) if directory.name == 'fixtures' else [directory]
            if directory.name == 'fixtures':
                for path in sorted(p for p in directory.iterdir() if p.is_file()):
                    if not names(everything, path.stem):
                        problems.append(f'input is named by no registered consumer: {path.relative_to(root)}')
        for group in groups:
            if not names(everything, group.name):
                problems.append(f'input directory is named by no registered consumer: {group.relative_to(root)}')
    return problems


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def self_test():
    valid = {
        'tests/harness/test.sh': 'python3 tests/compiler/test-internal-harnesses.py\npython3 tests/compiler/frontend/test-probe.py\n',
        'tests/compiler/test-internal-harnesses.py': '',
        'tests/compiler/frontend/test-probe.py': 'reads Consumed.pw',
        'tests/compiler/frontend/Declared.pw': 'reads fixtures/Group and Imported',
        'tests/compiler/frontend/Probe.pw': '',
        'tests/compiler/frontend/test-probe-cases.py': '',
        'tests/compiler/frontend/Consumed.pw': '',
        'tests/compiler/frontend/Imported.pw': 'uses Nested',
        'tests/compiler/frontend/Nested.pw': '',
        'tests/compiler/frontend/fixtures/Group/Input.pw': '',
        'tests/compiler/frontend/Cases/Input.pw': '',
        'tests/compiler/internal-harnesses.json': json.dumps({
            'harnesses': [{'file': 'frontend/Declared.pw', 'cases': [{'args': ['tests/compiler/frontend/Cases/Input.pw']}]},
                          {'file': 'frontend/Probe.pw', 'checker': 'frontend/test-probe-cases.py'}],
            'consumed': {'frontend/Consumed.pw': ['frontend/test-probe.py'], 'frontend/Imported.pw': ['frontend/Declared.pw'],
                         'frontend/Nested.pw': ['frontend/Imported.pw']}}),
    }
    def problems_of(change):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            write(root, valid)
            change(root)
            return check(root)
    assert problems_of(lambda root: None) == [], problems_of(lambda root: None)
    controls = [
        ('an undeclared harness', lambda r: write(r, {'tests/compiler/frontend/Stray.pw': ''}), 'declared by no gate: tests/compiler/frontend/Stray.pw'),
        ('a declared file that is missing', lambda r: (r / 'tests/compiler/frontend/Declared.pw').unlink(), 'declared file is missing: frontend/Declared.pw'),
        ('a consumed file whose consumer is not registered',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/compiler/test-internal-harnesses.py\n'}), 'is not registered: frontend/test-probe.py'),
        ('a consumer that does not name the file', lambda r: write(r, {'tests/compiler/frontend/test-probe.py': ''}), 'does not name frontend/Consumed.pw'),
        ('a checker script no profile reaches', lambda r: write(r, {'tests/tooling/test-stray.py': ''}), 'reached from no profile: tests/tooling/test-stray.py'),
        ('an input directory nobody names', lambda r: write(r, {'tests/compiler/frontend/fixtures/Orphan/Input.pw': ''}), 'fixtures/Orphan'),
        ('a runner no profile reaches',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/compiler/frontend/test-probe.py\n'}), 'runner is reached from no profile'),
        ('a consumed file whose consumer is consumed by nobody registered',
         lambda r: write(r, {'tests/compiler/frontend/Declared.pw': 'reads fixtures/Group'}), 'is not registered: frontend/Imported.pw'),
        ('a checker of a harness when the runner is not reached',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/compiler/frontend/test-probe.py\n'}),
         'reached from no profile: tests/compiler/frontend/test-probe-cases.py'),
        ('a file declared twice', lambda r: write(r, {'tests/compiler/internal-harnesses.json': json.dumps({
            'harnesses': [{'file': 'frontend/Declared.pw', 'cases': [{}]}, {'file': 'frontend/Consumed.pw', 'cases': [{}]}],
            'consumed': {'frontend/Consumed.pw': ['frontend/test-probe.py'], 'frontend/Imported.pw': ['frontend/Declared.pw']}})}),
         'both a harness and a consumed input: frontend/Consumed.pw'),
    ]
    for title, change, expected in controls:
        found = problems_of(change)
        assert any(expected in problem for problem in found), (title, found)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
    problems = check(args.root.resolve())
    for problem in problems:
        print('registration: ' + problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
