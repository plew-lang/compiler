---
id: com-33v7
status: open
deps: []
links: []
created: 2026-12-02T03:21:41Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, generics, verification]
---
# Retain selected evidence for fully inferred direct method results


## Contract and scope

The first result of a selected direct method uses its admitted signature and
exact caller evidence under the fixed receiver/impl/Self and method arguments.
A supplied expected result checks that result once every binder is fixed.
See [type and evidence ownership](../design/types-and-evidence.md#5-conformance-evidence)
and [body checking](../design/body-checking.md). This covers the fully inferred
direct method result producer. The separate free-call repair is
[com-a3xs](com-a3xs.md). Keep static requirement and provided operations as
controls. Exclude new inference rules and the nested context task met-fp1z.

## Reproduction and likely owner

Both formal `d72fa6b4` and `39c6ba0b` reject this valid program in check
at the use of `result` as I64. The latter also rejects AOT emission and JIT.
Reversing only the two caller premises passes check and emission and prints
`55` in JIT. This defect predates the free-call repair.

```plew
use @Std/Io only { print }

trait Output {
    type Item
    type Tag
    fn item() -> Self#Output.Item
}

struct Input {}
impl Input as Output {
    type Item = I64
    type Tag = Bool
    fn item() -> I64 { return 55I64 }
}

struct Reader {}
impl Reader {
    fn project[V](source: V) -> V#Output.Item where V: Output[Tag=Bool] {
        return source.item()
    }
}

fn consume(item: I64) {
    print(item)
}

fn forward[V](source: V) where V: Output[Tag=Bool], V: Output[Item=I64] {
    val reader = <Reader />
    val result = reader.project(source: source)
    consume(item: result)
}

fn main() {
    forward(source: <Input />)
}
```

The direct method result producer in
`recordParametricMethodCallWithOrigin` (`src/Codegen/Resolve/Record.pw`)
hands the selected method environment to the general
`selectedCallableSourceResult` reader. This can reopen ambient projection
closure without the selected clause evidence. The completed-substitution
shortcut in contextual completion leaves the initial published result intact.
Confirm the cause through the actual direct operation and distinguish it from
the separate StaticMethod/Provided result producer.

## Completion

- Show RED and GREEN for both premise orders, with an unannotated result and
  an explicit correct I64 expectation, a wrong expected type, and a missing
  where-clause proof. Keep a symbolic result and a projection-free method as
  controls. Include an associated/direct form if it reaches the same producer.
- Read the admitted result with the existing evidence mechanism, in the
  selected receiver and method environment, and preserve its proofs and
  normalization through the call operation, constraint plan, Mono and native
  execution. Share the callable-contract machinery where the two Direct
  producers make the same decision. Keep Source and Raw authentication and
  preserve receiver/impl evidence. Do not change lookup visibility or type
  inference, or add a second result authority.
- Verify check, native AOT and JIT, the parent recursive and provided
  comparisons, formal self-host/performance and independent review.
