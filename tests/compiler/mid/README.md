# Parametric Mid diagnostics

Every harness in this directory is declared in
`tests/compiler/internal-harnesses.json`: how it is built, each invocation and
its exact expected result, or the checker script that owns its cases. The
normal profile builds and runs them through
`tests/compiler/test-internal-harnesses.py`. The paragraphs below state what
each test controls; the [test rule](../../README.md#adding-or-changing-a-test)
owns registration.

`PhysicalWritePathMain.pw` is a private same-module probe inside
`src/Mid/Verify.pw`; the leaf verifier stays unexposed. It fixes writable-path
behavior across projection/root/reference shapes, type-reader snapshot lifetime,
and the real Overwrite/Drop refusal codes. The finite results are linked from
`com-p2qh`.

`GuardedAppendPlan.pw` is a private probe inside `src/CheckedProgram.pw`. It
instantiates the
nested receiver fixture, opts in to guarded Access planning, and checks the
typed plan and its relationship to the ordinary access scope. Its negative
controls change the storage, field, evaluated key, intrinsic or control-flow
edge.

## Declaration-time global effects

`DeclarationAccess.pw` uses `analyzeFrontendDeclarations` before executable
finalization and runs the shared global-effect graph over source function, closure and global-initializer
bodies without requesting executable instances for unused declarations.
Its checker `test-declaration-access.py` generates the cases and runs each
through the built probe. The cases distinguish unused ordinary
and generic conflicts, transitive calls, nested/generic destruction, disjoint
globals, ownership returned beyond the borrow lifetime, nested closures and
global initialization. Creating a closure alone must not propagate its body effects. The probe also
checks that executable queues and finalized destruction contracts start empty
and remain empty, and that body identity/layout inventories remain unchanged.
Semantic body identities (including the global initializer) may already exist;
identity interning is not executable discovery.

The result retains unresolved call, value, storage and symbolic destruction
obligations. `clear` means no definite conflict in this analysis, not successful
whole-program checking. Obligation discharge remains required before this can supply a checked-program
token. Conflict identity refers to a result node, including synthetic bodies.

Call obligations retain the selected CallTemplate table ID, so the later
consumer has the original declaration, static proof, or dynamic target along
with argument/conversion evidence. A missing template, Pending selection, or
out-of-range direct callee is an analysis error, not a deferred runtime effect.
The probe corrupts one reachable template after building Mid and requires the
specific selection error. Trait-bound and closure-call cases cover legitimate
non-Direct selections without guessing a concrete implementation.
