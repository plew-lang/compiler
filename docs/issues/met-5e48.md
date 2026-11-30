---
id: met-5e48
status: closed
deps: [com-0dx6]
links: []
created: 2026-11-28T15:39:46Z
type: task
priority: 1
assignee: Koji Murata
parent: met-si6j
tags: [mid, performance]
---
# Measure and eliminate repeated draft statement prefix copies

## Guarantee and scope

Eliminate redundant draft statement-prefix copies while preserving bounds/closed-block no-op, statement order/payload, terminators, sibling blocks and external CoW snapshots. No canonical storage change, compiler-only ARC exemption, check bypass or selected-call semantic change is delegated. [Mid storage](../design/mid.md#draft-construction-and-canonical-storage) permits owned temporary arrays; the general indexed access meaning remains spec03.

## Confirmed evidence and rejected prototype

[Evidence](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/performance-recovery/draft-append/): scoped private runtime probes measure381605 appends;256782 shared reallocations copy755249 elements/138965816bytes, max prefix59. The direct nested-place prototype d6a1136d changes draft statements to mut val and avoids explicit prefix replacement, but copies stay identical while prepare checks double. These are O0 counts, not optimized-time predictions. Target/declared std/manifest/lock input fingerprints and identical LLVM are retained; product runtime/LLVM were not patched.

Private behavior controls passed before/after, including explicit current/sibling Open, outer/inner/other-block snapshots, payload/order and bounds. Three existing continuation/value CFG programs passed with identical LLVM. Ordinary functions necessarily traverse Mid/Program→templates→buildParametricMidBody and Backend/Llvm/Any Ready→genLlvmPreparedMidBody; no AST fallback. Optimized prototype build/own-source smoke passed, but five same-source pairs observed7.759354→7.910669s (all10LLVM equal/input unchanged). Stable universal slowdown is not claimed; the experiment did not remove its target cost.

Prototype product changes were rejected and restored to f967a9fa; all src hashes match the retained ac8 snapshot. Tests/runner/harness registration are retained and the restored root unit probe passed. Candidate ac8 remains the latest finite-adopted source; final related whole gate and formal7s are not certified.

## Mechanism and required replanning

Independent review corrects the original endpoint assumption: direct source place spelling is not physical in-place mutation. Spec03's indexed mutation model is getter→owned temporary→modify→setter. Build.midTemplateInoutCallArgument routes Field-of-Index through Access; Access's getter writes valueLocal, its setter consumes the changed place, then cleanup drops it. The original slot is not emptied and can keep the inner backing shared. Source and counts support this mechanism; they do not prove every retain has only this cause.

The approved guarded Access plan preserves one-owner backing, no invalidating reentry, nonoverlap, chosen accessor effects, evaluation order, writeback and snapshots. It follows the updated spec03 rule for a runtime uniqueness test and static proof across the successful edge. See com-0dx6 for the proof and controls.

## Implementation entry

The [copy suppression plan](com-9rt3.md) assigns the general Access proof to [com-0dx6](com-0dx6.md). Implement the admitted access transformation at the Access boundary and carry the verified plan through ownership checking and backend emission. Then recheck the original draft-append case and controls with fixed inputs. Show fewer shared reallocations and copied bytes, preserve required CoW snapshots, and record matched-source timing separately. The existing direct source spelling experiment is a control.

## Implementation checkpoint

The first input boundary is the non-demanding prepared-template reader on
`MidFunctionTemplates`. It takes only the function and compilation-session
identities, shares the existing cache lookup, and grants no body on an empty,
missing, or foreign-session entry. This lets a proof consumer use templates
that are already available without initiating lazy compilation. A focused
native fixture failed before the reader existed at the missing method and
passed after the change with frozen ac8fcfa6 and LLVM 22. It checks a prepared
entry, zero/out-of-range entries and foreign/unbound sessions, alongside the
existing append and snapshot controls.

Next, recognize the forwarding shape on these immutable templates and resolve
its edge via the normal final call occurrence lookup. The reader alone certifies
no accessor, append, optimization or performance result.

A fixed-carrier native probe of `mid_access_nested_field_receiver.pw` observed
the prepared templates and concrete call occurrences after AOT callable
closure. Array index/get and Buffer get each had one call followed by an
assignment forwarding the result, scope exits and a value return. Array
indexSet/append and Buffer set/append had one call followed only by scope
exits and a Unit return. The concrete edges reached the selected Buffer
intrinsics through the ordinary wrappers. Distinct concrete get instances
shared one lexical body and had different downstream body IDs, so the
certificate must bind each edge to its concrete instance as well as its
template. The probe used the same checked-function template reader as the
planned producer. Common Mid call-site extraction now lives on the canonical
call-target row and is reused by declaration access, dependency closure and
instantiation. A shape observation or occurrence alone is not a certificate.
The next increment must check exact receiver, parameter and result forwarding
and reject any unrecognized statement, edge, projection, or conversion.

`Mid/Forwarding.pw` now recognizes the bounded forwarding shape against
canonical template data. It checks the sole call, receiver role and projection,
ordered parameters, owned call destination, direct return forwarding and scope
exits. The private native diagnostic compiled and ran with frozen ac8fcfa6 and
LLVM 22. All 13 standard wrapper instances in the existing nested-receiver
fixture matched. A real nested Access caller and substituted argument rows,
receiver modes and return modes were rejected. The diagnostic observed the
actual read-borrow bit on ordinary getter receivers and uses it as part of
the match. The caller must still bind this result to the exact function and
concrete call records, including identity return/argument conversions, the
Array Buffer field identity and the terminal intrinsic. The recognizer is
not yet used to lower or rewrite a program.

The concrete forwarding edge now checks the body instance and exact published
call-site key, the passing modes, identity argument/result projections and the
getter's identity return conversion. It only admits direct non-adapter calls
or Buffer intrinsics as individual edges. The same Arena readers now own the
return fact lookup and the Unit-result test used by existing callers. Concrete
Unit results in the native probe used nonzero type terms, so comparing them to
the absent-type sentinel would wrongly reject the write and append wrappers.
With the shared Unit test, all 13 observed wrappers passed. The same native
probe rejected unissued body identities and erased return conversion evidence
as well as the earlier operand/shape controls. Inputs were fixed and the
carrier was ac8fcfa6 with LLVM 22.

Next link these verified edges into exact Get, Set and Append chains, verify the
Array and Buffer owner/field identities and concrete ABI endpoints, and publish
that bounded receipt to Access. An individual forwarding edge supplies no
permission to elide a call.

The indexed append call check now connects the selected access getter and
setter and the parent append to their finalized Buffer Get, Set and Append
intrinsics, respectively. It checks the standard Array's finalized unboxed
Buffer field and verifies the Buffer's nominal declaration and exact element
term across layout and call publication. Those sources can issue different
arena IDs for the same Buffer instance. It consumes identity conversion facts
on each edge. The real AOT nested receiver probe produced exactly one complete
three-operation result and produced none with an unbound template session.
The earlier forwarding shape and conversion controls still passed with frozen
ac8fcfa6 and LLVM 22.

The result describes the selected callees. The Access planner must next bind
it to the saved key, payload and exclusive root, and publish the guarded
operation with its original fallback and verified reservation. Neither
executable preparation nor emitted code selects that alternative yet.

Access now binds the three-operation result to one checked receiver Access
marker, a local or incoming inout root with physical fields, the saved index
and a nonconsuming payload independent of that root. The plan returns these
identities without changing CFG or emitting a raw address. It rejects complex
index recipes, captured or global storage roots, boxed paths, multiple access
markers and unknown template sessions. On the instantiated nested receiver
fixture, the fixed-carrier native probe returned one bound plan and none with
an empty template cache, keeping the earlier exact call and conversion
controls.

The plan still needs a guarded terminator and the corresponding verifier,
ownership-flow and LLVM consumers. Preserve the existing linear writeback
scope on the shared path and the original reservation on the direct path.

Access can now publish the proposed CFG in an explicit preparation probe. The
guard has two successors. Its unique edge goes to a separate direct append
terminator and then the original continuation. Its other edge goes to the
existing getter, parent call and setter path. Keeping the direct operation
separate avoids edge-dependent destination initialization. Both operations
reference one canonical row holding the original access, enclosing storage,
key, payload and selected intrinsic chain. Shared structural readers enumerate
the edges and value operands. The drop clone preserves both terminators.

The fixed-carrier native probe observed one such paired CFG on the real nested
receiver and verified that the fallback still calls the selected getter. The
standard private fixture passed, including malformed absent plan and missing
fallback edge controls. Executable admission deliberately still rejects these
operations. Wire their dominating guard, storage/ownership checks and LLVM
implementation before enabling the new CFG in normal preparation.

The access-scope verifier now pairs every direct append with a same-plan
success edge and rejects any other entry, including a direct loop or entry
from the fallback. The direct block has no intervening statements. The
private regression reproduced the missing check before the change and passed
after it. The ordinary Mid verifier still blocks execution of the new
operations until their types, access authority and ownership are validated.

Mid type verification now checks the published physical field, the outer
and inner Array storage types, and the selected Get/Set/Append signatures.
Access publishes the field index with the plan. A native fixed-carrier probe
reproduced acceptance of the getter result as outer storage before the
change. The retained GuardedAppendPlan probe passed after the change with
the valid plan, wrong outer storage, wrong field and exchanged endpoints.

Access-scope verification now checks the exact selected fallback calls, the
reservation, the saved key and payload, the getter temporary's projected
field, and the continuation after cleanup. The native probe showed that
type-valid substitute storage previously passed scope verification. The
new checks reject it and a type-valid substitute key, while admitting the
unmodified plan. The ordinary writeback-scope fixture retains its golden
output. Next, verify liveness and the Unit destination in ownership
dataflow, then connect this plan to LLVM and production preparation.

Drop and copy analyses now account for the direct operation, including the
Unit result on its successful continuation. The private regression observed an
uninitialized direct result before the change and verified ownership and
accessibility after it. The native GuardedAppendPlan probe now reaches normal
executable Mid verification after drop elaboration. The same probe consumes
the saved key before the guard and verifies rejection at the first use.
The remaining integration is LLVM preflight and emission, production
preparation, and the retained behavior and performance controls.

Production preparation now supplies its published template cache to Access.
LLVM emits a null-safe owner check, bounds and write access checks, and a
shared Buffer append implementation for the direct operation. The shared
edge retains the selected getter/append/setter chain. The old carrier did
not emit an owner-equals-one branch in the nested receiver fixture. A
rebuilt candidate emitted both paths and matched the expected output in
the fixture, including an effectful index evaluated once, and outer and
inner snapshots. The existing shared-array gateway fixture also passed.
The draft builder still needs to use the indexed update, followed by scoped
copy counts and matched-source and fixed-point measurements.

The draft builder now uses the indexed append. The first self-source LLVM
run selected only the writeback path. The native target probe located two
raw-ID comparisons rejecting semantically identical types: the selected
append receiver against the source Access field, and Array's element
against the published Buffer layout element. Access and the Mid verifier
now share the existing type equality and final destruction lookup. The
target probe selects one plan for the actual draft append. A full compiler
rebuild and self-source emission are required to check the resulting path.
The prior candidate passed focused bounds, an owned-payload run linked
with the sanitized C runtime, and a snapshot probe observing two direct
and one fallback executions.

The independent review found that comparing the two lowered paths allowed
both to agree on a different key. A native regression reproduced that result
with both paths using the same replacement key. The corrected verifier
checks the original instantiated call and its evaluated inputs, and validates
the selected intrinsic endpoints against an immutable, session-bound lookup
of the already prepared templates. The regression passed with the corrected
source. Executable verification also rejects a guarded body when the lookup
is unavailable. Preparation still uses ordinary writeback when no plan can
be proved.

The preceding source revision 9203834b reached a fixed point at generation
3, with 8.371301, 7.879145, and 7.852532 seconds. The formal median was
7.879145 seconds. The actual generated guarded append function passed the
focused ASan/LSan control with confirmed instrumentation in the function.
Injected allocation failures on direct inner growth, shared inner growth,
and shared outer writeback left the original receiver intact. These runs
predate the verifier correction.

## Final candidate and validation

Revision `0d95af89` associates each Access-expanded body with the original
body and the original-to-expanded block mapping. A guarded plan only selects
its source block. The verifier compares the original result place and mapped
continuation, and requires exclusive entry into the direct and writeback
regions. Drop and Optimize carry the Access origin forward. The paired
continuation and destination substitutions were both accepted at `eca85439`
and rejected at `0d95af89`. Extra entries into the fallback getter and parent
are rejected. The unmodified plan passes after Drop. The affected structural
gate and limited independent re-review passed.

The [final validation record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/performance-recovery/draft-append/guarded-final-validation.json)
documents the second-generation fixed point, unchanged inputs, and median
self-compilation time of 7.977551 s. Five same-source pairs had medians of
7.740786 s with the frozen baseline carrier and 7.741579 s with the candidate.
No wall-time improvement was demonstrated. In the scoped matched-LLVM
experiment, both variants executed 386,036 appends. With the guard enabled,
shared reallocations fell from 259,421 to zero and copied bytes from
140,079,936 to zero, with byte-identical output. The final candidate passed
the nested receiver fixture under JIT, ASan/LSan on the generated guarded
function, and all three allocation-failure preservation controls.

The standard suite `20261130T060003-test-c21777` finished with unchanged
inputs and 297 failures. The same test inputs and standard work units
reproduced all 295 failing fixture classifications with the pre-optimization
`ac8fcfa6` carrier. The two private frontend gates reproduced the same
diagnostic or native abort on pre-optimization and immediate-predecessor
sources. No additional suite failure was attributed to this change. Whole-suite
green, main admission and the parent phase's wall-time target are outside
this scoped result.

Independent re-review checked the fixed-point and normal-suite source hashes
and carrier, the exact fixture failure classifications, and the two private
probe reproductions. This closes the scoped copy-elimination work. The
fixed-point carrier is retained under run `20261130T054026-self-host-0fec1d`
until replaced by a later verified development carrier. Standard-suite
failure outputs are retained for the existing failing cases. The redundant
instrumented LLVM and native probe binaries were retired after evidence
capture and review.
