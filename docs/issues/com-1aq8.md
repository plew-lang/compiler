---
id: com-1aq8
status: open
deps: [com-0549]
links: []
created: 2026-12-16T15:58:40Z
type: task
priority: 1
assignee: Koji Murata
parent: com-604k
tags: [tooling, verification]
---
# Add CI checks as the last task before main integration


## Problem

No repository of the project has CI. Every gate runs on the development
machine through `./validate`, and the integration criteria
(`agents/development-workflow.md`, "mainへの統合とseedの昇格") are kept by
whoever integrates. A check that no development profile runs is therefore run
by nobody: the distribution build broke on 2026-11-10 and stayed broken for
five weeks ([com-0549](com-0549.md)). The branch has been away from `main` for
a long time, so the integration is the point where an unattended check pays.

Decided (user, 2026-12-17): CI is added, as the last task before the
integration into `main`. The distribution build stays out of the normal
development flow; its build and relocation check run in CI.

## Guarantee and Scope

A change cannot reach `main` of the compiler repository without the CI checks
passing, and the checks run without a person starting them. At least the
distribution build and `tests/tooling/test-distribution.py` run there, through
the profile entry com-0549 provides. That build is also the warning check of
the native sources the development build does not compile (`native/tool.cpp`,
`native/llvm_object_main.cpp`); the three it does compile are held by the
development build itself. The development flow (`./validate` on the
development machine) is unchanged and gains no step.

Decision owner: the verification design (`docs/design/verification.md`) and
the integration criteria of the meta workflow. Path: push or pull request ->
CI job -> profile entry -> result required for `main`.

## Questions to settle with the user at the start

1. Which checks run in CI besides the distribution build: the normal, generated
   and dependency suites, ASan/LSan, the bootstrap fixed point. The normal
   suite takes about 85 minutes on the 8-CPU development machine; the formal
   self-host median depends on that machine and is not a CI candidate without
   a decision.
2. The runner. The distribution recipe targets macOS 26/arm64 with static LLVM
   20.1.1 archives and a static zstd; the development build uses dynamic
   LLVM 22. Hosted runners or a self-hosted runner on the development machine,
   and how the LLVM archives reach the runner (built there, cached, or stored).
3. Credentials and inputs: the seed is fetched from R2
   (`scripts/support/seed_store.py`), and Syntax is a git dependency; what the
   runner may hold.
4. Triggers and enforcement: pull requests to `main`, pushes to `main`, a
   schedule; whether the result is a required status of `main`.
5. Whether the meta and spec repositories get checks of their own (link and
   reference consistency) or only the compiler.

## Excluded

Changing what the suites assert; publishing the distribution; replacing
`./validate` as the development entry.

## Completion

The answers to the questions are recorded in the verification design and
reviewed; the workflow is in the repository and has run green on the
integration candidate; a control shows that a failing check blocks the
integration; the integration criteria and `scripts/build/README.md` name the
CI checks; independent review. Then the integration into `main` proceeds.
