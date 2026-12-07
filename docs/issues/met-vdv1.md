---
id: met-vdv1
status: closed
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

## Work order

1. Design the complete correction before changing compiler code. Trace declaration
   admission and native symbol validation for ordinary Plew functions,
   `extern(c)`, `extern(plewIntrinsic)`, and `expose fn`. Determine which stage
   owns each collision decision, what identity and signature it compares, and
   what the Check, AOT, and ORC paths consume. Use the scratch experiment as
   reproduction evidence only. The existing guard must be resolved as part of
   the responsibility change.
2. Compare the proposed rules with Spec 15 and the name-lookup and ABI design
   chapters. Check whether the current text fully determines the permitted
   declaration pairs, the scope of native name conflicts, and the checking
   stage. Record which documents need updates and why. Resolve any open
   language-level decision before implementation. Update the normative spec
   and design chapters where needed before changing compiler code.
3. Establish regression tests against the agreed contracts, then implement
   the source and ABI decisions at their owning boundaries. Verify the same
   source contract through Check, linked AOT, and ORC, and obtain independent
   review of the contracts, implementation, and evidence.

## Adopted contract and implementation entry

[Spec 15](../../../spec/spec/04-execution/15-modules.md#externc-関数の同名宣言)
sets one declaration per C function name within each owning module, even for
unused declarations and across extern blocks. Distinguishable ordinary Plew
functions and C imports share ordinary overload admission. Distinct source
scopes can each declare the same C name. Check, Build, and Run apply the same
rule as part of admitting a module's declarations. The compiler need only
reconcile native references and definitions that it materializes together.
The existing rules for `expose` definitions continue to apply. See the
[decision record](../../../spec/decisions/extern-declaration-collisions.md).

[Executed probes](../../../evidence/rejection-domains/diagnostic-domain-implementation/external-symbol-contract-probes.json)
show that the current compiler accepts cross-module `I32`/`I64` imports in
Check and rejects the conflict only during AOT emission when both are used.
It accepts `I32`/`U32` in Check and AOT on the tested target. Matching imports
and a matching import/`expose` pair pass in all three demanded modes tested.
The implementation currently detects some conflicts in a per-LLVM-module
cache populated by calls, and separately checks `expose` during registration
and emission. These results do not define the accepted source contract.

Make the owning-module declaration check consume the resolved import kind and
name. Use ordinary callable admission for mixed pairs, and use the resolved
physical signature at native emission. Verify the intrinsic identity and the
existing expose and ABI checks where this change touches their paths. Optional
signature comparison across module declarations belongs to a future linter.

## Completion

- Verify same-module C duplicates with equal and different signatures, including
  unused declarations. Verify distinguishable mixed calls in both declaration
  orders, true source overlap, and separate module scopes with incompatible
  but unused C declarations. Preserve native symbol and ABI consistency for
  references emitted together, intrinsic identity, exposed-name collisions,
  target decoration, and Raw/Source authority.
- Keep this work scoped to declaration and symbol collision rules. New ABI
  syntax, symbol aliases, and broader interop facilities are outside this task.

## Closure evidence

Resolved at compiler `ed93b3166` against spec `a4b63a9`.
[Verification](../../../evidence/rejection-domains/diagnostic-domain-implementation/module-c-import-admission-verification.json)
records 24 mode comparisons, matching linked AOT/ORC output and physical
callee identity, plus the passing registered native `call-inference` profile.
The independent review confirmed cross-module controls, integer extension
attribute conflicts, the Raw/Source boundary, and the existing candidate scan.
The parent tracks the aggregate self-host and test gates.

