#!/bin/sh
# Canonical AddressSanitizer gate for the self-hosted Plew compiler.
#
# Why a bespoke gate (not just `clang -fsanitize=address`): plewc emits LLVM IR
# textually, and `clang -fsanitize=address` on a `.ll` input instruments NOTHING
# — the asan pass only touches functions carrying the `sanitize_address`
# attribute, which a C frontend adds but a raw `.ll` lacks. The old gate linked
# the bare `.ll` directly, so only the free/double-free *interceptor* layer was
# ever exercised; raw load/store use-after-free sailed through undetected.
#
# The fix: `plewc --asan` stamps the host target triple and marks every DEFINED
# function `sanitize_address`, so a downstream `opt -passes=asan` genuinely
# instruments every load/store. This gate wires that pipeline at five levels:
#
#   A. self-compile — an instrumented `plewc_asan` compiles src/_.pw. The
#      richest single exercise of the compiler's own ARC/CoW memory management.
#   B. compile corpus — `plewc_asan` compiles every test .pw (diverse inputs
#      through the compiler; catches UAF/overflow in the compiler itself), and
#      tests/compiler/run/Tests.pw once for the tests that import the compiler.
#   C. run corpus — every tests/fixtures/run program is compiled WITH --asan, linked, and
#      run; catches UAF in GENERATED code (value ARC, the collections floor).
#   D. panic corpus — every tests/fixtures/panic program runs instrumented and must die
#      by SIGABRT (panic = abort, spec/11) with its panic text and no ASan
#      error before the trap; catches UAF on the panic path itself.
#   E. raw-IR compiler self-compile and ownership inputs; instrumentation
#      precedes optimization, including a nonvolatile unused-UAF control.
#
# Deterministic UAF slips through both the fixpoint check and ./tests/harness/test.sh (the
# stale bytes usually still decode correctly), so this ASan gate is the only
# reliable regression net for the memory-management floor. Run it at milestones
# (after ./scripts/build/bootstrap.sh + ./tests/harness/test.sh are green), not on every edit — it builds an
# instrumented compiler and re-links hundreds of programs.
#
# Requires homebrew LLVM (Apple clang rejects the asan ABI v8 the pass emits).
set -e
cd "$(dirname "$0")/../.."

clang_settings=$(python3 -B ./scripts/support/clang_environment.py)
eval "$clang_settings"

LLVM="${LLVM_PREFIX:-/opt/homebrew/opt/llvm}"
OPT="$LLVM/bin/opt"
CLANG="$LLVM/bin/clang"
LC="$LLVM/bin/llvm-config"
LIB="$LLVM/lib/libLLVM.dylib"
for tool in "$OPT" "$CLANG" "$LC"; do
    [ -x "$tool" ] || { echo "asan-gate: missing $tool (set LLVM_PREFIX)" >&2; exit 1; }
done
PLEWC="${PLEWC:-./bin/plewc}"
[ -x "$PLEWC" ] || { echo "asan-gate: run ./scripts/build/bootstrap.sh first" >&2; exit 1; }

TMP=/tmp/plew_asan
mkdir -p "$TMP"
RT="$TMP/rt.c"
"$PLEWC" --runtime > "$RT"
# Levels A/B run the COMPILER under ASan without leak detection: plewc is a
# batch compiler whose arena lives for the whole process by design (freed by
# exit). Level C runs GENERATED programs with detect_leaks=1 — a leak in
# generated code is a bug (ARC must balance), so LeakSanitizer reports FAIL.
export ASAN_OPTIONS=detect_leaks=0:abort_on_error=0

# Levels B/C fan out one test per worker (xargs -P); workers print one status
# line each, aggregated after the barrier. Exported for the worker shells:
JOBS="${PLEW_TEST_JOBS:-$(sysctl -n hw.ncpu 2>/dev/null || nproc 2>/dev/null || echo 4)}"
PLEW_LD="$("$LC" --ldflags)"
export TMP RT OPT CLANG PLEW_LD PLEWC

