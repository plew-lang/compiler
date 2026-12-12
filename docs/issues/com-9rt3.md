---
id: com-9rt3
status: open
deps: [com-0dx6, com-rv02, com-n208, com-ab8u, com-g9dp, com-ycbn, com-mrg9, com-2alm, com-3usn, com-fshn, com-e3we, met-5e48, com-zowv]
links: [com-s0jc, com-nkoa]
created: 2026-11-29T08:14:09Z
type: epic
priority: 2
assignee: Koji Murata
tags: [mid, ownership, performance]
---
# Implement Swift-informed copy suppression in Plew

Implement the applicable mechanisms in the [Swift/Plew comparison](../../../evidence/swift-copy-optimization-survey/README.md). Uncertain speedup is a reason to measure, not a prerequisite to ticket or implement. Preserve Plew semantics and verify the targeted structural reduction, analysis/code-size costs and applicable regression gates. This epic schedules optional optimizations separately from existing-feature conformance. Its completion is not an admission dependency for Phase Three, Phase Four or main integration.

Start with the Access design and existing met-5e48 implementation, then bounded borrows, propagation and destination forwarding as the relevant proofs become available. Scope each integration independently. Coordinate CoW representation during Access design. Schedule loop hoisting after CoW facts and copy sinking after CFG copy propagation. ARC pairing, private ABI specialization and closure/existential work can proceed independently once their local proof boundaries are established. com-nkoa owns broader effect precision if required. No general SSA conversion, new source ownership syntax or full Phase Three completion prerequisite.

Use the survey IDs and links in the adoption plan below. Exclude Swift-specific ObjC bridging checks and language-level modifiers. Reuse guaranteed-indirect ABI, current monomorphization/static witness selection and LLVM pipeline. Adapt high-level forwarding to actual Plew storage rather than recreating Swift address-only generic machinery.

## Acceptance Criteria

All applicable mechanisms have their owned, verified implementations. Record any proven inapplicability with the Plew contract that rules it out. Each implementation documents its positive structural effect, semantic controls, relevant execution modes, cost and independent review.

## Adoption plan

| Survey | Owner | Entry |
| --- | --- | --- |
| G | [Access proof and design](com-0dx6.md) → [direct mutation and measured draft append](met-5e48.md) | First work in performance recovery |
| A | [Bounded read borrows](com-rv02.md) | Existing stable-home and ownership facts |
| B | [Ownership-aware propagation](com-zowv.md) | Close overlapping return-transfer safety boundary first |
| C | [CFG copy sinking](com-n208.md) | Reuse the propagation facts |
| D | [ARC sequence elimination](com-ab8u.md) | Establish RC identity, effects and destruction boundaries |
| E | [CoW uniqueness facts](com-g9dp.md) | Coordinate mutation interval representation with G |
| F | [Loop uniqueness checks](com-ycbn.md) | Reuse E |
| H | [Private field ABI](com-mrg9.md) | Reuse the adopted [shared ABI](com-ffar.md) |
| I | [Destination and temporary forwarding](com-2alm.md) | Start locally. Share CFG facts when needed |
| J | [Nonescaping heap storage](com-3usn.md) | Establish escape and lifetime facts locally |
| K | [Closure specialization](com-fshn.md) | Establish callable and capture facts locally |
| L | [Existential specialization](com-e3we.md) | Consume the selected concrete type and witness. Reconcile any affected source handoff |

## Implementation timing

| Milestone | Scheduled work |
| --- | --- |
| Current Phase Three performance recovery | G: com-0dx6 → met-5e48. Use subsequent candidates during recovery if profiling points to them and the affected contracts are established. |
| Phase Four entry | [com-s0jc](com-s0jc.md) becomes ready after Phase Three closes. Select the next ready optimization and assign concrete prerequisite issues to any blocked Phase Four items. A and the local subset of I can start once their existing ownership and storage facts are sufficient. |
| During Phase Four, after each affected correctness boundary | B follows com-wqd7 and any affected canonical Mid contract repairs. C follows B. Complete the broader I work as the needed def/use and storage facts become available. E follows the shared interval design in G and any collection correctness repairs on the affected paths. F follows E. D follows the affected ownership, destruction and effect contracts. J follows the affected capture, escape and async lifetime contracts. Work in separate increments from mandatory repairs so each has an attributable result. |
| First development block after the Phase Five main integration | Implement H, K and L on the integrated ABI and callable/witness handoffs. Take up any remaining earlier items whose prerequisites have cleared. Before selecting unrelated feature work, reconcile any blocked remainder against its concrete prerequisite or a documented reason it does not apply to Plew. |

The Phase Four work reuses body-local facts as their responsible contracts close. H, K and L change call transport or specialization, so their default slot uses the integrated baseline to isolate ABI, publication and code-size changes. The post-main slot is the default work order to isolate validation and performance changes. A bounded candidate may move earlier when its affected contracts are already settled and the handoff identifies a concrete benefit to doing it then.

The handoff records execution order in the existing tickets and the next selected item in the worklog. Optimization implementation is independent of the existing-feature merge gate. Any optimization included in a merge candidate goes through that candidate's applicable gates. Compare runtime work removed and compiler work added separately. Uncertain wall-clock gain does not defer a candidate. Investigate observed regressions under the applicable performance criteria.
