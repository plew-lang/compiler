#!/usr/bin/env python3
"""Every Unimplemented refusal names an open owner task (com-6k7i).

FailureDomain.Unimplemented means the specification admits the program but this
compiler does not support it yet. Unlike Limit, it must disappear when its owner
lands, so each producer and each test that expects the domain carries an
`unimplemented-owner: <task>` marker whose task is still open. A closed or
missing owner fails here, which is the signal to remove or reassign the refusal.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
MARKER = re.compile(r'unimplemented-owner: ((?:com|met)-[0-9a-z]{4})\b')
PRODUCER = re.compile(r'failureDomain[:=] ?<FailureDomain\.Unimplemented />')
OPEN = {'open', 'in_progress'}
WINDOW = 4
# A producer whose refusal must remain Unimplemented; dropping one silently
# would let the domain decay back to Limit or Source.
REQUIRED = {
    'src/Codegen/Mono/Call.pw': 3,
    'src/Codegen/Resolve/Record.pw': 1,
    'src/Backend/Llvm/ProvidedFns.pw': 2,
}


def status(task, root=ROOT):
    path = root / 'docs/issues' / (task + '.md')
    if not path.exists():
        return None
    for line in path.read_text().splitlines():
        if line.startswith('status: '):
            return line[len('status: '):].strip()
    return None


def owner_errors(label, task, root=ROOT):
    state = status(task, root)
    if state is None:
        return [label + ': owner ' + task + ' does not exist']
    if state not in OPEN:
        return [label + ': owner ' + task + ' is ' + state + '; remove or reassign the refusal']
    return []


def check(root=ROOT, required=REQUIRED):
    errors, producers, markers = [], {}, 0
    for path in sorted((root / 'src').rglob('*.pw')):
        relative = str(path.relative_to(root))
        lines = path.read_text().splitlines()
        for index, line in enumerate(lines):
            label = relative + ':' + str(index + 1)
            # Every source marker names an open owner, beside a producer or not.
            for match in MARKER.finditer(line):
                markers += 1
                errors += owner_errors(label, match.group(1), root)
            if not PRODUCER.search(line):
                continue
            producers[relative] = producers.get(relative, 0) + 1
            if not any(MARKER.search(previous) for previous in lines[max(0, index - WINDOW):index + 1]):
                errors.append(label + ': Unimplemented producer names no owner within ' + str(WINDOW) + ' lines')
    for relative, count in required.items():
        if producers.get(relative, 0) < count:
            errors.append(relative + ': expected at least ' + str(count) + ' Unimplemented producers, found ' +
                          str(producers.get(relative, 0)))
    for path in sorted((root / 'tests').rglob('*')):
        if not path.is_file() or path.suffix not in ('.pw', '.py', '.err', '.sh'):
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        text = path.read_text(errors='replace')
        for index, line in enumerate(text.splitlines()):
            for match in MARKER.finditer(line):
                markers += 1
                errors += owner_errors(str(path.relative_to(root)) + ':' + str(index + 1), match.group(1), root)
    return errors, sum(producers.values()), markers


def self_test():
    import tempfile
    producer = 'return <Result.Err error=d(failureDomain: <FailureDomain.Unimplemented />) />\n'
    cases = [
        ('owned', '// unimplemented-owner: com-aaaa\n' + producer, 'open', ''),
        ('in-progress owner', '// unimplemented-owner: com-aaaa\n' + producer, 'in_progress', ''),
        ('unowned', producer, 'open', 'names no owner'),
        ('owner too far', '// unimplemented-owner: com-aaaa\n' + '\n' * WINDOW + producer, 'open', 'names no owner'),
        ('closed owner', '// unimplemented-owner: com-aaaa\n' + producer, 'closed', 'is closed'),
        ('missing owner', '// unimplemented-owner: com-bbbb\n' + producer, 'open', 'does not exist'),
        ('required producer removed', 'val x = 1\n', 'open', 'expected at least 1'),
        ('orphan source marker', '// unimplemented-owner: com-bbbb\n' + '\n' * WINDOW +
         '// unimplemented-owner: com-aaaa\n' + producer, 'open', 'does not exist'),
    ]
    for label, source, state, expected in cases:
        with tempfile.TemporaryDirectory(prefix='unimplemented-owners-') as folder:
            root = Path(folder)
            (root / 'src').mkdir()
            (root / 'src/A.pw').write_text(source)
            (root / 'docs/issues').mkdir(parents=True)
            (root / 'docs/issues/com-aaaa.md').write_text('---\nid: com-aaaa\nstatus: ' + state + '\n---\n')
            (root / 'tests').mkdir()
            errors, _, _ = check(root, {'src/A.pw': 1})
            assert (expected == '') == (errors == []) and all(expected in error for error in errors), (label, errors)
    with tempfile.TemporaryDirectory(prefix='unimplemented-owners-') as folder:
        root = Path(folder)
        (root / 'src').mkdir()
        (root / 'docs/issues').mkdir(parents=True)
        (root / 'docs/issues/com-aaaa.md').write_text('---\nstatus: closed\n---\n')
        (root / 'tests').mkdir()
        (root / 'tests/Case.pw').write_text('// unimplemented-owner: com-aaaa\n')
        errors, _, markers = check(root, {})
        assert markers == 1 and len(errors) == 1 and 'is closed' in errors[0], errors
    return len(cases) + 1


def main():
    controls = self_test() if '--self-test' in sys.argv[1:] else 0
    errors, producers, markers = check()
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print('PASS unimplemented owners: ' + str(producers) + ' producers and ' + str(markers) +
          ' source and test markers name open tasks; ' + str(controls) + ' controls')
    return 0


if __name__ == '__main__':
    sys.exit(main())
