---
id: com-s2ml
status: closed
deps: []
links: []
created: 2026-12-07T16:04:29Z
type: bug
priority: 2
assignee: Koji Murata
parent: met-si6j
tags: [tooling, verification, diagnostics]
---
# Publish diagnostic control progress to normal validation

The normal suite waits for each supplemental origin script. The scripts finish individual compiler checks without advancing the outer watchdog. The fixed run 20261207T130726-test-16a62a stalled after named-callable-value-origin. The next missing-operator-origin script later passed all 48 controls independently in 57.83 seconds and also passed in the full retry. A focused run of the same script and formal carrier under the actual outer runner, with a 5-second diagnostic-only idle limit, recorded 36 completed stdout/stderr pairs before the outer runner stopped it with no worker or progress events. This gap is in reporting completed diagnostic controls, separate from native LLVM build progress in met-kjb2.

## Design

Connect actual completed controls in the supplemental origin loop to the existing normal validation progress contract, with one identity and advancing counter per real group. Preserve captured compiler diagnostics and failure-domain assertions. Preserve the production 60-second no-progress condition, per-command timeouts, real failure/cancellation and compact model output. Do not add a heartbeat, extend a deadline, reduce the test set or make every child print its full log.

## Acceptance Criteria

Reproduce the focused progress cutoff before the repair. Show real completed subcases advancing the outer monitor when a group outlasts the idle interval, and a genuine no-progress child still terminating and leaving no live child. Preserve cases, result classifications and short output of all origin scripts covered by the normal loop. Verify the actual standard consumer, record checks and obtain independent review. See meta evidence/rejection-domains/diagnostic-domain-implementation/whole-after-mid-cause-preservation.json.

## Verified outcome

Each supplemental script now reports its completed cases through the standard
counter reader after capturing and recording the compiler result. The normal
idle limit is still 60 seconds. The fixed-point carrier from
`20261207T140959-self-host-cca3cb` passed all 156 affected controls through
the production runner, with final group counters 45, 48, 24, 18 and 21 in
harness order. All 48 operator verdicts and structured diagnostic payloads
match the baseline after ignoring invocation identifiers. The actual
operator group also completed in 57.35 seconds with a diagnostic-only
53-second idle limit, advancing to 48 with immutable inputs. With the
intentionally short five-second limit, the final runner still returned
`stalled` at case 38 during the next long compiler call.

Independent review reproduced a captured, TERM-ignoring child surviving
after the supervisor's leader and pipes closed. The regression failed
before repair. The runner now retains the existing SIGKILL deadline while
the group may still exist. The captured child is gone at the end of the
passing regression. A sandbox denial of the signal-zero probe retains the
deadline. Real signal-delivery errors still reach the existing error path.

Compiler producer revision `db687a098`. Meta monitor revisions `6fcf1953`
and `1b05ae9f`. All 42 meta tooling
tests passed and independent re-review found no further in-scope issue.
The verification covers the five affected scripts and supervisor tests.

