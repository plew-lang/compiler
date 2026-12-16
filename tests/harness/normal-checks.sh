#!/bin/sh
# Independent checks of the normal profile. ./tests/harness/test.sh lists the
# units (--list) and runs them JOBS-wide through xargs beside its case phases;
# each unit runs alone in its own process (normal-checks.sh UNIT) and leaves
# its failures, its passes and two other counters of the summary line and its
# wall seconds in
# $RUNTIME_DIR/checks/UNIT.result. A unit without that file did not finish and
# is a failure of the profile. A unit depends on no other unit and on no case
# phase; checks that share a working directory stay in one unit.
set -e
cd "$(dirname "$0")/../.."
: "${PLEWC:?}" "${LC:?}" "${RUNTIME_DIR:?}"

unit_architecture_gates() {
    # Architecture, diagnostic, and intrinsic contracts retained by the test inventory.
    for gate in \
        tests/compiler/architecture/test-generic-method-canonical-body.sh \
        tests/compiler/architecture/test-loader-no-value-parser-fallback.sh \
        tests/tooling/test-measure-self-compile-input-fingerprint.sh \
        tests/compiler/architecture/test-mid-capture-cell-ownership.sh \
        tests/compiler/codegen/test-mid-core-string-intrinsics.sh \
        tests/compiler/codegen/test-mid-ffi-intrinsics.sh \
        tests/compiler/architecture/test-semantic-closure-body-descriptor.sh \
        tests/compiler/architecture/test-syntax-direct-extern-builder.sh \
        tests/compiler/architecture/test-syntax-direct-impl-builder.sh \
        tests/tooling/test-trace-phase-progress.sh; do
        if sh "./$gate"; then
            :
        else
            fail=$((fail + 1)); failed="$failed $gate"
        fi
    done
}

unit_buffer_capacity() {
    # Checked arithmetic and failure atomicity use bounded native allocation controls.
    if python3 -B ./tests/compiler/codegen/test-buffer-capacity.py --compiler "$PLEWC" --llvm-config "$LC"; then
        :
    else
        fail=$((fail + 1)); failed="$failed buffer-capacity"
    fi
}

unit_standalone_build() {
    # Keep phase tracing composable with both coverage modes used for self-hosting.
    if python3 -B ./tests/tooling/test-standalone-build.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed standalone-build"
    fi
}

unit_direct_object() {
    if python3 -B ./tests/tooling/test-direct-object.py --compiler "$PLEWC" --llvm-config "$LC"; then
        :
    else
        fail=$((fail + 1)); failed="$failed direct-object"
    fi
}

unit_native_build_watch() {
    if python3 -B ./tests/tooling/test-native-build-watch.py; then
        echo "PASS native-build-watch"
    else
        fail=$((fail + 1)); failed="$failed native-build-watch"
    fi
    if python3 -B ./tests/tooling/test-native-orc-watch.py; then
        echo "PASS native-orc-watch"
    else
        fail=$((fail + 1)); failed="$failed native-orc-watch"
    fi
}

unit_orc_native() {
    if LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-orc-native.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed orc-native"
    fi
}

unit_check_command() {
    if python3 -B ./tests/tooling/test-check-command.py --compiler "$PLEWC"; then
        echo "PASS check-command"
    else
        fail=$((fail + 1)); failed="$failed check-command"
    fi
}

unit_source_typing_origin() {
    if python3 -B ./tests/tooling/test-source-typing-origin.py --compiler "$PLEWC" --out "$RUNTIME_DIR/source-typing-origin"; then
        echo "PASS source-typing-origin"
    else
        fail=$((fail + 1)); failed="$failed source-typing-origin"
    fi
}

