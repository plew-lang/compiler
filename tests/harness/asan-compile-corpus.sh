#!/bin/sh
# Internal A/B stage, supervised by asan-schedule.py.
set -eu
cd "$(dirname "$0")/../.."
JOBS="${PLEW_TEST_JOBS:?}"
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
echo "== A. self-compile under ASan =="
if ! python3 ./scripts/support/trace-command.py "$TMP/self.err" -- ./plewc_asan --trace-phases src/_.pw > /dev/null; then
    if grep -q "ERROR: AddressSanitizer" "$TMP/self.err"; then
        echo "  FAIL self-compile:"; grep -A3 "ERROR: AddressSanitizer" "$TMP/self.err" | head -8
    else
        # a non-ASan failure (crash, reject) must not read as clean.
        echo "  FAIL self-compile (non-ASan):"; head -3 "$TMP/self.err" | sed 's/^/  /'
    fi
    fail=1
fi
[ "$fail" = 0 ] && echo "  clean"

echo "== B. compile corpus under ASan =="
# The run fixtures that import compiler modules are the test functions of
# tests/compiler/run/Tests.pw: one compile of that program takes all of them.
b_corpus() { printf '%s\n' tests/fixtures/run/*.pw tests/fixtures/reject/*.pw tests/fixtures/panic/*.pw tests/compiler/run/Tests.pw; }
b_results=$(b_corpus | xargs -P "$JOBS" -n 1 sh -c '
    f="$1"; err="$TMP/b_$(printf "%s" "$f" | tr "/" "_").err"
    compile_exit=0
    expected_exit=0
    case "$f" in tests/fixtures/reject/*) expected_exit=1 ;; esac
    if [ "$expected_exit" -eq 1 ]; then
        # The checker requires the raw compiler status1 and private source
        # domain; trace supervision remains outside the descriptor owner.
        python3 ./scripts/support/trace-command.py "$err" -- python3 ./scripts/support/compiler_failure_result.py --require-source-rejection -- ./plewc_asan --trace-phases "$f" > /dev/null || compile_exit=$?
    else
        python3 ./scripts/support/trace-command.py "$err" -- ./plewc_asan --trace-phases "$f" > /dev/null || compile_exit=$?
    fi
    if grep -Eq "ERROR: (Address|Leak)Sanitizer|AddressSanitizer:DEADLYSIGNAL" "$err"; then
        echo "FAIL compiling $f: $(grep "ERROR: AddressSanitizer" "$err" | head -1)"
    elif [ "$compile_exit" -ne 0 ]; then
        echo "FAIL compiling $f: expected successful compilation/rejection assertion, got=$compile_exit"
    elif [ "$expected_exit" -eq 1 ] && ! grep -q "^plewc: error:" "$err"; then
        echo "FAIL compiling $f: missing rejection diagnostic"
    else
        echo "RAN $f"
    fi
' sh | progress_results B)
bfail=$(printf '%s' "$b_results" | grep -c '^FAIL' || true)
bn=$(printf '%s\n' "$b_results" | grep -c '^RAN' || true)
bexpected=$(b_corpus | wc -l | tr -d ' ')
if [ "$bfail" = 0 ] && [ "$bn" = "$bexpected" ]; then
    echo "  clean ($bn files)"
else
    echo "  completed $bn/$bexpected successful compilations"
    printf '%s\n' "$b_results" | sed 's/^/  /'
    fail=1
fi

# Implementation restrictions are not source rejections. Keep these controls
# under the ASan compiler, outside the Source-only fixture corpus above.
# The checker refuses an existing output directory, and $TMP persists
# between gate runs.
rm -rf "$TMP/capture-limits"
if PLEWC=./plewc_asan python3 -B ./tests/compiler/frontend/test-closure-capture-limits.py --out "$TMP/capture-limits" --progress; then
    :
else
    echo "FAIL closure-capture-limits"
    fail=1
fi

for private_profile in call-inference obligation-evidence; do
    if ! PLEWC=./plewc_asan python3 -B ./tests/compiler/frontend/test-private-frontend.py --profile "$private_profile" --mode compile-only; then
        echo "FAIL $private_profile-private compile"
        fail=1
    fi
done

exit "$fail"
