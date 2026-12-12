---
id: com-3wqm
status: in_progress
deps: []
links: []
created: 2026-12-12T18:29:25Z
type: task
priority: 1
assignee: Koji Murata
tags: [tooling, verification]
---
# Store the bootstrap LLVM seed in R2 by content hash

## Contract

The bootstrap LLVM seed (`bootstrap/plewc.seed.ll`) leaves Git: its gzip-compressed bytes live in the private R2 bucket `plew` under `seeds/<sha256 of the uncompressed .ll>.ll.gz`, and the tracked manifest `bootstrap/seed.json` pins the hash, size and object key. `plewc.seed.runtime.c` stays tracked and is pinned by the same manifest. Bootstrap fetches and verifies the seed before use; reseed publishes and read-back-verifies before rewriting the manifest. Motivation: the current source compiles to 98.5 MB of LLVM, at GitHub's 100 MB per-file limit, and seed history dominates the repository size.

Access uses R2's S3-compatible API, signed with AWS Signature Version 4, using an R2 API token with Object Read & Write on the bucket. Its Access Key ID and Secret Access Key are read only from `$PLEW_DEV_CONFIG/r2-credentials` (default `~/.config/plew-dev/r2-credentials`, two lines, no group/other permission bits on POSIX) at the moment of a network call; they never enter environment records, logs or validation evidence. Python standard library only. The [decision record](../design/decisions/seed-storage.md) keeps the rationale and why the REST API was not used.

## Scenarios

- Local seed matching the manifest: no network, no credential read.
- Missing or mismatched local seed (including same-size corruption): download, decompress, verify, atomic replace; hash mismatch or HTTP failure leaves the local file untouched and fails.
- Missing, malformed or group/other-accessible credentials file: clear failure without contacting the server.
- Publish: upload, read back and verify; manifest is rewritten only after verification; upload failure leaves the manifest unchanged.
- Manifest/runtime.c disagreement fails before bootstrap uses the seed.
- Reseed checks credentials before the self-compile; a failed publish leaves the manifest unchanged and prints how to retry or discard.
- validate bootstrap/reseed record the manifest and the verified seed as inputs; reseed treats the manifest as a declared artifact. A compiler revision without a manifest (before this change) is bootstrapped from its tracked seed without fetching.

## Excluded

Rewriting Git history, storing other artifacts (carriers, recovery store), bucket lock/retention policy, and non-POSIX permission checks beyond skipping the mode test.

## Completion

Fake-server unit tests for the scenarios above and the updated validate tests pass; the current seed is published and untracked; `./validate bootstrap` reaches the fixed point from a fetched seed in a clean worktree at the committed revision; docs and a decision record are synchronized; independent review.

