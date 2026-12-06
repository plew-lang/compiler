---
id: met-vdv1
status: open
deps: []
links: []
created: 2026-12-06T13:41:48Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-g53w
tags: [frontend, diagnostics]
---
# Separate extern symbol identity from source callable overlap

## Contract and mismatch

[Spec 15, module name collisions](../../../spec/spec/04-execution/15-modules.md#同一スコープの名前衝突)
applies the same scope rules to extern declarations and allows distinguishable
free-callable forms. The [native external boundary](../design/representation-and-abi.md#native-external-boundaries)
separately checks the external symbol names actually published or declared.

On compiler `9d16680e9`, both Check and ORC reject the following at the
ordinary declaration as a duplicate. The same example with the ordinary
declaration renamed passes and prints 7 and 1:

```plew
use @Std/Io only { print }

extern(c) {
    fn abs(value~: I32) -> I32
}

fn abs(value: Bool) -> Bool { return value }

fn main() {
    print(abs(-7I32))
    print(abs(value: true))
}
```

The current branch in `checkFuncRegistrationForAdmission` rejects the pair by
spelling before shared callable overlap checks whenever either member is
extern. A scratch experiment that removed only the extra mixed-pair guard
passed Check, linked AOT, and ORC with matching output. The LLVM calls used
`@abs` and `@plew.body.gf6` respectively. The experiment also preserved rejection
of the four existing external duplicate fixtures in all three modes. It was
not applied to the compiler source. [Probe evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/mixed-extern-overload-probe.json).

## Completion after scope confirmation

- Confirm the contract for coexistence of a nonexposed Plew free function and
  an extern with distinguishable call forms. Apply the common declared
  identity/overlap rule at the source boundary and preserve genuinely
  duplicate native external names at their owning ABI boundary.
- Preserve valid mixed-family selection, private vs exported scopes, true
  source overlap, two incompatible declarations of an external symbol,
  intrinsic identity, exposed external name collisions, target decoration,
  and Raw/Source authority. Verify shared Check, linked AOT and ORC decisions.
- No new ABI syntax, symbol aliases, general interop expansion, or assumption
  that the scratch guard is the final implementation. Independently review
  the naming and diagnostic contracts.

