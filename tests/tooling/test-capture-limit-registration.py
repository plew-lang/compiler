#!/usr/bin/env python3
"""The ASan B worker must execute its registered profiles and propagate failures."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = Path('tests/compiler/frontend/test-closure-capture-limits.py')
PRIVATE_PROFILE = Path('tests/compiler/frontend/test-private-frontend.py')
PRIVATE_PROFILES = ('call-inference', 'obligation-evidence')
assert str(PROFILE) in (ROOT / 'tests/harness/normal-checks.sh').read_text()
assert 'if result.source_rejection:' in (ROOT / 'scripts/support/normal_case_worker.py').read_text()

FAKE = r'''#!/usr/bin/env python3
import os,sys
from pathlib import Path
name=Path(sys.argv[-1]).stem
mode='check' if '--check' in sys.argv else ('orc' if '--run' in sys.argv else 'aot')
limits={'GenericStruct','FunctionValue','UnusedGenericStruct','UnusedFunctionValue','GenericSubstitution','FunctionSubstitution','Nested','UnusedNested'}
if name in limits:
    if (name.startswith('Unused') and mode=='orc') or (name.endswith('Substitution') and mode=='check'):
        sys.exit(0)
    if 'Nested' in name:
        message='v1 rejects nested closure literals; use a named helper or a single closure boundary'
    else:
        kind='generic struct' if 'Generic' in name else 'function-typed'
        message='closure capture of '+kind+' values is not implemented'
    domain=os.environ.get('CAPTURE_TEST_DOMAIN','unimplemented')
    if os.environ.get('CAPTURE_TEST_SANITIZER'):
        message+='\nERROR: AddressSanitizer: controlled failure'
elif 'reject' in sys.argv[-1]:
    domain='source';message='controlled source rejection'
else:
    sys.exit(0)
fd=os.environ.get('_PLEW_COMPILER_FAILURE_FD')
if fd:
    record='plew.compiler.failure.v1\n'+os.environ['_PLEW_COMPILER_FAILURE_ID']+'\n'+domain+'\n'
    os.write(int(fd),record.encode())
sys.stderr.write('plewc: error: '+message+'\n')
sys.exit(1)
'''

# The private compiler profile has its own real execution tests. At this
# scheduler boundary, exercise its invocation and failure propagation.
PRIVATE_PROBE = '''
import os
from pathlib import Path
import sys

assert Path(os.environ['PLEWC']).resolve() == (Path.cwd() / 'plewc_asan').resolve()
flag, profile, mode_flag, mode = sys.argv[1:]
assert (flag, mode_flag, mode) == ('--profile', '--mode', 'compile-only')
print('ran private ' + profile + ' compile probe')
sys.exit(profile == os.environ['PRIVATE_PROFILE_FAILURE'])
'''

cases = [
    ('unimplemented', 'unimplemented', False, '', 0),
    ('limit', 'limit', False, '', 1),
    ('source', 'source', False, '', 1),
    ('sanitizer', 'unimplemented', True, '', 1),
    *((profile, 'unimplemented', False, profile, 1) for profile in PRIVATE_PROFILES),
]
for label, domain, sanitizer, private_failure, expected in cases:
    with tempfile.TemporaryDirectory(prefix='capture-limit-registration-') as folder:
        root=Path(folder)
        for path in ['tests/harness/asan-compile-corpus.sh',str(PROFILE)]:
            target=root/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy(ROOT/path,target)
        (root / PRIVATE_PROFILE).write_text(PRIVATE_PROBE)
        shutil.copytree(ROOT/'scripts/support',root/'scripts/support',ignore=shutil.ignore_patterns('__pycache__','vendor'))
        target=root/'tests/compiler/frontend/fixtures/ClosureCaptureLimits'
        shutil.copytree(ROOT/'tests/compiler/frontend/fixtures/ClosureCaptureLimits',target)
        for phase in ['run','reject','panic']:
            path=root/'tests/fixtures'/phase/'Control.pw';path.parent.mkdir(parents=True);path.write_text('fn main() {}\n')
        # B also compiles the program of the tests that import the compiler.
        path=root/'tests/compiler/run/Tests.pw';path.parent.mkdir(parents=True);path.write_text('fn main() {}\n')
        (root/'src').mkdir();(root/'src/_.pw').write_text('fn main() {}\n')
        (root/'Plew.toml').write_text('');(root/'Plew.lock').write_text('')
        compiler=root/'plewc_asan';compiler.write_text(FAKE);compiler.chmod(0o755)
        logs=root/'logs';logs.mkdir()
        env=os.environ|{'PLEW_TEST_JOBS':'1','TMP':str(logs),'PLEWC':str(root/'wrong-compiler'),
                        'CAPTURE_TEST_DOMAIN':domain,'CAPTURE_TEST_SANITIZER':'1' if sanitizer else '',
                        'PRIVATE_PROFILE_FAILURE':private_failure}
        result=subprocess.run(['sh','tests/harness/asan-compile-corpus.sh'],cwd=root,env=env,capture_output=True,timeout=50)
        assert result.returncode==expected,(label,result.stdout,result.stderr)
        assert b'clean (4 files)' in result.stdout,(label,result.stdout)
        receipt=json.loads((logs/'capture-limits/result.json').read_text())
        assert receipt['compiler']==str(compiler.resolve()) and len(receipt['cases'])==24
        for profile in PRIVATE_PROFILES:
            assert result.stdout.splitlines().count(f'ran private {profile} compile probe'.encode()) == 1,(label,result.stdout)
            assert (f'FAIL {profile}-private compile'.encode() in result.stdout) == (profile == private_failure),(label,result.stdout)
        capture_failed = domain != 'unimplemented' or sanitizer
        assert len(receipt['errors'])==(19 if capture_failed else 0),(label,receipt['errors'])
        if not capture_failed:
            assert b'PASS closure-capture-limits' in result.stdout
        else:
            assert b'FAIL closure-capture-limits' in result.stdout
print('PASS capture limit registration: real B worker selection and failure propagation from both profiles')
