#!/usr/bin/env python3
"""Content-addressed storage of the bootstrap LLVM seed in Cloudflare R2.

The seed `.ll` is not tracked by Git. `bootstrap/seed.json` pins its SHA-256,
size and object key, and the SHA-256 of the tracked runtime C file. Objects are
gzip-compressed under `seeds/<sha256 of the uncompressed .ll>.ll.gz` and are
accessed through R2's S3-compatible API, signed with AWS Signature Version 4.

  fetch    make bootstrap/plewc.seed.ll match the manifest (download if needed)
  publish  upload the local seed, verify it by reading it back, then pin it
  verify   check the local seed pair against the manifest without network
  credentials  check that credentials are readable, without network

Credentials are read from `$PLEW_DEV_CONFIG/r2-credentials` (default
`~/.config/plew-dev/r2-credentials`): the Access Key ID on the first line and
the Secret Access Key on the second, from an R2 API token scoped to the bucket.
They are read only immediately before a request and are never printed, logged
or exported. Python standard library only.
"""
from datetime import datetime, timezone
import gzip
import hashlib
import hmac
import http.client
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

SEED = 'bootstrap/plewc.seed.ll'
RUNTIME = 'bootstrap/plewc.seed.runtime.c'
MANIFEST = 'bootstrap/seed.json'
STORE = 'bootstrap/seed-store.json'
REGION = 'auto'
TIMEOUT_SECONDS = 300


class SeedStoreError(Exception):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def field(record, *names, source):
    try:
        for name in names:
            record = record[name]
        return record
    except (KeyError, TypeError):
        raise SeedStoreError(f'{source} lacks {".".join(names)}') from None


def read_json(path):
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        raise SeedStoreError(f'missing {path}') from None
    except json.JSONDecodeError as error:
        raise SeedStoreError(f'invalid JSON in {path}: {error}') from None


def write_atomic(path, data):
    descriptor, name = tempfile.mkstemp(prefix=f'.{path.name}.', suffix='.partial', dir=path.parent)
    try:
        os.fchmod(descriptor, 0o644)
        with os.fdopen(descriptor, 'wb') as output:
            output.write(data)
        os.replace(name, path)
    except BaseException:
        Path(name).unlink(missing_ok=True)
        raise


def config_directory(env):
    if env.get('PLEW_DEV_CONFIG'):
        return Path(env['PLEW_DEV_CONFIG'])
    if os.name == 'nt' and env.get('APPDATA'):
        return Path(env['APPDATA']) / 'plew-dev'
    return Path.home() / '.config/plew-dev'


def read_credentials(env):
    path = config_directory(env) / 'r2-credentials'
    try:
        mode = path.stat().st_mode
    except FileNotFoundError:
        raise SeedStoreError(f'missing R2 credentials file {path}') from None
    if os.name == 'posix' and mode & (stat.S_IRWXG | stat.S_IRWXO):
        raise SeedStoreError(f'R2 credentials file {path} must not grant group/other permission (chmod 600)')
    lines = [line.strip() for line in path.read_text().splitlines() if line.strip()]
    if len(lines) != 2:
        raise SeedStoreError(f'R2 credentials file {path} must hold the Access Key ID and Secret Access Key on two lines')
    return lines[0], lines[1]


def signing_key(secret, day, region, service):
    key = ('AWS4' + secret).encode()
    for part in (day, region, service, 'aws4_request'):
        key = hmac.new(key, part.encode(), hashlib.sha256).digest()
    return key


def sign(method, host, path, query, headers, payload_hash, access_key, secret, now, region=REGION, service='s3'):
    """Return the AWS Signature Version 4 Authorization header value."""
    amz_date = now.strftime('%Y%m%dT%H%M%SZ')
    day = amz_date[:8]
    signed = {'host': host, 'x-amz-content-sha256': payload_hash, 'x-amz-date': amz_date}
    signed.update({name.lower(): value.strip() for name, value in headers.items()})
    names = sorted(signed)
    canonical = '\n'.join([method, path, query,
                           ''.join(f'{name}:{signed[name]}\n' for name in names),
                           ';'.join(names), payload_hash])
    scope = f'{day}/{region}/{service}/aws4_request'
    to_sign = '\n'.join(['AWS4-HMAC-SHA256', amz_date, scope, sha256(canonical.encode())])
    signature = hmac.new(signing_key(secret, day, region, service), to_sign.encode(), hashlib.sha256).hexdigest()
    return f'AWS4-HMAC-SHA256 Credential={access_key}/{scope}, SignedHeaders={";".join(names)}, Signature={signature}'


