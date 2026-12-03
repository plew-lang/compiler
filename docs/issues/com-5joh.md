---
id: com-5joh
status: closed
deps: []
links: []
created: 2026-12-02T15:59:22Z
type: bug
priority: 1
assignee: Koji Murata
parent: met-y2ec
tags: [frontend, diagnostics, generics]
---
# Preserve Source rejection at projected call and constraint boundaries

The fixed ordinary suite 20261202T143530-test-6608a5 rejected eight new negative fixtures with the expected text and exit 1, but all emitted a complete private failure report tagged unclassified. The required Source consumer rejected those reports. Covered fixtures: abstract_provided_projected_operand_wrong_type, deferred_branch_call_context_wrong_type, direct_method_projected_operand_wrong_type, direct_projected_operand_conflicting, direct_projected_operand_wrong_type, requirement_conflicting_split_predicates, requirement_wrong_split_operand, static_receiver_opaque_projection_evidence. See [the private report contract](../design/driver-and-execution.md#private-compiler-failure-report). Locate the owner of each final authored call or constraint rejection and carry its domain to the process output. met-2yhf handles associated-member name lookup separately. Preserve Raw and non-Source failures under control inputs. Completion requires RED via the real refusal consumer, the eight Source rejections and relevant positive/internal controls, no rendering or harness special cases, and independent review.


The final call applicator emits a typed operand refusal when a checked request
owns the authored operation. Raw callers retain the refusal as Unclassified.
The owned frontend interprets the event using the shared observer and exact
saved operands. Missing parameter signature slots are Internal. Deferred
conversion validation uses the exact recorded row, source owner and span, and
validates the lexical type terms before retaining a refusal. Authored any-type
formation is a prerequisite of this path.

The fixed 6f3257aec carrier reproduces eight complete, unclassified
rejections. The development candidate passes all eight in check, AOT and JIT
through the actual Source-result consumer, preserving check diagnostic text.
The private call-inference gate compares four cause kinds under caller-owned
and owned requests, including an unissued-event control. The independent
review found and the candidate corrected Raw classification leaks; its
re-review found no further source-path blocker. Formal self-host is pending.

Candidate `5b8772db2` passed second-generation fixed point with invariant
inputs in `20261203T065443-self-host-c42ac5`. Median 8.421479s is within
the 8.5s limit. The committed history append did not apply to the existing
local Syntax-path manifest. Same-source, six-pair comparison was
8.244690s → 8.189030s with a paired median of -48.5 ms and identical LLVM.
The exact fixed-point carrier passed all 24 process checks and the private
call-inference gate. Whole-suite reconciliation remains with met-y2ec.
[Verification record](../../../evidence/rejection-domains/diagnostic-domain-implementation/projection-members/operand-refusals.json).