progress_results() {
    phase=$1
    completed=0
    while IFS= read -r line; do
        completed=$((completed + 1))
        printf '%s\n' "$line"
        printf 'asan: %s completed=%s %s\n' "$phase" "$completed" "$line" >&2
    done
}

fail=0

# Keep .ll/.bc extensions so clang recognizes LLVM input. Internal compiler
# stages exchange bitcode to avoid materializing hundreds of MB of LLVM text.

echo "== building instrumented plewc_asan =="
python3 ./scripts/support/trace-command.py "$TMP/build.err" -- "$PLEWC" --trace-phases --asan src/_.pw > "$TMP/pc.ll"
# Remove redundant aggregate copies before ASan gives them observable checks.
# Share the ordinary compiler's prepasses; instrument every remaining access.
PREPASSES=$(PYTHONPATH=./scripts/support python3 -B -c 'from llvm_link import PIPELINE; print(PIPELINE)')
python3 ./scripts/support/trace-command.py "$TMP/preopt.err" -- "$OPT" -debug-pass-manager "-passes=$PREPASSES" "$TMP/pc.ll" -o "$TMP/pc.preopt.bc"
python3 ./scripts/support/trace-command.py "$TMP/instrument.err" -- "$OPT" -debug-pass-manager -passes=asan "$TMP/pc.preopt.bc" -o "$TMP/pc.inst.bc"
# std/prelude resolution is relative to the compiler binary's directory, so the
# instrumented compiler must live in compiler/ (removed on exit).
# Keep ASan instrumentation and frame pointers, with the standard -O1 level
# so the whole compile corpus can exercise a practical instrumented compiler.
for source in llvm_backend compiler_callbacks compiler_execution; do
    python3 ./scripts/support/watch-command.py -- "$LLVM/bin/clang++" -std=c++17 -O1 -fsanitize=address -fno-omit-frame-pointer -isystem "$LLVM/include" -c "native/$source.cpp" -o "$TMP/$source.o"
done
python3 ./scripts/support/trace-command.py "$TMP/link.err" -- "$CLANG" -Xclang -fdebug-pass-manager -mllvm -debug-pass=Executions -O1 -fno-omit-frame-pointer -fsanitize=address -w "$TMP/pc.inst.bc" "$RT" "$LIB" "$TMP/llvm_backend.o" "$TMP/compiler_callbacks.o" "$TMP/compiler_execution.o" -lc++ -Wl,-export_dynamic -o ./plewc_asan
trap 'rm -f ./plewc_asan' EXIT

# Exercise ownership of the LLVM module and context through native output too.
python3 -B ./tests/tooling/test-direct-object.py --compiler ./plewc_asan --llvm-config "$LC" --sanitizer-output

# Prepare the raw compiler alongside A/B; join before C reuses all CPU slots.
export PLEW_TEST_JOBS="$JOBS"
if ! python3 -B ./tests/sanitizer/asan-schedule.py; then
    exit 1
fi
trap 'rm -f ./plewc_asan ./plewc_asan_ownership' EXIT

