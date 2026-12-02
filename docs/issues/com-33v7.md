---
id: com-33v7
status: closed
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

## Implementation checkpoint

The direct free-call and method result producers now use the same admitted
signature reader and selected proof payload. Source checking authenticates
the written call and selected caller scope. The final plan replays stored
projection evidence. The language contract for split and combined predicates
is explicit in spec revision `7f79752`.

The pre-fix formal compiler rejected the unannotated result, correct
annotation, associated method, and conditional impl with a receiver-owned
binder. The combined premise passed. The development candidate passes both
premise orders, combined syntax, a `+` bound, the associated method,
conditional impl, a symbolic result, and a projection-free control. It
rejects the wrong expected type and missing conformance. The 25-case
check/AOT/JIT matrix (75 mode results) also preserves nearby free/static/
provided cases. The dependent receiver replay control passes check.
The symbolic-argument and argument-binder controls still report “method
signature has a foreign selected receiver” on both compilers; [com-3jtd](com-3jtd.md)
tracks those existing failures.

Independent review confirmed saved evidence through the final consumer.
One structural requirement remains. The first result collector must receive
and reuse the exact admitted dependent receiver's impl-clause receipts and
normalizations. The current candidate passes only the selected substitution
and can query an impl-owned clause again. The contextual reader already
seeds its collector from `InherentReceiverMatch` and provides a reference
for the proof handoff. Avoid a new receiver lookup and preserve the original
selected proof path. Formal fixed point and performance remain pending.

A separate defect was verified before method result publication. A projected
parameter can reject during Direct method matching even if the return is
plain I64. [com-3ll9](com-3ll9.md) holds the reproducer and repair boundary.

## Verified result boundary

Revision `d9c01b62` transports the exact admitted receiver match from
method-environment construction into the initial result reader. The
collector seeds inherited clauses and normalization equations from that
match. Shared seeding deduplicates exact clause receipts and preserves
the previously recorded facts. Independent review confirmed both cached
and fresh match handoff, Source ownership and final plan replay. Ordinary
structural receiver matching does not issue a dependent match receipt.
Its wider receiver admission contract remains with [com-3jtd](com-3jtd.md).

Formal run `20261202T064627-self-host-2cd4fc` reached generation 3 with
unchanged inputs and an 8.195785 s median, within the 8.5 s gate. The
formal candidate passes 18 acceptance and eight refusal fixtures in all
three modes (78 results), including the dependent receiver replay. Both
original recursive provided controls also pass check, native emission and
JIT. The self-call and selection fixtures have the identical foreign receiver
rejection on `39c6ba0b` and this revision. The symbolic-argument and
argument-binder failures are already tracked with the same receiver
admission work. This closes the result receipt handoff. The separate
projected parameter work is [com-3ll9](com-3ll9.md).
