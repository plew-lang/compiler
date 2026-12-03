---
id: com-8v8j
status: open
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
