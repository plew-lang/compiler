---
id: com-q71d
status: open
deps: [com-kq6m]
links: []
created: 2026-12-17T17:00:04Z
type: bug
priority: 1
assignee: Koji Murata
tags: [frontend, ownership, traits]
---
# Discharge trait Self and associated-type capability ranges at conformance and binding admission

## Problem

[spec/08](../../../spec/spec/02-type-system/08-traits.md) gives an unmarked
trait a copyable-only Self and an unmarked associated type a copyable-only
range. The compiler accepts a unique type in both positions, and the program
then fails with an internal error where a body copies the value. Review probes
of [com-kq6m](com-kq6m.md)'s design at compiler `b51b28f19`:

- `impl M as Maker { type Item = File ... }` for `trait Maker { type Item ... }`,
  then a generic body `[m.make()]`: `internal error: ... unique value cannot be
  copied`; the binding alone is accepted.
- `impl File as Pairable` for an unmarked `trait Pairable` whose provided
  method forms `[self]`: internal error.

Same root as com-kq6m: a capability range is not discharged where the type is
formed.

## Guarantee and Scope

A conformance whose subject is outside the trait's Self range, and an
associated binding whose type is outside the associated type's range, are
refused at the conformance or binding, as Source for written declarations
under the owned admission, reading the ranges com-kq6m's design publishes.

## Excluded

Capability markers (`unique trait`, `allowunique type`: met-b2la); existential
injection of a unique Self into `any P` (com-vp0o); bodies that form arrays or
records (com-kq6m).

## Completion

RED with reject fixtures for both positions and their transitive body uses;
implement at conformance and associated-binding admission; normal suite and
independent review.