echo "== C. run corpus under ASan + LeakSanitizer =="
# C/D use identical C compilation flags and separate program processes. Share
# only the immutable runtime object within this run, never execution state.
# Large compiler-importing fixtures can exceed the per-worker idle deadline
# under parallel load. Observe real LLVM pass execution, as in compiler linking
# above, rather than mistaking silent code generation for a stalled process.
RT_OBJECT="$TMP/rt.asan.o"
python3 ./scripts/support/watch-command.py -- "$CLANG" -fsanitize=address -w -c "$RT" -o "$RT_OBJECT" 2>"$TMP/runtime-object.err"
export RT_OBJECT
c_results=$(printf '%s\n' tests/fixtures/run/*.pw | xargs -P "$JOBS" -n 1 sh -c '
    f="$1"; name=$(basename "$f" .pw)
    [ -f "tests/fixtures/run/$name.out" ] || { echo "FAIL $f: missing golden output"; exit 0; }
    ll="$TMP/c_$name.ll"; bin="$TMP/c_$name.bin"; err="$TMP/c_$name.err"
    python3 ./scripts/support/watch-command.py -- "$PLEWC" --asan "$f" > "$ll" 2>"$err.compile" || { echo "FAIL compile $f (diagnostic: $err.compile)"; exit 0; }
    extra_c=""; [ -f "tests/fixtures/run/$name.c" ] && extra_c="tests/fixtures/run/$name.c"
    python3 ./scripts/support/watch-command.py -- "$OPT" -passes=asan "$ll" -o "$ll.inst.bc" 2>"$err.instrument" || { echo "FAIL instrument $f (diagnostic: $err.instrument)"; exit 0; }
    python3 ./scripts/support/trace-command.py "$err.link.raw" -- "$CLANG" -Xclang -fdebug-pass-manager -mllvm -debug-pass=Executions -fsanitize=address -w "$ll.inst.bc" "$RT_OBJECT" $extra_c $PLEW_LD -o "$bin" 2>"$err.link" || { echo "FAIL link $f (diagnostic: $err.link)"; exit 0; }
    run_exit=0
    infile="tests/fixtures/run/$name.in"
    if [ -f "$infile" ]; then ASAN_OPTIONS=detect_leaks=1:abort_on_error=0 python3 ./scripts/support/watch-command.py -- "$bin" < "$infile" > /dev/null 2>"$err" || run_exit=$?
    else ASAN_OPTIONS=detect_leaks=1:abort_on_error=0 python3 ./scripts/support/watch-command.py -- "$bin" > /dev/null 2>"$err" || run_exit=$?; fi
    if grep -q "ERROR: AddressSanitizer" "$err"; then
        echo "FAIL running $name: $(grep "ERROR: AddressSanitizer" "$err" | head -1)"
    elif grep -q "LeakSanitizer: detected memory leaks" "$err"; then
        echo "FAIL running $name: $(grep "SUMMARY: AddressSanitizer:" "$err" | head -1 | sed "s/.*SUMMARY: //")"
    elif grep -q "detect_leaks is not supported" "$err"; then
        # LSan unavailable would silently void the leak level of this gate.
        echo "FAIL running $name: LeakSanitizer unavailable on this platform/toolchain"
    elif [ "$run_exit" -ne 0 ]; then
        echo "FAIL running $name: exit=$run_exit"
    else
        echo "RAN $name"
    fi
' sh | progress_results C)
cn=$(printf '%s' "$c_results" | grep -c '^RAN' || true)
cfail=$(printf '%s' "$c_results" | grep -c '^FAIL' || true)
# every run test with an .out MUST reach execution: a worker that bails on a
# compile/instrument/link failure (|| exit 0) would otherwise silently
# vanish from coverage while the level still prints clean.
expected=0
for f in tests/fixtures/run/*.pw; do
    [ -f "tests/fixtures/run/$(basename "$f" .pw).out" ] && expected=$((expected + 1))
done
if [ "$cfail" = 0 ] && [ "$cn" = "$expected" ]; then
    echo "  clean ($cn programs)"
else
    printf '%s\n' "$c_results" | grep '^FAIL' | sed 's/^/  /'
    if [ "$cn" != "$expected" ] && [ "$cfail" = 0 ]; then
        echo "  FAIL: only $cn of $expected run tests reached execution (silent compile/instrument/link losses)"
    fi
    fail=1
fi

for private_profile in call-inference obligation-evidence; do
    if ! PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/frontend/test-private-frontend.py --profile "$private_profile" --mode asan; then
        echo "FAIL $private_profile-private ASan/LSan"
        fail=1
    fi
done

# Internal harnesses whose manifest entry declares this profile: built instrumented and
# run under ASan and LeakSanitizer against their declared results.
if ! PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/test-internal-harnesses.py --asan --out "$TMP/internal-harnesses"; then
    echo "FAIL internal-harnesses ASan/LSan"
    fail=1
fi

# Native hosts of compiler sessions, instrumented: callbacks, execution, lazy JIT.
for callback_mode in "" --execution; do
    if ! PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-compiler-callback.py $callback_mode --asan; then
        echo "FAIL compiler-callback$callback_mode ASan/LSan"
        fail=1
    fi
done
if ! LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-orc-lazy.py --asan; then
    echo "FAIL orc-lazy ASan/LSan"
    fail=1
fi
if ! PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-session-jit.py --asan; then
    echo "FAIL session-jit ASan/LSan"
    fail=1
fi
if ! python3 -B ./tests/tooling/test-thinlto-object.py --llvm-config "$LC" --output-dir "$TMP/thinlto-object" --sanitize-worker; then
    echo "FAIL thinlto-object ASan/LSan"
    fail=1
fi

echo "== D. panic corpus under ASan (abort paths) =="
# detect_leaks stays 0 here: abort() never reaches LSan's exit-time sweep, so
# leak checking on this corpus would be silently vacuous, not strict.
# handle_abort=0 keeps ASan from reporting our INTENTIONAL abort as a crash;
# genuine memory errors before the trap still report (and fail the level).
d_results=$(printf '%s\n' tests/fixtures/panic/*.pw | xargs -P "$JOBS" -n 1 sh -c '
    f="$1"; name=$(basename "$f" .pw)
    [ -f "tests/fixtures/panic/$name.panic" ] || { echo "FAIL $f: missing panic expectation"; exit 0; }
    ll="$TMP/d_$name.ll"; bin="$TMP/d_$name.bin"; err="$TMP/d_$name.err"
    python3 ./scripts/support/watch-command.py -- "$PLEWC" --asan "$f" > "$ll" 2>"$err.compile" || { echo "FAIL compile $f (diagnostic: $err.compile)"; exit 0; }
    python3 ./scripts/support/watch-command.py -- "$OPT" -passes=asan "$ll" -o "$ll.inst.bc" 2>"$err.instrument" || { echo "FAIL instrument $f (diagnostic: $err.instrument)"; exit 0; }
    python3 ./scripts/support/trace-command.py "$err.link.raw" -- "$CLANG" -Xclang -fdebug-pass-manager -mllvm -debug-pass=Executions -fsanitize=address -w "$ll.inst.bc" "$RT_OBJECT" $PLEW_LD -o "$bin" 2>"$err.link" || { echo "FAIL link $f (diagnostic: $err.link)"; exit 0; }
    want=$(cat "tests/fixtures/panic/$name.panic")
    code=0
    # nested sh: drop the reaping shell own "Abort trap" note, keep $err intact.
    sh -c "ASAN_OPTIONS=detect_leaks=0:abort_on_error=0:handle_abort=0 python3 ./scripts/support/watch-command.py -- \"\$1\" >/dev/null 2>\"\$2\"" sh "$bin" "$err" 2>/dev/null || code=$?
    if grep -q "ERROR: AddressSanitizer" "$err"; then
        echo "FAIL running $name: $(grep "ERROR: AddressSanitizer" "$err" | head -1)"
    elif [ "$code" -ne 134 ] || ! grep -qF "$want" "$err"; then
        echo "FAIL running $name: expected SIGABRT + panic text (exit=$code)"
    else
        echo "RAN $name"
    fi
' sh | progress_results D)
dn=$(printf '%s' "$d_results" | grep -c '^RAN' || true)
dfail=$(printf '%s' "$d_results" | grep -c '^FAIL' || true)
dexpected=0
for f in tests/fixtures/panic/*.pw; do
    [ -f "tests/fixtures/panic/$(basename "$f" .pw).panic" ] && dexpected=$((dexpected + 1))
done
if [ "$dfail" = 0 ] && [ "$dn" = "$dexpected" ]; then
    echo "  clean ($dn programs)"
else
    printf '%s\n' "$d_results" | grep '^FAIL' | sed 's/^/  /'
    if [ "$dn" != "$dexpected" ] && [ "$dfail" = 0 ]; then
        echo "  FAIL: only $dn of $dexpected panic tests reached execution (silent compile/instrument/link losses)"
    fi
    fail=1
fi

echo "== E. compiler ownership before optimization =="
if ! python3 -B ./tests/sanitizer/asan-ownership.py --check; then
    fail=1
fi

echo "---"
if [ "$fail" = 0 ]; then echo "ASan gate: PASS (all levels clean)"; else echo "ASan gate: FAIL"; fi
exit $fail
