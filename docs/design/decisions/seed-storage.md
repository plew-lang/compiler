# Bootstrap Seed Storage in R2

**Decision:** Adopted for the bootstrap toolchain ([com-3wqm](../../issues/com-3wqm.md)).
The [build guide](../../../scripts/build/README.md) owns the operating procedure.

## Choice

The textual LLVM seed `bootstrap/plewc.seed.ll` is not tracked by Git. Its
gzip-compressed bytes live in the private Cloudflare R2 bucket `plew` under
`seeds/<SHA-256 of the uncompressed .ll>.ll.gz`. The tracked manifest
`bootstrap/seed.json` pins that hash, the byte size, the object key and the
SHA-256 of the tracked runtime seed `bootstrap/plewc.seed.runtime.c`;
`bootstrap/seed-store.json` names the account and bucket. `scripts/support/seed_store.py`
fetches and verifies the pinned object before bootstrap and publishes a new
seed with read-back verification before it rewrites the manifest. A local seed
that already matches the manifest needs neither network nor credentials.

Reproducibility is unchanged: the manifest hash identifies the exact seed bytes,
and the bootstrap fixed point compares against those bytes as before. Commits
from before the move keep the seed in their own tree; `./validate` skips the
fetch for a compiler revision without `bootstrap/seed.json`.

## Reasons

- The current source compiles to about 98.5 MB of LLVM, at GitHub's 100 MB
  per-file limit, and seed and binary history dominate repository size.
- Git LFS is costly for this private repository. R2 storage is cheap, egress is
  free, and a compressed seed is about 10 MB.
- Content addressing makes uploads idempotent and lets every consumer verify
  the bytes it received.

## Access and Credentials

Access uses R2's S3-compatible API with AWS Signature Version 4, implemented
with the Python standard library. Credentials come from an R2 API token with
Object Read & Write on the bucket: the Access Key ID and Secret Access Key, on
two lines of `~/.config/plew-dev/r2-credentials` (or `$PLEW_DEV_CONFIG`). On
POSIX the file must grant no group or other permission (for example mode 600). They are read immediately before a
request and never enter environment records, logs or validation evidence. The
directory is a development configuration, deliberately separate from the
product's `~/.plew` toolchain home, and outside the repository so agents and
worktrees do not read or copy it. One read-write token is used: a single
developer gains nothing from a separate read-only token, and fetches verify
every byte. Bucket lock can be added later if deletion protection is needed.

## Rejected Alternatives

- **Cloudflare REST object API with a Bearer token:** simpler to call, but object
  access needs Workers R2 Storage permission groups rather than R2 object
  tokens, its upload limit is 300 MB, and Cloudflare recommends the S3 API for
  most workloads.
- **GitHub Releases assets:** ties bootstrap to GitHub and its CLI
  authentication; R2 also hosts other large retained artifacts if needed.
- **Compressed seed kept in Git:** compressed blobs defeat Git delta
  compression, so frequent reseeds would grow history faster.
- **Rewriting history:** changes every commit ID cited by issues and evidence.