class Store:
    def __init__(self, root, env):
        config = read_json(root / STORE)
        account = field(config, 'account_id', source=STORE)
        self.endpoint = config.get('endpoint', f'https://{account}.r2.cloudflarestorage.com').rstrip('/')
        self.bucket = field(config, 'bucket', source=STORE)
        self.env = env

    def request(self, method, key, data=None):
        access_key, secret = read_credentials(self.env)
        url = urllib.parse.urlsplit(self.endpoint)
        path = urllib.parse.quote(f'{url.path}/{self.bucket}/{key}')
        payload_hash = sha256(data or b'')
        now = datetime.now(timezone.utc)
        headers = {'x-amz-date': now.strftime('%Y%m%dT%H%M%SZ'), 'x-amz-content-sha256': payload_hash,
                   'Authorization': sign(method, url.netloc, path, '', {}, payload_hash, access_key, secret, now)}
        request = urllib.request.Request(f'{url.scheme}://{url.netloc}{path}', data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            raise SeedStoreError(f'R2 {method} {key} failed: HTTP {error.code}') from None
        except urllib.error.URLError as error:
            raise SeedStoreError(f'R2 {method} {key} failed: {error.reason}') from None
        except (OSError, http.client.HTTPException) as error:
            raise SeedStoreError(f'R2 {method} {key} failed: {type(error).__name__}') from None

    def get(self, key):
        return self.request('GET', key)

    def put(self, key, data):
        self.request('PUT', key, data)


def decompress_verified(data, expected):
    try:
        content = gzip.decompress(data)
    except (OSError, EOFError) as error:
        raise SeedStoreError(f'downloaded seed is not valid gzip: {error}') from None
    if sha256(content) != expected['sha256'] or len(content) != expected['size']:
        raise SeedStoreError(f'downloaded seed does not match {expected["sha256"]}')
    return content


def read_manifest(root):
    manifest = read_json(root / MANIFEST)
    for names in (('llvm', 'sha256'), ('llvm', 'size'), ('llvm', 'object'), ('runtime', 'sha256')):
        field(manifest, *names, source=MANIFEST)
    return manifest


def check_runtime(root, manifest):
    runtime = root / RUNTIME
    if not runtime.is_file() or sha256(runtime.read_bytes()) != manifest['runtime']['sha256']:
        raise SeedStoreError(f'{RUNTIME} does not match {MANIFEST}; the seed pair must change together')


def local_matches(path, expected):
    return path.is_file() and path.stat().st_size == expected['size'] and sha256(path.read_bytes()) == expected['sha256']


def verify(root):
    manifest = read_manifest(root)
    check_runtime(root, manifest)
    if not local_matches(root / SEED, manifest['llvm']):
        raise SeedStoreError(f'{SEED} is missing or does not match {MANIFEST}; run seed_store.py fetch')


def fetch(root, env):
    manifest = read_manifest(root)
    check_runtime(root, manifest)
    seed = root / SEED
    expected = manifest['llvm']
    if local_matches(seed, expected):
        return False
    content = decompress_verified(Store(root, env).get(expected['object']), expected)
    write_atomic(seed, content)
    return True


def publish(root, env):
    seed, runtime = root / SEED, root / RUNTIME
    for path in (seed, runtime):
        if not path.is_file():
            raise SeedStoreError(f'missing {path}')
    content = seed.read_bytes()
    digest = sha256(content)
    expected = {'sha256': digest, 'size': len(content), 'object': f'seeds/{digest}.ll.gz'}
    store = Store(root, env)
    store.put(expected['object'], gzip.compress(content, compresslevel=9, mtime=0))
    decompress_verified(store.get(expected['object']), expected)
    manifest = {'version': 1, 'llvm': expected, 'runtime': {'sha256': sha256(runtime.read_bytes())}}
    write_atomic(root / MANIFEST, (json.dumps(manifest, indent=2) + '\n').encode())
    return expected


def main(argv):
    commands = {'fetch', 'publish', 'verify', 'credentials'}
    if len(argv) != 2 or argv[1] not in commands:
        print(f'usage: {Path(argv[0]).name} fetch|publish|verify|credentials', file=sys.stderr)
        return 2
    root = Path(__file__).resolve().parents[2]
    try:
        if argv[1] == 'fetch':
            print('seed: downloaded and verified' if fetch(root, os.environ) else 'seed: local copy matches manifest')
        elif argv[1] == 'publish':
            pinned = publish(root, os.environ)
            print(f'seed: published {pinned["object"]} ({pinned["size"]} bytes)')
        elif argv[1] == 'credentials':
            read_credentials(os.environ)
            print('seed: R2 credentials are readable')
        else:
            verify(root)
            print('seed: local copy matches manifest')
    except SeedStoreError as error:
        print(f'seed_store: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
