# Parametric Mid diagnostics

`PhysicalWritePathMain.pw` is a private same-module probe: append it to
`src/Mid/Verify.pw` in a fresh frozen diagnostic snapshot, rather than exposing
the leaf verifier or running the template directly. It fixes writable-path
behavior across projection/root/reference shapes, type-reader snapshot lifetime,
and the real Overwrite/Drop refusal codes. Require native exit0 and empty
stdout/stderr. The runner and finite results are linked from `com-p2qh`.

`GuardedAppendPlan.pw` is a private native probe injected into
`src/CheckedProgram.pw` in a frozen snapshot. Run it from the compiler root
with LLVM and the same standard library as the fixture. It instantiates the
nested receiver fixture, opts in to guarded Access planning, and checks the
typed plan and fallback getter. Its negative controls substitute the getter
result for the outer storage, change the projected field, or exchange getter
and setter IDs. Require native exit 0 and empty stdout/stderr.

`ParametricBodyCoverage.pw` enumerates authored function bodies after the real
declaration-only frontend has recorded declaration-time facts, before executable
finalization. The executable worklist and final destruction table must remain
empty, and building Mid must not add semantic body identities. It calls `MidFunctionTemplates`
without requesting a concrete body instance, executable Mid, or LLVM generation
for those bodies. Each successful body must retain the same canonical identity
when requested again.

Arguments are an absolute source path, an absolute standard-library directory
with a trailing slash, and optionally `all`. A fourth argument `drops` also
runs the shared ownership rewrite on each parametric body. The default selects the module
containing main; `all` includes every loaded module. Extern functions and
bodyless declarations are not body requests. Closure bodies are reached through
the production builder; this is not an independent closure completeness audit.

Compile this probe using the selected carrier's `--emit-object` and
`--trace-phases` under `scripts/support/trace-command.py`. Link the object with
that carrier's `--runtime` output using `scripts/support/llvm_link.py`. Keep
artifacts under `tmp/`; do not replace the compiler or seed. Run the resulting
probe under `scripts/support/watch-command.py`.

Stdout ends with `built`, the successful body count, `failed`, and the failed
body count on separate lines. Frontend failures are printed and Mid failures
are traced to stderr; trace output also contains normal builder diagnostics.
The `drops` mode also reports `ownership-built` and `ownership-failed`.
A zero process exit alone is not a passing inventory: require both failure
counts to be zero. A cache-identity violation panics. Input-dependent counts are intentionally
not golden outputs.

This is a manual diagnostic outside the normal fixture suite. Successful
conversion does not prove whole-program type/borrow/effect checking, and must
not be reported as completion of `plew check`.

The ownership inventory checks canonical structure, not executable admission.
It retains symbolic type recipes and `try`/`for` branches; implicit conversions,
access materialization, and concrete destruction contracts still belong to
later stages. `tests/fixtures/run/mid_symbolic_drops.pw` independently checks
conditional cleanup and preservation of the immutable source snapshot.

## Declaration-time global effects

`DeclarationAccess.pw` uses `analyzeFrontendDeclarations` before executable
finalization and runs the shared global-effect graph over source function, closure and global-initializer
bodies without requesting executable instances for unused declarations.
Compile and link it as above, then run `test-declaration-access.py --probe PATH
--std PATH --out NEW_DIRECTORY`. The cases distinguish unused ordinary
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
