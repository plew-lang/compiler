#!/usr/bin/env python3
"""Every committed test is reached from a standard profile; none is manual.

Checked over the tree at --root (default: this checkout):

1. Each `.pw` directly under tests/compiler/{frontend,codegen,mid,run} is declared
   in tests/compiler/internal-harnesses.json: as a harness the internal runner
   builds and runs, as a combined test program under `programs`, or under
   `consumed` with the registered consumers that
   read it: a checker script, a declared harness, or another consumed file
   whose own consumers are registered (a module a harness imports). A consumer
   must name the file.
2. Each file in a directory below those three is read by a registered
   consumer: one consumer names both its directory and its stem, a covered
   `.pw` imports it with a relative `use` or `part` that resolves to it (a
   directory resolves to its `_.pw`), or
   its directory is declared under
   `enumerated` with the registered consumers that read the whole directory
   (each must name the directory).
3. Each `test-*.py` / `test-*.sh` under tests/ outside tests/harness is named
   by a profile entry (a file of tests/harness), by a script that is (a
   support script under scripts/support included, such as the case worker a
   profile runs), or as the `checker` of a declared harness once the internal
   runner is reached.
   A name is a path that ends at the script; a bare file name counts only
   from the script's own directory.
4. Each other file directly under the three directories (an expected output,
   a C source) is named by the manifest with its directory, or a registered
   script names it or its stem: from the same directory, or together with the
   directory's name.

Files whose name starts with a dot are not inputs and are ignored.

A name counts only outside full-line comments and Python docstrings, and this
script's own text registers nothing. A name inside another string still
counts: the check reads text, it does not execute the profiles.

Each violation is one `FAIL registration(<violation>)` line that names the
file. `--self-test` runs the controls of these rules on miniature trees first.
"""
import argparse
import ast
import json
from pathlib import Path
import re
import sys
import tempfile

AREAS = ('frontend', 'codegen', 'mid', 'run')


COMMENT = {'.pw': '//', '.py': '#', '.sh': '#'}


def code(path):
    """The text of a file without its full-line comments and, in Python, its docstrings."""
    text = path.read_text(errors='replace')
    mark = COMMENT.get(path.suffix)
    if mark is None:
        return text
    lines = text.split('\n')
    if path.suffix == '.py':
        try:
            tree = ast.parse(text)
        except SyntaxError:
            tree = None
        for node in ast.walk(tree) if tree else ():
            # A string that is a statement of its own says something; it runs nothing.
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                for index in range(node.lineno - 1, node.end_lineno):
                    lines[index] = ''
    return '\n'.join(line for line in lines if not line.lstrip().startswith(mark))


def stem(path):
    return path.name.split('.')[0]


def names(text, name):
    return re.search(r'(?<![A-Za-z0-9_])' + re.escape(name) + r'(?![A-Za-z0-9_])', text) is not None


