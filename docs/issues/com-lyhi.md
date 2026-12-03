---
id: com-lyhi
status: closed
deps: []
links: []
created: 2026-12-03T09:24:03Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, verification]
---
# Run obligation evidence tests inside their owning Frontend module

## Contract and RED

The new private `impl Comp` after `recordDeclarationConversion` in
`5b8772db2` also enclosed the remainder of the original public impl in
`src/Codegen/Check/Obligations.pw`. The new Source receipt operations need
private access. The affected obligation, conversion, and exact evidence
methods are used by test modules outside Frontend.

Ordinary suite `20261203T080255-test-90c39f` found 21 new compile rejects at
private method calls and changed `witness_projection_normalization_evidence`
from a runtime abort to an earlier private-method rejection. The previous
suite was `20261202T143530-test-6608a5`. Both suites had immutable inputs.
See the [comparison and exact fixtures](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/whole-reconciliation-01087470.json).

## Completion

The visibility audit compared all 45 methods that left the public impl with
production files outside the transitive Frontend parts. It found no caller
requiring that visibility. Keep those methods private and run the affected
white-box tests inside Frontend. A test that also checks an external consumer
retains its public-path assertions at that boundary. Preserve the existing test
assertions and independently review the new ownership and discovery paths.

Exercise all 22 affected inputs and rerun the classifier's eight rejection
and Raw/owned controls. When a previously failing assertion becomes reachable
again, reconcile it separately against the adopted baseline and its existing
owner. Confirm the migration in the ordinary and corresponding sanitizer test
profiles. Scope excludes a new test language feature and separation of
Frontend production responsibilities.

## Migration evidence

- Twenty assertion bodies and their goldens moved to the private
  `obligation-evidence` profile. The interface fixture still checks the
  public finalizer and independent Mid session, with its internal
  contract-scope assertion moved to the private profile. Both use the
  original input bytes.
- The witness normalization fixture already aborted on an `Err.unwrap`
  in the adopted and preceding ordinary suites. A diagnostic rebuild
  localized its current abort to input admission. The conditional `Use`
  implementation projected `T#Parser.Output` without `T: Parser`. Adding
  that premise made the fixture reach its assertions. In the third
  mutation the first premise was then equivalent to the saved projection
  proof, despite its different ID. Select the concrete conformance of the
  projected output to make that mutation exercise a different proof.
  All six assertions run with the repaired input.
- The fixed `01087470f` carrier passed native private execution with exact
  stdout and empty stderr, and the public interface fixture passed
  separately. The LLVM22 ASan compiler from the same product source
  passed B; the fixed carrier passed C under ASan/LSan. The independent
  review checked migration fidelity, all 45 affected method signatures,
  production callers, and normal and sanitizer discovery.
- Ordinary suite `20261203T101926-test-b6bc0d` passed the new profile,
  the retained public fixture, the Raw/owned call-inference profile, and
  all eight classifier rejection inputs. The 22 old failures are accounted
  for by this migration. No ordinary regression was added. Independent
  completion review verified the immutable inputs and exact fixture/golden
  migration at `55a8fbd0d`. B/C execution evidence covers the private
  profile. The retained public interface fixture was executed natively.
  Resolved.
