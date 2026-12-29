---
id: com-e9ys
status: open
deps: [com-n8s6]
links: []
created: 2026-12-28T23:59:13Z
type: bug
priority: 2
assignee: Koji Murata
parent: com-ujmx
tags: [frontend, generics]
---
# Give trait-subject extension bodies the conformances their own extension adds

## Problem

Spec 09 types `self` in an extension impl as the subject with that extension
applied (`Self#X` for a trait subject), so the body may use a conformance the
same extension adds. The compiler rejects it:

```plew
trait P {}
trait Q { fn q() -> I64 }
fn needQ[T](x: T) -> I64 where T: Q { return x.q() }
extension X {
    impl P as Q { fn q() -> I64 { return 1 } }
    impl P { fn m() -> I64 { return needQ(x: self) } }
}
```

Calling `a#X.m()` on a concrete `A: P` reports "type argument does not conform
to the trait required by `where`" at the `needQ(x: self)` call
(`plew run`, compiler 6bf9fbcd3, 2026-12-29).

## Scope

The body `self`/`Self` of extension impls with a trait subject, for the
conformances added by the same extension. Concrete and generic subjects were
not probed and are to be checked first. Extensions the caller applied stay
invisible to the body.

Whether `self` keeps carrying its own extension is under reconsideration in
[com-n8s6](com-n8s6.md) (options C to F). Settle that rule before
implementing.

## Completion

The example runs and prints 1 for `m`, or the final rule in spec 09 rejects it
with a diagnostic that names the rule; a fixture covers the chosen behavior.
