---
id: com-vbzz
status: open
deps: []
links: []
created: 2026-11-30T10:56:50Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, generics, verification]
---
# Match requirement witnesses written through the same inherited projection


## Contract and scope

Admit a trait requirement implementation when an authored projection resolves
to the same declaring trait, instance, and associated member on both sides.
A consistent alpha map must retain both the implementation's binder identities
and the prerequisite path for an inherited projection. Follow
[associated-member selection](../design/types-and-evidence.md#associated-member-selection)
and [signature and adapter obligations](../design/generics.md#6-signatures-adapters-and-returns).
This issue owns declaration-time witness selection. Call-site result inference
and transporting already selected proof/equations are owned by
[met-y2ec](met-y2ec.md).

## Reproduction

```plew
trait Source { type Item }
trait Parent[A] { type Output }
trait Child[A]: Parent[A] {}
trait Process {
    fn project[Value, Argument](value: Value, other: Argument, projected: Value#Child[Argument#Source.Item].Output) -> I64 where Argument: Source, Value: Child[Argument#Source.Item]
}

struct Processor {}
impl Processor as Process {
    fn project[Value, Argument](value: Value, other: Argument, projected: Value#Child[Argument#Source.Item].Output) -> I64 where Argument: Source, Value: Child[Argument#Source.Item] {
        return 42I64
    }
}

fn main() {}
```

The fixed carrier `599743c221ff` and the later scratch compiler
`d0b04b92b4d9` both refuse the implementation as an unwitnessed requirement.
Changing only the implementation parameter's selector from `Child` to
`Parent` resolves the same declaring member and passes check on both. There is
no call site in either input. Renaming the implementation's generic binder
does not remove the original Child-form failure.

## Completion

Trace the mismatch during declaration witness selection to its producer.
Reuse the shared admitted projection and signature comparison. Check same
written inherited and declaring forms, alpha-renamed binders, a genuinely
different declaring instance, and missing or unrelated evidence. Verify the
selected witness identity with native and JIT execution after the dependent
call path under met-y2ec is ready. Complete focused checks and independent
review before closing.
