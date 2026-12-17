#!/bin/sh
# Language test suite for the self-hosted Plew compiler. Drives the `plewc`
# binary (LLVM backend) from the outside: plewc x.pw > x.ll, clang x.ll +
# runtime, run, compare stdout to the golden .out. Covers run/ (stdout),
# panic/ (must abort with the expected text), reject/ (front-end must reject —
# acceptance soundness, incl. the shared verifyProgram pass), and part/
# (multi-file modules). Metaprogramming (gen/) is in ./tests/harness/test-gen.sh.
#
# Tests run PLEW_TEST_JOBS-wide (default: all cores) via xargs -P: each worker
# is one test end-to-end (compile + link + run + compare) printing exactly one
# PASS/FAIL line, aggregated after the fan-out. Observable output (counters,
# failing list, exit code) is identical to the old serial runner.
#
# Prereq: ./scripts/build/bootstrap.sh  (-> plewc).
set -e
cd "$(dirname "$0")/../.."

LC="${LLVM_CONFIG:-llvm-config}"
command -v "$LC" >/dev/null 2>&1 || {
    [ -x /opt/homebrew/opt/llvm/bin/llvm-config ] && LC=/opt/homebrew/opt/llvm/bin/llvm-config
}
PLEWC="${PLEWC:-./bin/plewc}"
[ -x "$PLEWC" ] || { echo "run ./scripts/build/bootstrap.sh first" >&2; exit 1; }

# One runtime object per invocation, using the same clang/default O0 as links.
RUNTIME_DIR=$(mktemp -d "${TMPDIR:-/tmp}/plew-test-runtime.XXXXXX")
trap 'rm -rf "$RUNTIME_DIR"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
RT="$RUNTIME_DIR/runtime.c"
python3 ./scripts/support/watch-command.py -- "$PLEWC" --runtime > "$RT"
python3 -B ./scripts/support/native_build.py --clang --log "$RUNTIME_DIR/compile.trace.log" -- clang -w -c "$RT" -o "$RUNTIME_DIR/runtime.o"
# The unsanitized compiler backend archive is built once, beside the setup checks, for the check
# scripts and the internal gate that ask for it (com-pvhd). If it fails, each builds its own.
python3 -B ./scripts/support/llvm_link.py --shared-compiler-backend "$LC" "$RUNTIME_DIR/backend" \
    > /dev/null 2> "$RUNTIME_DIR/backend.stderr" &
backend_pid=$!
trap 'kill "$backend_pid" 2>/dev/null; rm -rf "$RUNTIME_DIR"' EXIT

JOBS="${PLEW_TEST_JOBS:-$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null || echo 4)}"
PLEW_RT="$RUNTIME_DIR/runtime.o"
PLEW_LD="$("$LC" --ldflags)"
export PLEWC PLEW_RT PLEW_LD JOBS
# Each phase reports its wall seconds on stderr.
phase_start=$(date +%s)
phase_time() { echo "plewc: phase $1 $(( $(date +%s) - phase_start ))s" >&2; phase_start=$(date +%s); }

