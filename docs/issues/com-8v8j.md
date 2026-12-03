---
id: com-8v8j
status: closed
deps: []
links: []
created: 2026-12-03T05:57:48Z
type: task
priority: 1
assignee: Koji Murata
parent: met-wxn1
tags: [frontend, verification]
---
# Restore execution of the private provided endpoint assertions

The ordinary gate provided-source-endpoints-private passed in the adopted suite 20261127T121111-test-c32d9f and failed in both 20261130T122107-test-25af70 and 20261202T143530-test-6608a5. The fixed current Frontend overlay stops before executing assertions: ProvidedSourceEndpointMain.pw applies unary ! to sameSourceProofPath after that method began returning Result[Bool, CompileDiagnostic]. Preserve distinct source and body endpoint identity, missing/repeated/foreign proof rejection, and symbolic versus concrete receiver controls. Adapt the private test to handle the Result and verify actual assertions with the ordinary runner; investigate separately if a valid original control still fails. Do not expose production helpers or weaken the assertions. Previous gate provenance is met-qo60.

Restored the eight existing proof-comparison calls by consuming their
`Result[Bool, CompileDiagnostic]` values with `unwrap()`. Both the original
true/false expectations and short-circuit behavior remain intact. An unexpected
comparison error aborts the native profile. Production declarations are unchanged.

The final a202e0f5d carrier rejected the original appended harness against
the same Frontend source with the unary operator diagnostic. The revised
default normal-suite profile passed with exit 0, exact golden and empty
runtime stderr. Independent review confirmed the eight-only expression delta,
preserved endpoint controls and normal-suite registration.
