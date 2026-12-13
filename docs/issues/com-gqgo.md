---
id: com-gqgo
status: open
deps: [com-kq6m]
links: []
created: 2026-12-12T21:46:19Z
type: bug
priority: 2
assignee: Koji Murata
tags: [frontend, diagnostics, ownership]
---
# Refuse a unique value in an anonymous record at its written type


## Problem

[spec/03](../../../spec/spec/01-basics/03-values.md) makes forming an anonymous
record that holds a `unique` value, directly or transitively, a compile error.
The compiler refuses such programs only as a side effect: lowering synthesizes
a struct for the record, and the field-contagion check for declared structs
rejects that synthesized struct.

```plew
unique struct File { val fd: I64 }
fn f(x: move (a: File, b: I64)) {}
fn main() {}
```

At compiler `9d8e2446a` this reports `a.pw:1: a struct with a unique field
must be declared `unique``. The location is the file start, not the record
type. The message names a declaration the program does not contain and a
repair it cannot apply. The refusal has no written receipt, so it completes as
Unclassified. A record field annotation (`struct Holder { val pair: (a: File, b: I64) }`)
behaves the same. No reject fixture covers this rule.

Found by the independent review of the declaration refusal slice in
[com-yeua](com-yeua.md).

## Guarantee and Scope

A written anonymous record type whose fields hold a unique value is refused by
a producer that owns the record type use. The diagnostic names the record
rule, points at the written record type, and is Source through the owned
frontend admission under the same rule as the other declaration refusals:
caller-owned analysis and public rechecks stay Unclassified. Cover parameter,
result, field and local annotations and a transitively unique field.

The synthesized struct keeps failing closed in the field-contagion check when
it is reached without this producer.

## Excluded

Record values inferred without a written record type, generic capability
markers, and any change to which programs are accepted. If inferred record
values reach the same refusal, record their producer here before changing them.
Inferred records reach no refusal at all: [com-kq6m](com-kq6m.md) owns that.

## Completion

Inspect how record types are lowered and which type-use receipt the written
record carries. Establish RED with new reject fixtures and the internal
control in `declaration_refusal_failure_domain`, whose synthesized-record case
currently pins the Unclassified fallback. Repair the producer, replace that
pinned case with a control that still reaches a declaration without a written
receipt or record why none exists, run the normal suite, and obtain an
independent review.
