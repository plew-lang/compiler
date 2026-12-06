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

## Contract decisions before implementation

The independent contract review confirms that ordinary Plew names already
follow shared overload admission, including distinguishable calls to an
`extern(c)` and an ordinary function. The ABI chapter requires collision
checking for resolved external names in the selected artifact. Two `expose`
definitions of the same external name are prohibited by Spec 15. Full static
checking in Check and Build includes unused declarations once the collision
rule is part of declaration admission.

[Executed probes](../../../evidence/rejection-domains/diagnostic-domain-implementation/external-symbol-contract-probes.json)
show that the current compiler accepts cross-module `I32`/`I64` imports in
Check and rejects the conflict only during AOT emission when both are used.
It accepts `I32`/`U32` in Check and AOT on the tested target. Matching imports
and a matching import/`expose` pair pass in all three demanded modes tested.
The implementation currently detects some conflicts in a per-LLVM-module
cache populated by calls, and separately checks `expose` during registration
and emission. These results do not define the accepted source contract.

Confirm the external declaration compatibility rule and the Run admission
set before editing the canonical documents. Recommended contract: within the
selected artifact, allow matching `extern(c)` declarations in different Plew
scopes and allow one compatible `expose` definition to satisfy them. Compare
normalized C declaration types, preserving signedness, passing modes and
target ABI attributes. Reject conflicts when the relevant declarations are
admitted, including unused functions in already discovered modules. Check and
Build cover the entire selected target. Run checks the declarations of the
modules it admits while continuing to demand-check function bodies. Require
one target/session-level authority and have emitters consume its approved
symbol and signature. Rust's [foreign-declaration lint](https://doc.rust-lang.org/rustc/lints/listing/warn-by-default.html#clashing-extern-declarations)
provides a precedent for checking unused incompatible declarations in the same
compilation unit, with a warning in Rust.

## Completion

- Preserve valid mixed-family selection, private and exported scopes, true
  source overlap, two incompatible declarations of an external symbol,
  intrinsic identity, exposed external name collisions, target decoration,
  and Raw/Source authority. Check overlapping and distinguishable call forms
  and verify the native identity used by successful calls.
- Keep this work scoped to declaration and symbol collision rules. New ABI
  syntax, symbol aliases, and broader interop facilities are outside this task.

