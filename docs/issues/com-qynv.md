---
id: com-qynv
status: open
deps: [com-604k]
links: [com-3wqm]
created: 2026-12-12T19:16:52Z
type: task
priority: 3
assignee: Koji Murata
tags: [tooling, verification]
---
# Remove seed and compiler binaries from Git history

## Problem

About 95% of the compiler pack (858 MiB on 2026-12-13) is seed LLVM and compiler
binaries: `plewc.seed.ll` and `plewc` at the old root layout, `compiler`,
`bin/plewc` and `bootstrap/plewc.seed.ll`. Since [com-3wqm](com-3wqm.md) the seed
lives in R2 and `bin/plewc` is untracked, so history no longer grows; the old
blobs remain in every clone.

## Start Condition

Do not start before all of these hold; check them when main integration
([com-604k](com-604k.md)) closes and after each later reseed:

- Main integration is complete and main is the only branch with unmerged work.
- At least two reseeds after integration went through R2 (`git log -- bootstrap/seed.json`)
  and later clean-clone bootstraps fetched them without trouble.
- No session, worktree or measurement uses an old commit as live input.

If R2 storage is abandoned or the repository size stops mattering, close this
issue with the reason instead of leaving it open.

## Contract

- Rewrite compiler history so no commit contains the seed `.ll` or compiler
  binaries; keep every other path and the commit structure.
- Preserve the original full history (a Git bundle in R2 or an archived private
  repository) and record where it is, so old hashes and pre-R2 bootstraps stay reachable.
- Rewrite commit references in meta and compiler (issues, evidence, worklog,
  tags) through the rewrite's old-to-new commit map; references to removed-only
  commits point to the archive.
- Check whether meta needs the same treatment; spec and syntax are out of scope.

## Excluded

Making historical commits bootstrappable from R2 (uploading every old seed and
replacing blobs with manifests); the archive covers old revisions.

## Completion

Pack size measured before and after; the archive restores the original history;
no tracked document references a pre-rewrite hash outside the archive note;
`./validate bootstrap` and the normal gates pass on a fresh clone; force push
done with all local clones and worktrees recreated; independent review.

