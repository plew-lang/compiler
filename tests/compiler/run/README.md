# Compiler-importing run tests

Each file here was a run or panic fixture that imports compiler modules
(`/Frontend`, `/Ir`, ...). It is now the test function `test<Stem>()` of the
one program `Tests.pw`, which the internal harness gate builds once and starts
once per test. `tests/compiler/internal-harnesses.json` declares each test's
expected stdout (`<Stem>.out`), exact stderr (`<Stem>.stderr`, for a panic the
full `panic: ...` line) and exit status. The same program runs instrumented in
the ASan profile. The [test rule](../../README.md#internal-harness-gate) owns
the form; a new test of this kind is added here, to `Tests.pw` and to the
manifest, not to `tests/fixtures/run`.