def reaches(owner, text, script, tests):
    """Whether text, the code of owner, names script: by a path that ends at it, or bare from its own directory."""
    relative = str(script.relative_to(tests.parent))
    for match in re.finditer(re.escape(script.name) + r'(?![A-Za-z0-9_])', text):
        before = re.search(r'[A-Za-z0-9_./-]*$', text[:match.start()]).group()
        before = re.sub(r'^(?:\.{1,2}/)+', '', before)
        if before == '':
            if owner.parent == script.parent:
                return True
        elif before.endswith('/') and ('/' + relative).endswith('/' + before + script.name):
            return True
    return False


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
    reached = {p: code(p) for p in entries}
    this = Path(__file__).name
    pending = list(scripts)
    # Support scripts relay a profile to the scripts they run; an unreached one is not a failure.
    relays = sorted((root / 'scripts/support').glob('*.py')) if (root / 'scripts/support').is_dir() else []
    runner = base / 'test-internal-harnesses.py'
    manifest_path = base / 'internal-harnesses.json'
    progressed = True
    while progressed:
        progressed = False
        for script in list(pending) + list(relays):
            if any(owner != script and reaches(owner, text, script, tests) for owner, text in reached.items()):
                reached[script] = '' if script.name == this else code(script)
                (pending if script in pending else relays).remove(script)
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
    for name in manifest.get('programs', {}):
        if name in declared:
            problems.append(f'harness is declared twice: {name}')
        declared[name] = {}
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
                consumers[name] = code(base / name) + '\n' + arguments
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
                    consumers[name] = code(base / name)
    for name, users in waiting.items():
        problems += [f'consumer of {name} is not registered: {user}' for user in users if user not in consumers]
    for area in AREAS:
        for path in sorted((base / area).glob('*.pw')):
            name = str(path.relative_to(base))
            if name not in declared and name not in consumed:
                problems.append(f'test file is declared by no gate: tests/compiler/{name}')

    # Rule 2: the files of the input directories.
    whole = set()
    enumerated = manifest.get('enumerated', {})
    for directory, users in sorted(enumerated.items()):
        if not (base / directory).is_dir():
            problems.append(f'enumerated directory is missing: {directory}')
        elif not isinstance(users, list) or not users:
            problems.append(f'enumerated directory names no consumer: {directory}')
        else:
            unable = [user for user in users if user not in consumers or not names(consumers[user], Path(directory).name)]
            problems += [f'consumer {user} does not enumerate {directory}' for user in unable]
            if not unable:
                whole.add(base / directory)
    for area in AREAS:
        files = [p for p in sorted((base / area).rglob('*'))
                 if p.is_file() and p.parent != base / area and '__pycache__' not in p.parts and not p.name.startswith('.')]
        covered = {p for p in files if any(directory in p.parents for directory in whole)
                   or any(names(text, p.parent.name) and names(text, stem(p)) for text in consumers.values())}
        pending = [p for p in covered if p.suffix == '.pw']
        while pending:
            # A covered module brings in the files its relative imports resolve to.
            module = pending.pop()
            for line in code(module).split('\n'):
                found = re.match(r'\s*(?:pub\s+)?(?:use|part)\s+(\.{1,2}/[A-Za-z0-9_./]*)', line)
                if not found:
                    continue
                *directories, last = found.group(1).split('/')
                target = (module.parent / '/'.join(directories)).resolve() / last.split('.')[0]
                for path in files:
                    if path not in covered and path.resolve() in (target.with_suffix('.pw'), target / '_.pw'):
                        covered.add(path)
                        if path.suffix == '.pw':
                            pending.append(path)
        problems += [f'input is read by no registered consumer: {p.relative_to(root)}' for p in files if p not in covered]

    # Rule 4: the other files beside the tests (expected outputs, C sources).
    manifest_text = read(manifest_path)
    for area in AREAS:
        for path in sorted((base / area).glob('*')):
            if not path.is_file() or path.suffix == '.pw' or path in scripts or path.name == 'README.md' or path.name.startswith('.'):
                continue
            by_script = any((names(text, path.name) or names(text, stem(path))) and (script.parent == path.parent or names(text, area))
                            for script, text in ((p, reached[p]) for p in registered_scripts))
            if not (names(manifest_text, f'{area}/{path.name}') or by_script):
                problems.append(f'file beside the tests is named by no gate: {path.relative_to(root)}')
    return problems


