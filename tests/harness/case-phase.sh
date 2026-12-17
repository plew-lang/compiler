#!/bin/sh
# Production normal-suite case discovery, dispatch and worker entry.
set -e
cd "$(dirname "$0")/../.."
if [ "$1" != --worker ]; then
    phase="$1"
    case "$phase" in
        run|panic|reject) set -- tests/fixtures/"$phase"/*.pw ;;
        part) set -- tests/fixtures/part/*/Main.pw tests/fixtures/part/Main.pw ;;
        partreject) set -- tests/fixtures/partreject/*/Main.pw ;;
        *) echo "unknown normal phase: $phase" >&2; exit 1 ;;
    esac
    exec python3 ./scripts/support/normal-case-dispatch.py "$phase" "$@"
fi
shift
# One process per case runs its steps under the same supervision, with the
# same artifacts and result line (scripts/support/normal_case_worker.py);
# dispatch owns unexpected worker exits and missing/malformed results.
exec python3 -B ./scripts/support/normal_case_worker.py "$@"