unit_origin_scripts() {
    # Each script is named by its file so that the registration check finds it.
    for origin_script in \
        tests/tooling/test-named-callable-value-origin.py \
        tests/tooling/test-missing-operator-origin.py \
        tests/tooling/test-opaque-block-origin.py \
        tests/tooling/test-index-requirement-origin.py \
        tests/tooling/test-dynamic-protocol-requirement.py \
        tests/tooling/test-expression-zero-origin.py \
        tests/tooling/test-free-function-ambiguity-origin.py \
        tests/tooling/test-method-ambiguity-origin.py \
        tests/tooling/test-static-member-ambiguity-origin.py \
        tests/tooling/test-inherited-existential-protocol.py \
        tests/tooling/test-loop-transfer-refusal-origin.py \
        tests/tooling/test-qualified-callable-value-origin.py; do
        origin_gate=$(basename "$origin_script" .py); origin_gate=${origin_gate#test-}
        if python3 -B "./$origin_script" --compiler "$PLEWC" --out "$RUNTIME_DIR/$origin_gate"; then
            echo "PASS $origin_gate"
        else
            fail=$((fail + 1)); failed="$failed $origin_gate"
        fi
    done
}

unit_registration() {
    # Every committed test is reached from a profile; the miniature controls of that rule run first.
    # Each violation is a failure of its own, so a new one shows while another is open.
    if python3 -B ./tests/tooling/test-registration.py --self-test > "$RUNTIME_DIR/registration.out"; then
        echo "PASS test-registration"
    else
        cat "$RUNTIME_DIR/registration.out"
        registration_failed=$(sed -n 's/^FAIL //p' "$RUNTIME_DIR/registration.out")
        for n in ${registration_failed:-test-registration(no-result)}; do
            fail=$((fail + 1)); failed="$failed $n"
        done
    fi
}

unit_internal_harness_gate() {
    # The controls of that gate: what the runner reports for each kind of failure, and what the
    # block above counts when a runner stops early.
    if python3 -B ./tests/tooling/test-internal-harness-gate.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed internal-harness-gate"
    fi
}

unit_array_context_failure_domain() {
    # Admission controls on the real CLI: check, AOT and ORC agree on each generated declaration.
    for admission_script in \
        tests/compiler/frontend/test-closure-parameter-admission.py \
        tests/compiler/frontend/test-declaration-labels.py \
        tests/compiler/frontend/test-discovery-membership.py \
        tests/compiler/frontend/test-function-type-label-admission.py \
        tests/compiler/frontend/test-inherited-projection-admission.py \
        tests/compiler/frontend/test-parameter-group-admission.py \
        tests/compiler/frontend/test-projection-member-admission.py \
        tests/compiler/frontend/test-projection-member-controls.py; do
        admission_gate=$(basename "$admission_script" .py); admission_gate=${admission_gate#test-}
        if python3 -B "./$admission_script" --carrier "$PLEWC" --out "$RUNTIME_DIR/$admission_gate"; then
            echo "PASS $admission_gate"
        else
            fail=$((fail + 1)); failed="$failed $admission_gate"
        fi
    done
    if python3 -B ./tests/compiler/frontend/test-array-context-failure-domain.py --carrier "$PLEWC" --output "$RUNTIME_DIR/array-context-failure-domain" --modes check aot orc; then
        echo "PASS array-context-failure-domain"
    else
        fail=$((fail + 1)); failed="$failed array-context-failure-domain"
    fi
}

unit_source_graph_programs() {
    # Whole programs among the committed frontend source graphs, on the real CLI: one result per
    # declared file. A run that ends without naming a failure is itself one.
    if python3 -B ./tests/compiler/frontend/test-source-graph-programs.py --carrier "$PLEWC" --out "$RUNTIME_DIR/source-graph-programs" > "$RUNTIME_DIR/source-graph-programs.out"; then
        echo "PASS source-graph-programs"
    else
        cat "$RUNTIME_DIR/source-graph-programs.out"
        source_graph_failed=$(sed -n 's/^FAIL //p' "$RUNTIME_DIR/source-graph-programs.out")
        for n in ${source_graph_failed:-source-graph-programs(no-result)}; do
            fail=$((fail + 1)); failed="$failed $n"
        done
    fi
}

unit_compiler_failure_channel() {
    # The failure channel between the compiler process and its supervisors.
    if python3 -B ./tests/tooling/test-compiler-failure-channel.py --compiler "$PLEWC" --out "$RUNTIME_DIR/compiler-failure-channel"; then
        echo "PASS compiler-failure-channel"
    else
        fail=$((fail + 1)); failed="$failed compiler-failure-channel"
    fi
    if LLVM_CONFIG="$LC" python3 -B ./tests/tooling/test-failure-channel-values.py --compiler "$PLEWC" --out "$RUNTIME_DIR/failure-channel-values"; then
        :
    else
        fail=$((fail + 1)); failed="$failed failure-channel-values"
    fi
    if python3 -B ./tests/tooling/test-rejection-domains.py --report "$RUNTIME_DIR/rejection-domains/report.json"; then
        :
    else
        fail=$((fail + 1)); failed="$failed rejection-domains"
    fi
}

unit_thinlto_object() {
    if python3 -B ./tests/tooling/test-thinlto-object.py --llvm-config "$LC" --output-dir "$RUNTIME_DIR/thinlto-object" --compiler "$PLEWC"; then
        :
    else
        fail=$((fail + 1)); failed="$failed thinlto-object"
    fi
}

unit_lexical_call_access() {
    # Recording of lexical call access: the positive run and the control that omits the recording.
    if python3 -B ./tests/compiler/frontend/test-lexical-call-access.py --compiler "$PLEWC" --out "$RUNTIME_DIR/lexical-call-access"; then
        :
    else
        fail=$((fail + 1)); failed="$failed lexical-call-access"
    fi
}

unit_program_preparation() {
    # Common preparation returns the diagnostics the CLI prints and links without LLVM.
    # Its output passes through as progress; each failing case is a failure of its own, and a run
    # that does not reach its final line, or whose exit disagrees with its lines, is one more.
    # program-preparation gate: begin
    { python3 -B ./tests/compiler/frontend/test-program-preparation.py --compiler "$PLEWC" --out "$RUNTIME_DIR/program-preparation" || echo "program-preparation: failed"; } | tee "$RUNTIME_DIR/program-preparation.out"
    pfail=0
    for n in $(sed -n 's/^FAIL //p' "$RUNTIME_DIR/program-preparation.out"); do
        pfail=$((pfail + 1)); fail=$((fail + 1)); failed="$failed $n"
    done
    preparation_exit=$(grep -c '^program-preparation: failed$' "$RUNTIME_DIR/program-preparation.out" || true)
    if ! grep -q "^program-preparation: cases=[1-9][0-9]* fail=$pfail\$" "$RUNTIME_DIR/program-preparation.out" \
        || { [ "$pfail" -eq 0 ] && [ "$preparation_exit" -ne 0 ]; } || { [ "$pfail" -ne 0 ] && [ "$preparation_exit" -eq 0 ]; }; then
        fail=$((fail + 1)); failed="$failed program-preparation(incomplete)"
    elif [ "$pfail" -eq 0 ]; then
        echo "PASS program-preparation"
    fi
    # program-preparation gate: end
}

unit_mid_return_transfer() {
    # Returned values through the optimized link: the run fixtures of return transfer at -O2 and
    # the buffer wrapper of a returned byte array.
    if python3 -B ./tests/compiler/codegen/test-mid-return-transfer.py --compiler "$PLEWC" --output "$RUNTIME_DIR/mid-return-transfer"; then
        echo "PASS mid-return-transfer"
    else
        fail=$((fail + 1)); failed="$failed mid-return-transfer"
    fi
}

unit_compiler_callback() {
    # Compiler sessions driven from a native host: callbacks, execution, global modules, lazy JIT.
    for callback_mode in "" --execution; do
        if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-compiler-callback.py $callback_mode; then
            :
        else
            fail=$((fail + 1)); failed="$failed compiler-callback$callback_mode"
        fi
    done
    # One harness build serves the four global module modes; each mode has its own result line.
    { PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-global-modules.py || :; } | tee "$RUNTIME_DIR/global-modules.out"
    for global_mode in "" --requested --synthetic --exposed; do
        grep -qx "PASS global-modules$global_mode" "$RUNTIME_DIR/global-modules.out" || { fail=$((fail + 1)); failed="$failed global-modules$global_mode"; }
    done
    if LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-orc-lazy.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed orc-lazy"
    fi
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-session-jit.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed session-jit"
    fi
}

unit_module_cycle_diagnostics() {
    if python3 -B ./tests/tooling/test-module-cycle-diagnostics.py --compiler "$PLEWC"; then
        echo "PASS module-cycle-diagnostics"
    else
        fail=$((fail + 1)); failed="$failed module-cycle-diagnostics"
    fi
}

unit_match_diagnostics() {
    if python3 -B ./tests/tooling/test-match-diagnostics.py --compiler "$PLEWC"; then
        echo "PASS match-diagnostics"
    else
        fail=$((fail + 1)); failed="$failed match-diagnostics"
    fi
}

unit_unreachable_diagnostics() {
    if python3 -B ./tests/tooling/test-unreachable-diagnostics.py --compiler "$PLEWC"; then
        echo "PASS unreachable-diagnostics"
    else
        fail=$((fail + 1)); failed="$failed unreachable-diagnostics"
    fi
}

unit_cli_options() {
    if sh ./tests/tooling/test-cli-options.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed cli-options"
    fi
}

unit_lazy_cli() {
    if PLEWC="$PLEWC" python3 -B ./tests/tooling/test-lazy-cli.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed lazy-cli"
    fi
}

unit_self_host_measurement() {
    if sh ./tests/tooling/test-self-host-measurement.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed self-host-measurement"
    fi
}

unit_final_call_evaluation_plan() {
    if sh ./tests/compiler/architecture/test-final-call-evaluation-plan.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed final-call-evaluation-plan"
    fi
}

unit_call_template_scalar_storage() {
    if sh ./tests/compiler/architecture/test-call-template-scalar-storage.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed call-template-scalar-storage"
    fi
}

unit_mid_entropy() {
    # Call results consume the type of their frozen semantic call site.

    # Inferred storage uses the frozen result, including scoped match payloads.

    # Static view values must retain their type facet through Mid.

    # Loop patterns lower to ordinary owned elements and field bindings.

    # Raw external symbols and bundled runtime targets retain distinct identities.

    # Reference cell control preserves borrowed inputs and owned results.

    # OS entropy has a declaration-owned closed runtime target.
    if sh ./tests/compiler/codegen/test-mid-entropy.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-entropy"
    fi
}

unit_mid_strong_cell() {
    # Self field layout is selected without rewriting its nominal parameter type.

    # A construction retains its nominal owner beside unrelated lexical binders.

    # Synthetic deinitializers retain the declared receiver TypeTerm.

    # Unit results must remain distinct from missing call-result type facts.

    # Lifetime output alone must not pass through a legacy caller unnoticed.

    # Heap-copy ownership tests must exercise Mid rather than legacy lowering.

    # A receiverless call still owns a canonical `None` receiver row. The row is
    # not an operand and must not become a synthetic move during verification.

    # Read-only receivers accept constants under the same operand contract as
    # ordinary borrowed arguments, without granting a writable or movable place.

    # An `inout self` call must carry the writable receiver place through
    # canonical Mid, not fall back to the AST emitter because its ABI is by
    # pointer.

    # Indexing a temporary's field keeps its owner in the ordinary Mid scope.

    # A free call receiving an `inout` struct field must retain that precise
    # writable place through Mid's call terminator, including from return position.

    # A receiver reached through field then index projections must preserve that
    # exact writable place. The surrounding factory-heavy main is intentionally
    # outside this gate; only the isolated mutating helper is the Mid boundary.

    if sh ./tests/compiler/codegen/test-mid-strong-cell.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-strong-cell"
    fi
}

unit_mid_reference_read() {
    if sh ./tests/compiler/codegen/test-mid-reference-read.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-reference-read"
    fi
}

unit_mid_reference_write() {
    if sh ./tests/compiler/codegen/test-mid-reference-write.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-reference-write"
    fi
}

unit_ready_local_plan_owner() {
    # Conversion runtime tests must not silently exercise a legacy boundary.

    # A direct struct field store is physical Mid Place storage, not an index
    # access/writeback. Keep its ownership drop/store path out of legacy lowering.

    # Moving a unique value into a freshly constructed aggregate is an ordinary
    # Mid ownership transfer, never a reason to fall back to legacy lowering.

    # Global places are declaration-target addresses, not legacy seeded locals.
    # Keep reads, mutable replacement, and global initializer provenance on the
    # Mid migration gate once every consumer can interpret that root directly.

    # Global initializers are executable source bodies.  They must use the same
    # frozen Mid/call facts as functions rather than merely allowing functions to
    # read a legacy-initialized global address.

    # Mid must retain the semantic reason when an assignment target is not a
    # physical place. This gate is source-structural while fresh candidates cannot
    # yet collect the resulting coverage rows.
    if python3 -B ./tests/compiler/architecture/test-ready-local-plan.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed ready-local-plan-owner"
    fi
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-ready-local-plan.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed ready-local-plan-private"
    fi
    if python3 -B ./tests/compiler/architecture/test-ready-closure-plan.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed ready-closure-plan-owner"
    fi
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-ready-closure-plan.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed ready-closure-plan-private"
    fi
    if python3 -B ./tests/compiler/architecture/test-ready-witness-plan.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed ready-witness-plan-owner"
    fi
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-ready-witness-plan.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed ready-witness-plan-private"
    fi
    if python3 -B ./tests/compiler/architecture/test-ready-async-plan.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed ready-async-plan-owner"
    fi
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-ready-async-plan.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed ready-async-plan-private"
    fi
}

unit_async_forwarding_activation() {
    if PLEWC="$PLEWC" python3 -B ./tests/compiler/codegen/test-async-forwarding-activation.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed async-forwarding-activation"
    fi
}

unit_source_entry_abi() {
    if LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-source-entry-abi.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed source-entry-abi"
    fi
    if python3 -B ./tests/compiler/architecture/test-retired-value-abi.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed retired-value-abi"
    fi
    if python3 -B ./tests/compiler/architecture/test-completed-program-protocol.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed completed-program-protocol"
    fi
    if python3 -B ./tests/compiler/architecture/test-completed-c-private-protocol.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed completed-c-private-protocol"
    fi
    if python3 -B ./tests/compiler/architecture/test-completed-async-protocol.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed completed-async-protocol"
    fi
    if python3 -B ./tests/compiler/architecture/test-completed-glue-protocol.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed completed-glue-protocol"
    fi
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-ownership-glue.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed ownership-glue-private"
    fi
    if python3 -B ./tests/compiler/architecture/test-completed-witness-protocol.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed completed-witness-protocol"
    fi
}

unit_completed_closure_protocol() {
    if python3 -B ./tests/compiler/architecture/test-completed-closure-protocol.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed completed-closure-protocol"
    fi
}

unit_typed_value_roundtrip() {
    if python3 -B ./tests/compiler/architecture/test-typed-value-roundtrip.py; then
        pass=$((pass + 1))
    else
        fail=$((fail + 1)); failed="$failed typed-value-roundtrip"
    fi
    if python3 -B ./tests/compiler/architecture/test-physical-signature-owner.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed physical-signature-owner"
    fi
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-physical-signature.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed physical-signature"
    fi
}

unit_frontend_input_boundary() {
    if python3 -B ./tests/compiler/architecture/test-frontend-input-boundary.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed frontend-input-boundary"
    fi
}

unit_mid_assign_diagnostics() {
    if sh ./tests/compiler/architecture/test-mid-assign-diagnostics.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-assign-diagnostics"
    fi
    if sh ./tests/compiler/architecture/test-mid-operand-diagnostics.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-operand-diagnostics"
    fi
}

unit_mid_canonical_production() {
    # Entry and ordinary functions must both consume the frozen canonical body.
    # This guards the architectural one-way boundary independently of fixture
    # execution, which is temporarily unavailable for fresh WIP candidates.
    if sh ./tests/compiler/codegen/test-mid-canonical-production.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-canonical-production"
    fi
}

unit_mid_trivial_drop() {
    # Runtime output cannot reveal dead cleanup loads in unoptimized LLVM.
    if python3 ./tests/compiler/codegen/test-mid-trivial-drop.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-trivial-drop"
    fi
}

unit_syntax_direct_builder() {
    # The compiler parser must not hide the old value-AST → freeze path behind the
    # immutable syntax arena.  This is a structural complement to the runtime
    # SyntaxFile accessor corpus.
    if sh ./tests/compiler/architecture/test-syntax-direct-builder.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed syntax-direct-builder"
    fi
}

unit_syntax_value_materializer() {
    # Macro-facing value APIs are adapters over the same direct SyntaxFile parser;
    # this prevents a second recursive-descent parser from surviving behind a
    # compatible TopItemAst / ExprAst result.
    if sh ./tests/compiler/architecture/test-syntax-value-materializer.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed syntax-value-materializer"
    fi
}

unit_normal_compiler_no_macro_parser_root() {
    # The macro value parser is a public explicit boundary, not an ambient normal
    # compiler dependency.  Keep its endpoints out of normal compiler imports so
    # self-hosted generic codegen cannot root their bodies accidentally.
    if sh ./tests/compiler/architecture/test-normal-compiler-no-macro-parser-root.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed normal-compiler-no-macro-parser-root"
    fi
}

unit_mid_canonical_conversion() {
    # Frozen conversion facts must stay canonical all the way through LLVM
    # lowering; a draft proof thaw here would reintroduce the migration bridge.
    if sh ./tests/compiler/architecture/test-mid-canonical-conversion.sh; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-canonical-conversion"
    fi
}

unit_existential_mid_bodies() {
    # --- Mid migration coverage: `--emit-mid-coverage` is observational, while
    if python3 ./tests/compiler/codegen/test-existential-mid-bodies.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed existential-mid-bodies"
    fi
}

unit_final_await_facts() {
    if python3 ./tests/compiler/codegen/test-final-await-facts.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed final-await-facts"
    fi
}

unit_final_enum_ownership() {
    if python3 ./tests/compiler/architecture/test-final-enum-ownership.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed final-enum-ownership"
    fi
}

unit_bounds_lowering() {
    if python3 ./tests/compiler/codegen/test-bounds-lowering.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed bounds-lowering"
    fi
}

unit_capture_limit_registration() {
    if python3 -B ./tests/tooling/test-capture-limit-registration.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed capture-limit-registration"
    fi
}

unit_closure_capture_limits() {
    if python3 -B ./tests/compiler/frontend/test-closure-capture-limits.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed closure-capture-limits"
    fi
}

unit_provided_source_endpoints_private() {
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/frontend/test-private-frontend.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed provided-source-endpoints-private"
    fi
}

unit_private_frontend() {
    for private_profile in call-inference obligation-evidence; do
        if ! PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/frontend/test-private-frontend.py --profile "$private_profile"; then
            fail=$((fail + 1)); failed="$failed $private_profile-private"
        fi
    done
}

unit_existential_interfaces_private() {
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/frontend/test-existential-interfaces.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed existential-interfaces-private"
    fi
}

unit_existential_witnesses_private() {
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/frontend/test-existential-witnesses.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed existential-witnesses-private"
    fi
}

unit_mid_statement_append_private() {
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-mid-statement-append.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed mid-statement-append-private"
    fi
}

unit_direct_array_classifier_private() {
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-direct-array-classifier.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed direct-array-classifier-private"
    fi
}

unit_existential_mid_signature_private() {
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-existential-mid-signature.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed existential-mid-signature-private"
    fi
}

unit_existential_endpoint_preflight_private() {
    if PLEWC="$PLEWC" LLVM_CONFIG="$LC" python3 -B ./tests/compiler/codegen/test-existential-endpoint-preflight.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed existential-endpoint-preflight-private"
    fi
}

unit_expose() {
    if python3 ./tests/compiler/codegen/test-expose.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed expose"
    fi
}

unit_value_abi() {
    if python3 ./tests/compiler/codegen/test-value-abi.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed value-abi"
    fi
}

unit_closure_environment_mid() {
    if python3 ./tests/compiler/codegen/test-closure-environment-mid.py; then
        :
    else
        fail=$((fail + 1)); failed="$failed closure-environment-mid"
    fi
}

unit_mid_coverage() {
    # `--require-mid` is the fail-closed gate over exactly the same frozen body
    # instances.  This deliberately does not pin a permanent legacy fallback: as
    # the corpus reaches zero coverage the expected gate result changes from 1 to
    # 0, but disagreement or unstructured output is always a failure.
    mid_coverage_results=$(python3 ./tests/compiler/codegen/test-mid-coverage.py || echo "FAIL mid-coverage")
    mcpass=$(printf '%s\n' "$mid_coverage_results" | grep -c '^PASS' || true)
    for n in $(printf '%s\n' "$mid_coverage_results" | sed -n 's/^FAIL //p'); do
        fail=$((fail + 1)); failed="$failed $n"
    done
}

unit_mid_borrowed_read_receiver() {
    # A normal method receiver is a guaranteed (+0) borrow, not a `Copy` merely
    # because the ABI passes its representation by value. Runtime output alone
    # cannot distinguish the two: copying Array storage makes the later append
    # CoW, yet still prints 34. The literal 34 identifies this fixture's one
    # source-level append call without pinning generated function ids; its
    # enclosing function must contain no raw-buffer retain from either count()
    # receiver. The old Mid lowering has two such retains and this is therefore a
    # real red gate for the CallResolution passing contract.
    mid_borrowed_read_receiver_results=$(
        source="tests/fixtures/run/mid_borrowed_read_receiver_cfg_lowering.pw"
        ll="/tmp/t_mid_borrowed_read_receiver_$$.ll"
        if ! "$PLEWC" --emit-mid-coverage "$source" >"$ll" 2>/dev/null; then
            echo "FAIL mid-borrowed-read-receiver(emit)"; exit 0
        fi
        if awk '
            /^define / { inside=1; retain=0; marker=0 }
            inside && /call void @plew_rawbuf_retain/ { retain=1 }
            inside && /, i64 34\)/ { marker=1 }
            /^}/ {
                if (inside && marker) { seen=1; if (retain) bad=1 }
                inside=0
            }
            END { exit !(seen && !bad) }
        ' "$ll"; then
            echo "PASS mid-borrowed-read-receiver"
        else
            echo "FAIL mid-borrowed-read-receiver(owned-read)"
        fi
    )
    mbrrpass=$(printf '%s\n' "$mid_borrowed_read_receiver_results" | grep -c '^PASS' || true)
    for n in $(printf '%s\n' "$mid_borrowed_read_receiver_results" | sed -n 's/^FAIL //p'); do
        fail=$((fail + 1)); failed="$failed $n"
    done
}

