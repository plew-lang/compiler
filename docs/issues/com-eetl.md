---
id: com-eetl
status: open
deps: [com-n8s6]
links: []
created: 2026-12-21T03:46:27Z
type: task
priority: 1
assignee: Koji Murata
parent: met-ia09
tags: [generics, frontend, design]
---
# Define source-side conformance checks and view formation under per-term coherence


## Problem

The spec change in [com-n8s6](com-n8s6.md) moves conformance conflicts from
use sites to declarations and fixes each type term's conformance by the
term. The design still describes the old model, and no design task owns the
source side ([com-uyag](com-uyag.md) owns only the instantiation contract):

- types-and-evidence section 5 (source path admission, view-dependent
  queries, "another subject path may compete" for a hidden existential Self)
  and frontend-handoffs section 5 (multiple paths, saved proofs carrying a
  source-view set and explicit path selector) assume use-site path
  resolution.
- name-lookup section 5 (members, views and generic requirements) has no
  extension override rule and no rule that generic bodies cannot form view
  sets.
- generics.md has no inference rule for a `T#E` parameter.

## Deliverables

1. Declaration-time path checking (decisions 1-2): the owner and stage of
   the check (type owner module for bare paths, the extension bundle for its
   own paths, after all bare edges and bundles are registered like the cycle
   check), its inputs, the conservative overlap rule for conditional and
   generic impls, and the diagnostics. Which existing use-site path
   resolution and selector machinery is removed.
2. Conformance of a view-carrying term (decisions 3-4): resolution through at
   most one extension override, collision detection at every view-set
   formation site, and how saved source proofs record it (what the
   source-view set and selector still mean).
3. View formation in generic bodies and `T#E` inference (decision 6), and the
   consequence for the per-view-set cycle check.
4. Synchronized text and links across types-and-evidence, frontend-handoffs,
   name-lookup, generics, diagnostics and architecture; remove contradicting
   text. Record the Swift comparison where a rule is borrowed.
5. Implementation owners: com-958x (1), com-rov3 (2), com-d0na (3), each
   linking the design section it implements.

## Excluded

Instantiation-time reads and projection substitution (com-uyag); abstract
edge projections in bodies (com-sc6a, contract in com-uyag); implementation.

## Completion

Design updated and cross-checked for stale text and links; independent
subagent review for fidelity to the adopted spec (com-n8s6), conflicts with
other design and consistency (one owner per fact), each finding
dispositioned here.

## Prerequisites

com-n8s6 closed (spec reviewed by a subagent and by the user).
com-uyag follows this task: both edit types-and-evidence section 5, and the
instantiation contract builds on the source-side rules.