# --- suite hygiene: every companion file must pair with a .pw and vice versa.
#     A rename/delete that leaves an orphan .out (or a .pw without its golden)
#     would otherwise silently drop that test from coverage — the runners skip
#     unpaired files without a word. ---
hygiene=""
for f in tests/fixtures/run/*.out tests/fixtures/run/*.in tests/fixtures/run/*.c tests/fixtures/run/*.ll.expect tests/fixtures/run/*.out.exact; do
    [ -f "$f" ] || continue
    case "$f" in
        *.out.exact) pw="${f%.out.exact}.pw" ;;
        *.ll.expect) pw="${f%.ll.expect}.pw" ;;
        *) pw="${f%.*}.pw" ;;
    esac
    [ -f "$pw" ] || hygiene="$hygiene orphan:$f"
done
for pw in tests/fixtures/run/*.pw; do
    [ -f "${pw%.pw}.out" ] || hygiene="$hygiene no-golden:$pw"
done
for f in tests/fixtures/panic/*.panic; do
    [ -f "$f" ] || continue
    [ -f "${f%.panic}.pw" ] || hygiene="$hygiene orphan:$f"
done
for pw in tests/fixtures/panic/*.pw; do
    [ -f "${pw%.pw}.panic" ] || hygiene="$hygiene no-golden:$pw"
done

# Verify that execution failures cannot pass a golden-output comparison.
python3 ./tests/tooling/test-runner-exit-status.py
python3 -B ./tests/tooling/test-normal-dispatch.py
python3 -B ./tests/tooling/test-normal-artifacts.py
python3 -B ./tests/tooling/test-required-goldens.py
python3 -B ./tests/tooling/test-compiler-failure-result.py
python3 -B ./tests/tooling/test-seed-store.py
python3 -B ./tests/tooling/test-normal-checks.py

backend_status=0
wait "$backend_pid" || backend_status=$?
trap 'rm -rf "$RUNTIME_DIR"' EXIT
if [ "$backend_status" -eq 0 ]; then
    PLEW_COMPILER_BACKEND="$RUNTIME_DIR/backend.json"
    export PLEW_COMPILER_BACKEND
else
    echo "plewc: shared compiler backend failed; its callers build their own" >&2
fi
# Independent checks (tests/harness/normal-checks.sh) run JOBS-wide beside the case
# phases and the internal gate; their failures are added after those end. Each phase
# and unit reports its wall seconds on stderr.
mkdir "$RUNTIME_DIR/checks"
export LC RUNTIME_DIR
sh ./tests/harness/normal-checks.sh --list > "$RUNTIME_DIR/checks/units"
# normal-checks launch: begin
# A command started with & ignores SIGINT and SIGQUIT; the units run with the
# default dispositions they had in the foreground (checks send SIGINT to programs).
python3 -c 'import os, signal, sys
for s in (signal.SIGINT, signal.SIGQUIT): signal.signal(s, signal.SIG_DFL)
os.execvp(sys.argv[1], sys.argv[1:])' \
    xargs -P "$JOBS" -n 1 sh ./tests/harness/normal-checks.sh < "$RUNTIME_DIR/checks/units" &
checks_pid=$!
# normal-checks launch: end
phase_time setup

# --- run/ : compile, link, run, compare stdout to the golden .out ---
run_results=$(sh ./tests/harness/case-phase.sh run)
phase_time run
pass=$(printf '%s\n' "$run_results" | grep -c '^PASS' || true)
fail=0; failed=""
for n in $hygiene; do
    fail=$((fail + 1)); failed="$failed $n"
done
for n in $(printf '%s\n' "$run_results" | sed -n 's/^FAIL //p'); do
    fail=$((fail + 1)); failed="$failed $n"
done
skip=0

# Internal contracts of the compiler: one build per program declared in
# tests/compiler/internal-harnesses.json, every declared invocation compared exactly.
# The result lines pass through as they arrive; the runner reports completed/total on stderr.
# internal-harness gate: begin
{ PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/test-internal-harnesses.py || echo "internal-harnesses: failed"; } | tee "$RUNTIME_DIR/internal-harnesses.out"
ipass=$(grep -c '^PASS internal/' "$RUNTIME_DIR/internal-harnesses.out" || true)
ifail=0
for n in $(sed -n 's/^FAIL //p' "$RUNTIME_DIR/internal-harnesses.out"); do
    ifail=$((ifail + 1)); fail=$((fail + 1)); failed="$failed $n"
done
# The runner ends with what it declared and ran. A run whose result lines do not add up to
# that line, or whose exit disagrees with its failures, was interrupted and is not a result.
internal_exit=$(grep -c '^internal-harnesses: failed$' "$RUNTIME_DIR/internal-harnesses.out" || true)
if [ $((ipass + ifail)) -eq 0 ] \
    || ! grep -q "^internal-harnesses: declared=$((ipass + ifail)) pass=$ipass fail=$ifail\$" "$RUNTIME_DIR/internal-harnesses.out" \
    || { [ "$ifail" -eq 0 ] && [ "$internal_exit" -ne 0 ]; } || { [ "$ifail" -ne 0 ] && [ "$internal_exit" -eq 0 ]; }; then
    fail=$((fail + 1)); failed="$failed internal-harnesses(incomplete)"
fi
# internal-harness gate: end
phase_time internal

# --- panic/ : valid code that compiles and links but must die by SIGABRT
#     (panic = abort, spec/11) with the expected panic text on stderr
#     (overflow / div-by-zero / OOB / assert). The checked-arithmetic floor
#     (plew_<w><Op>) is held to loud behaviour. 134 = 128 + SIGABRT. ---
panic_results=$(sh ./tests/harness/case-phase.sh panic)
phase_time panic
ppass=$(printf '%s\n' "$panic_results" | grep -c '^PASS' || true)
for n in $(printf '%s\n' "$panic_results" | sed -n 's/^FAIL //p'); do
    fail=$((fail + 1)); failed="$failed $n"
done

# --- reject/ : spec-invalid code the FRONT-END must reject with a DIAGNOSTIC
#     (clean nonzero exit). The shared frontend (incl. the backend-independent
#     acceptance pass verifyProgram) rejects these. A compiler death by signal
#     (>= 128, e.g. its own panic/abort) is a crash, not a rejection — FAIL. ---
reject_results=$(sh ./tests/harness/case-phase.sh reject)
phase_time reject
rpass=$(printf '%s\n' "$reject_results" | grep -c '^PASS' || true)
for n in $(printf '%s\n' "$reject_results" | sed -n 's/^FAIL //p'); do
    fail=$((fail + 1)); failed="$failed $n"
done

# --- part/ : multi-file modules (each subdir's Main.pw stitches siblings via
#     `part`). Compile the root, run, compare to Main.out. ---
part_results=$(sh ./tests/harness/case-phase.sh part)
phase_time part
qpass=$(printf '%s\n' "$part_results" | grep -c '^PASS' || true)
for n in $(printf '%s\n' "$part_results" | sed -n 's/^FAIL //p'); do
    fail=$((fail + 1)); failed="$failed $n"
done

# --- partreject/ : multi-file modules whose Main.pw the FRONT-END must reject —
#     cross-module rules that need real loaded sibling modules (e.g. a circular
#     import, which a single file cannot express). ---
pr_results=$(sh ./tests/harness/case-phase.sh partreject)
phase_time partreject
prpass=$(printf '%s\n' "$pr_results" | grep -c '^PASS' || true)
for n in $(printf '%s\n' "$pr_results" | sed -n 's/^FAIL //p'); do
    fail=$((fail + 1)); failed="$failed $n"
done

# Every unit of the independent checks leaves its result; a missing one did not finish.
wait "$checks_pid" || :
phase_time checks-after-phases
# normal-checks merge: begin
mcpass=0; mbrrpass=0
for unit in $(cat "$RUNTIME_DIR/checks/units"); do
    result="$RUNTIME_DIR/checks/$unit.result"
    if [ ! -f "$result" ]; then
        fail=$((fail + 1)); failed="$failed check-unit:$unit(incomplete)"
        continue
    fi
    fail=$((fail + $(sed -n 1p "$result"))); failed="$failed$(sed -n 2p "$result")"
    pass=$((pass + $(sed -n 3p "$result")))
    unit_count=$(sed -n 4p "$result"); [ -z "$unit_count" ] || mcpass=$unit_count
    unit_count=$(sed -n 5p "$result"); [ -z "$unit_count" ] || mbrrpass=$unit_count
    echo "plewc: check $unit $(sed -n 6p "$result")s" >&2
done
# normal-checks merge: end

echo "----"
echo "plewc: run=$pass  internal=$ipass  midcoverage=$mcpass  midborrowedread=$mbrrpass  panic=$ppass  reject=$rpass  part=$qpass  partreject=$prpass  skip=$skip  fail=$fail"
[ -n "$failed" ] && echo "failing:$failed"
[ "$fail" -eq 0 ]