def write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def self_test():
    valid = {
        'tests/harness/test.sh': 'python3 tests/compiler/test-internal-harnesses.py\npython3 tests/compiler/frontend/test-probe.py\n'
                                 'python3 scripts/support/worker.py\n',
        'scripts/support/worker.py': 'runs tests/tooling/test-relayed.py',
        'tests/tooling/test-relayed.py': '',
        'tests/compiler/test-internal-harnesses.py': '',
        'tests/compiler/frontend/test-probe.py': 'reads Consumed.pw, links Probe.c and reads every file of Whole',
        'tests/compiler/frontend/Declared.pw': 'reads fixtures/Group/Input and Imported',
        'tests/compiler/frontend/fixtures/Group/Used.pw': '',
        'tests/compiler/frontend/Whole/One.pw': '',
        'tests/compiler/frontend/Probe.pw': '',
        'tests/compiler/frontend/test-probe-cases.py': '',
        'tests/compiler/frontend/Consumed.pw': '',
        'tests/compiler/frontend/Imported.pw': 'uses Nested',
        'tests/compiler/frontend/Nested.pw': '',
        'tests/compiler/frontend/fixtures/Group/Input.pw': 'use ./Used only { value }',
        'tests/compiler/frontend/Cases/Input.pw': '',
        'tests/compiler/frontend/Declared.out': '',
        'tests/compiler/frontend/Probe.c': '',
        'tests/compiler/frontend/Tests.pw': 'use ./Member only { testMember }',
        'tests/compiler/frontend/Member.pw': '',
        'tests/compiler/internal-harnesses.json': json.dumps({
            'programs': {'frontend/Tests.pw': {}},
            'harnesses': [{'file': 'frontend/Declared.pw',
                           'cases': [{'args': ['tests/compiler/frontend/Cases/Input.pw'], 'stdout_file': 'frontend/Declared.out'}]},
                          {'file': 'frontend/Member.pw', 'program': 'frontend/Tests.pw', 'cases': [{}]},
                          {'file': 'frontend/Probe.pw', 'checker': 'frontend/test-probe-cases.py'}],
            'consumed': {'frontend/Consumed.pw': ['frontend/test-probe.py'], 'frontend/Imported.pw': ['frontend/Declared.pw'],
                         'frontend/Nested.pw': ['frontend/Imported.pw']},
            'enumerated': {'frontend/Whole': ['frontend/test-probe.py']}}),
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
        ('a declared program that is missing', lambda r: (r / 'tests/compiler/frontend/Tests.pw').unlink(), 'declared file is missing: frontend/Tests.pw'),
        ('a consumed file whose consumer is not registered',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/compiler/test-internal-harnesses.py\n'}), 'is not registered: frontend/test-probe.py'),
        ('a consumer that does not name the file', lambda r: write(r, {'tests/compiler/frontend/test-probe.py': ''}), 'does not name frontend/Consumed.pw'),
        ('a checker script no profile reaches', lambda r: write(r, {'tests/tooling/test-stray.py': ''}), 'reached from no profile: tests/tooling/test-stray.py'),
        ('a script named only by a support script no profile runs',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/compiler/test-internal-harnesses.py\npython3 tests/compiler/frontend/test-probe.py\n'}),
         'reached from no profile: tests/tooling/test-relayed.py'),
        ('an input directory nobody names', lambda r: write(r, {'tests/compiler/frontend/fixtures/Orphan/Input.pw': ''}), 'fixtures/Orphan'),
        ('a runner no profile reaches',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/compiler/frontend/test-probe.py\n'}), 'runner is reached from no profile'),
        ('a consumed file whose consumer is consumed by nobody registered',
         lambda r: write(r, {'tests/compiler/frontend/Declared.pw': 'reads fixtures/Group'}), 'is not registered: frontend/Imported.pw'),
        ('a checker of a harness when the runner is not reached',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/compiler/frontend/test-probe.py\n'}),
         'reached from no profile: tests/compiler/frontend/test-probe-cases.py'),
        ('a runner that only this check names',
         lambda r: write(r, {'tests/harness/test.sh': 'python3 tests/tooling/test-registration.py\npython3 tests/compiler/frontend/test-probe.py\n',
                             'tests/tooling/test-registration.py': 'tests/compiler/test-internal-harnesses.py'}),
         'runner is reached from no profile'),
        ('a script named only in a comment of a profile',
         lambda r: write(r, {'tests/harness/test-gen.sh': '  # tests/tooling/test-stray.py is not wired yet\n', 'tests/tooling/test-stray.py': ''}),
         'reached from no profile: tests/tooling/test-stray.py'),
        ('a script named only in a docstring of a registered script',
         lambda r: write(r, {'tests/compiler/frontend/test-probe.py': '\'\'\'Controls: tests/tooling/test-stray.py\'\'\'\nprint(\'reads Consumed.pw and every file of Whole\')\n',
                             'tests/tooling/test-stray.py': ''}),
         'reached from no profile: tests/tooling/test-stray.py'),
        ('a script named only under scripts/',
         lambda r: write(r, {'scripts/diagnostics/probe.sh': 'python3 tests/tooling/test-stray.py\n', 'tests/tooling/test-stray.py': ''}),
         'reached from no profile: tests/tooling/test-stray.py'),
        ('a consumer that names the file only in a comment',
         lambda r: write(r, {'tests/compiler/frontend/test-probe.py': '# reads Consumed.pw\nevery file of Whole'}),
         'does not name frontend/Consumed.pw'),
        ('a new file in a directory whose other files are read',
         lambda r: write(r, {'tests/compiler/frontend/fixtures/Group/Stray.pw': ''}),
         'read by no registered consumer: tests/compiler/frontend/fixtures/Group/Stray.pw'),
        ('an enumerated directory its consumer does not name',
         lambda r: write(r, {'tests/compiler/frontend/test-probe.py': 'reads Consumed.pw'}),
         'frontend/test-probe.py does not enumerate frontend/Whole'),
        ('a script whose name another directory registers',
         lambda r: write(r, {'tests/compiler/codegen/test-probe.py': ''}), 'reached from no profile: tests/compiler/codegen/test-probe.py'),
        ('a script whose name is the end of a longer name',
         lambda r: write(r, {'tests/harness/test-gen.sh': 'python3 tests/tooling/old-test-stray.py\n', 'tests/tooling/test-stray.py': ''}),
         'reached from no profile: tests/tooling/test-stray.py'),
        ('a script named without its path from another directory',
         lambda r: write(r, {'tests/harness/test-gen.sh': 'python3 test-stray.py\n', 'tests/tooling/test-stray.py': ''}),
         'reached from no profile: tests/tooling/test-stray.py'),
        ('a file that only an import of another directory resolves by stem',
         lambda r: write(r, {'tests/compiler/frontend/test-probe.py': 'reads Consumed.pw and every file of Whole and Other/Kept',
                             'tests/compiler/frontend/fixtures/Other/Kept.pw': '', 'tests/compiler/frontend/fixtures/Other/Used.pw': ''}),
         'read by no registered consumer: tests/compiler/frontend/fixtures/Other/Used.pw'),
        ('a file that only a package import names',
         lambda r: write(r, {'tests/compiler/frontend/fixtures/Group/Input.pw': 'use ./Used only { value }\nuse @Std/Core only { other }\n',
                             'tests/compiler/frontend/fixtures/Group/Core.pw': ''}),
         'read by no registered consumer: tests/compiler/frontend/fixtures/Group/Core.pw'),
        ('a file beside the module a directory import resolves to',
         lambda r: write(r, {'tests/compiler/frontend/fixtures/Group/Input.pw': 'use ./Used only { value }\nuse ./Sub only { other }\n',
                             'tests/compiler/frontend/fixtures/Group/Sub/_.pw': '', 'tests/compiler/frontend/fixtures/Group/Sub/Stray.pw': ''}),
         'read by no registered consumer: tests/compiler/frontend/fixtures/Group/Sub/Stray.pw'),
        ('an expected output the manifest names in another directory',
         lambda r: write(r, {'tests/compiler/mid/Declared.out': ''}), 'named by no gate: tests/compiler/mid/Declared.out'),
        ('a C source a script of another directory names without the directory',
         lambda r: write(r, {'tests/compiler/mid/Probe.c': ''}), 'named by no gate: tests/compiler/mid/Probe.c'),
        ('a script whose name ends a longer name in its own directory',
         lambda r: write(r, {'tests/compiler/frontend/test-probe.py': 'reads Consumed.pw, links Probe.c, reads every file of Whole, runs old-test-stray.py',
                             'tests/compiler/frontend/test-stray.py': ''}),
         'reached from no profile: tests/compiler/frontend/test-stray.py'),
        ('a script whose name starts a longer name in its own directory',
         lambda r: write(r, {'tests/compiler/frontend/test-probe.py': 'reads Consumed.pw, links Probe.c, reads every file of Whole, runs test-stray.pyx',
                             'tests/compiler/frontend/test-stray.py': ''}),
         'reached from no profile: tests/compiler/frontend/test-stray.py'),
        ('an expected output nobody names',
         lambda r: write(r, {'tests/compiler/frontend/Orphan.out': ''}), 'named by no gate: tests/compiler/frontend/Orphan.out'),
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
        print('FAIL registration(' + re.sub(r'\s+', '_', problem) + ')', flush=True)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