UNITS="architecture_gates buffer_capacity standalone_build direct_object native_build_watch orc_native check_command source_typing_origin origin_scripts registration internal_harness_gate array_context_failure_domain source_graph_programs compiler_failure_channel thinlto_object lexical_call_access program_preparation mid_return_transfer compiler_callback module_cycle_diagnostics match_diagnostics unreachable_diagnostics cli_options lazy_cli self_host_measurement final_call_evaluation_plan call_template_scalar_storage mid_entropy mid_strong_cell mid_reference_read mid_reference_write ready_local_plan_owner async_forwarding_activation source_entry_abi completed_closure_protocol typed_value_roundtrip frontend_input_boundary mid_assign_diagnostics mid_canonical_production mid_trivial_drop syntax_direct_builder syntax_value_materializer normal_compiler_no_macro_parser_root mid_canonical_conversion existential_mid_bodies final_await_facts final_enum_ownership bounds_lowering capture_limit_registration closure_capture_limits provided_source_endpoints_private private_frontend existential_interfaces_private existential_witnesses_private mid_statement_append_private direct_array_classifier_private existential_mid_signature_private existential_endpoint_preflight_private expose value_abi closure_environment_mid mid_coverage mid_borrowed_read_receiver"
if [ "$1" = --list ]; then
    for unit in $UNITS; do echo "$unit"; done
    exit 0
fi
case " $UNITS " in *" $1 "*) ;; *) echo "normal-checks: unknown unit $1" >&2; exit 2 ;; esac
fail=0; failed=""; pass=0; mcpass=""; mbrrpass=""
started=$(date +%s)
"unit_$1"
result="$RUNTIME_DIR/checks/$1.result"
printf '%s\n%s\n%s\n%s\n%s\n%s\n' "$fail" "$failed" "$pass" "$mcpass" "$mbrrpass" "$(( $(date +%s) - started ))" > "$result.tmp"
mv "$result.tmp" "$result"
