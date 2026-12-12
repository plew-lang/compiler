#!/usr/bin/env python3
"""Content-addressed bootstrap seed storage against a local fake R2 S3 endpoint."""
from datetime import datetime, timezone
import gzip
import hashlib
import http.server
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/support'))
import seed_store

ACCESS_KEY = 'test-access-key-id'
SECRET = 'test-secret-access-key-0123456789'
ACCOUNT = '0' * 32
BUCKET = 'plew'


class FakeR2:
    """Records requests; serves and stores objects like R2's S3 path-style API."""

    def __init__(self):
        self.objects = {}
        self.requests = []
        self.fail_put = False
        self.corrupt_get = False
        self.same_length_get = False
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def key(self):
                prefix = f'/{BUCKET}/'
                return self.path[len(prefix):] if self.path.startswith(prefix) else None

            def authorized(self, body=b''):
                # The signature itself is checked against the published AWS vector below.
                authorization = self.headers.get('Authorization', '')
                return (authorization.startswith(f'AWS4-HMAC-SHA256 Credential={ACCESS_KEY}/')
                        and 'Signature=' in authorization
                        and self.headers.get('x-amz-content-sha256') == hashlib.sha256(body).hexdigest())

            def reply(self, status, body, kind='application/json'):
                self.send_response(status)
                self.send_header('Content-Type', kind)
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                fake.requests.append(('GET', self.path))
                key = self.key()
                if not self.authorized():
                    return self.reply(403, b'<Error/>', 'application/xml')
                if key not in fake.objects:
                    return self.reply(404, b'<Error/>', 'application/xml')
                data = fake.objects[key]
                if fake.corrupt_get:
                    data = gzip.compress(b'not the seed\n')
                if fake.same_length_get:
                    original = gzip.decompress(data)
                    data = gzip.compress(bytes([original[0] ^ 1]) + original[1:])
                self.reply(200, data, 'application/octet-stream')

            def do_PUT(self):
                fake.requests.append(('PUT', self.path))
                body = self.rfile.read(int(self.headers['Content-Length']))
                if not self.authorized(body):
                    return self.reply(403, b'<Error/>', 'application/xml')
                if fake.fail_put:
                    return self.reply(500, b'<Error/>', 'application/xml')
                fake.objects[self.key()] = body
                self.reply(200, b'')

        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.endpoint = f'http://127.0.0.1:{self.server.server_address[1]}'

    def close(self):
        self.server.shutdown()
        self.server.server_close()


class SeedStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.root = base / 'compiler'
        (self.root / 'bootstrap').mkdir(parents=True)
        self.config = base / 'config'
        self.config.mkdir()
        self.token = self.config / 'r2-credentials'
        self.token.write_text(f'{ACCESS_KEY}\n{SECRET}\n')
        self.token.chmod(0o600)
        self.env = {'PLEW_DEV_CONFIG': str(self.config)}
        self.fake = FakeR2()
        (self.root / 'bootstrap/seed-store.json').write_text(json.dumps(
            {'endpoint': self.fake.endpoint, 'account_id': ACCOUNT, 'bucket': BUCKET}))
        self.seed = self.root / 'bootstrap/plewc.seed.ll'
        self.runtime = self.root / 'bootstrap/plewc.seed.runtime.c'
        self.manifest = self.root / 'bootstrap/seed.json'

    def tearDown(self):
        self.fake.close()
        self.temp.cleanup()

    def write_seed(self, text='define i32 @main() {\n  ret i32 0\n}\n', runtime='int rt;\n'):
        self.seed.write_text(text)
        self.runtime.write_text(runtime)

    def publish(self):
        seed_store.publish(self.root, self.env)

    def test_publish_uploads_compressed_content_address_then_writes_manifest(self):
        self.write_seed()
        self.publish()
        data = self.seed.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        key = f'seeds/{digest}.ll.gz'
        self.assertEqual(gzip.decompress(self.fake.objects[key]), data)
        manifest = json.loads(self.manifest.read_text())
        self.assertEqual(manifest['llvm'], {'sha256': digest, 'size': len(data), 'object': key})
        self.assertEqual(manifest['runtime']['sha256'], hashlib.sha256(self.runtime.read_bytes()).hexdigest())
        self.assertEqual([m for m, _ in self.fake.requests], ['PUT', 'GET'])

    def test_failed_upload_leaves_manifest_unchanged(self):
        self.write_seed()
        self.publish()
        before = self.manifest.read_text()
        self.write_seed(text='; changed\n')
        self.fake.fail_put = True
        with self.assertRaises(seed_store.SeedStoreError):
            self.publish()
        self.assertEqual(self.manifest.read_text(), before)

    def test_corrupt_read_back_leaves_manifest_unchanged(self):
        self.write_seed()
        self.publish()
        before = self.manifest.read_text()
        self.write_seed(text='; changed again\n')
        self.fake.corrupt_get = True
        with self.assertRaises(seed_store.SeedStoreError):
            self.publish()
        self.assertEqual(self.manifest.read_text(), before)

    def test_matching_local_seed_needs_no_network_or_token(self):
        self.write_seed()
        self.publish()
        self.fake.requests.clear()
        self.token.unlink()
        seed_store.fetch(self.root, self.env)
        seed_store.verify(self.root)
        self.assertEqual(self.fake.requests, [])

    def test_missing_seed_is_downloaded_and_verified(self):
        self.write_seed()
        self.publish()
        expected = self.seed.read_bytes()
        self.seed.unlink()
        seed_store.fetch(self.root, self.env)
        self.assertEqual(self.seed.read_bytes(), expected)
        seed_store.verify(self.root)

    def test_mismatched_seed_is_replaced(self):
        self.write_seed()
        self.publish()
        expected = self.seed.read_bytes()
        self.seed.write_text('; stale\n')
        seed_store.fetch(self.root, self.env)
        self.assertEqual(self.seed.read_bytes(), expected)

    def test_corrupt_download_fails_and_keeps_local_file(self):
        self.write_seed()
        self.publish()
        self.seed.write_text('; stale\n')
        self.fake.corrupt_get = True
        with self.assertRaises(seed_store.SeedStoreError):
            seed_store.fetch(self.root, self.env)
        self.assertEqual(self.seed.read_text(), '; stale\n')
        self.assertEqual(sorted(p.name for p in self.seed.parent.iterdir()),
                         ['plewc.seed.ll', 'plewc.seed.runtime.c', 'seed-store.json', 'seed.json'])

    def test_missing_or_permissive_token_fails_without_contacting_server(self):
        self.write_seed()
        self.publish()
        self.seed.unlink()
        self.fake.requests.clear()
        self.token.chmod(0o644)
        with self.assertRaisesRegex(seed_store.SeedStoreError, 'permission'):
            seed_store.fetch(self.root, self.env)
        self.token.unlink()
        with self.assertRaisesRegex(seed_store.SeedStoreError, 'r2-credentials'):
            seed_store.fetch(self.root, self.env)
        self.assertEqual(self.fake.requests, [])

    def test_runtime_mismatch_fails_before_network(self):
        self.write_seed()
        self.publish()
        self.seed.unlink()
        self.runtime.write_text('int changed;\n')
        self.fake.requests.clear()
        with self.assertRaisesRegex(seed_store.SeedStoreError, 'runtime'):
            seed_store.fetch(self.root, self.env)
        with self.assertRaises(seed_store.SeedStoreError):
            seed_store.verify(self.root)
        self.assertEqual(self.fake.requests, [])

    def same_length_stale(self):
        data = self.seed.read_bytes()
        return bytes([data[0] ^ 1]) + data[1:]

    def test_same_length_corrupt_download_fails(self):
        self.write_seed()
        self.publish()
        self.seed.unlink()
        self.fake.same_length_get = True
        with self.assertRaises(seed_store.SeedStoreError):
            seed_store.fetch(self.root, self.env)
        self.assertFalse(self.seed.exists())

    def test_same_length_corrupt_read_back_leaves_manifest_unchanged(self):
        self.write_seed()
        self.publish()
        before = self.manifest.read_text()
        self.seed.write_bytes(self.same_length_stale())
        self.fake.same_length_get = True
        with self.assertRaises(seed_store.SeedStoreError):
            self.publish()
        self.assertEqual(self.manifest.read_text(), before)

    def test_same_length_stale_local_seed_is_replaced_and_rejected_by_verify(self):
        self.write_seed()
        self.publish()
        expected = self.seed.read_bytes()
        self.seed.write_bytes(self.same_length_stale())
        with self.assertRaises(seed_store.SeedStoreError):
            seed_store.verify(self.root)
        seed_store.fetch(self.root, self.env)
        self.assertEqual(self.seed.read_bytes(), expected)

    def test_fetched_seed_and_manifest_are_world_readable(self):
        self.write_seed()
        self.publish()
        self.seed.unlink()
        seed_store.fetch(self.root, self.env)
        self.assertEqual(self.seed.stat().st_mode & 0o777, 0o644)
        self.assertEqual(self.manifest.stat().st_mode & 0o777, 0o644)

    def test_malformed_manifest_is_a_seed_store_error(self):
        self.write_seed()
        self.manifest.write_text('{"llvm": {}}')
        with self.assertRaisesRegex(seed_store.SeedStoreError, 'llvm.sha256'):
            seed_store.verify(self.root)

    def test_verify_rejects_missing_or_stale_seed(self):
        self.write_seed()
        self.publish()
        self.seed.write_text('; stale\n')
        with self.assertRaises(seed_store.SeedStoreError):
            seed_store.verify(self.root)
        self.seed.unlink()
        with self.assertRaises(seed_store.SeedStoreError):
            seed_store.verify(self.root)

    def test_errors_never_contain_credentials(self):
        self.write_seed()
        self.publish()
        self.seed.unlink()
        self.token.write_text('wrong-access-key\nwrong-secret\n')
        with self.assertRaises(seed_store.SeedStoreError) as caught:
            seed_store.fetch(self.root, self.env)
        self.assertNotIn('wrong-access-key', str(caught.exception))
        self.assertNotIn('wrong-secret', str(caught.exception))
        self.assertIn('403', str(caught.exception))

    def test_malformed_credentials_fail_without_contacting_server(self):
        self.write_seed()
        self.publish()
        self.seed.unlink()
        self.fake.requests.clear()
        self.token.write_text('only-one-line\n')
        with self.assertRaisesRegex(seed_store.SeedStoreError, 'two lines'):
            seed_store.fetch(self.root, self.env)
        self.assertEqual(self.fake.requests, [])


class SignatureTests(unittest.TestCase):
    def test_published_aws_get_object_example(self):
        # AWS Signature Version 4 documentation, "GET Object" example.
        empty = hashlib.sha256(b'').hexdigest()
        authorization = seed_store.sign(
            'GET', 'examplebucket.s3.amazonaws.com', '/test.txt', '', {'Range': 'bytes=0-9'}, empty,
            'AKIAIOSFODNN7EXAMPLE', 'wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY',
            datetime(2013, 5, 24, tzinfo=timezone.utc), region='us-east-1')
        self.assertEqual(authorization,
            'AWS4-HMAC-SHA256 Credential=AKIAIOSFODNN7EXAMPLE/20130524/us-east-1/s3/aws4_request, '
            'SignedHeaders=host;range;x-amz-content-sha256;x-amz-date, '
            'Signature=f0e8bdb87c964420e857bd35b5d6ed310bd44f0170aba48dd91039c6036bdb41')


if __name__ == '__main__':
    unittest.main()
