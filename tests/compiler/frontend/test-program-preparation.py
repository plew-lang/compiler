#!/usr/bin/env python3
"""Common-preparation boundary probe; see this directory README."""
from pathlib import Path
import subprocess,sys,json,os
import argparse
parser=argparse.ArgumentParser(description="Verify semantic preparation without linking LLVM")
parser.add_argument('--compiler', type=Path, required=True)
parser.add_argument('--out', type=Path, required=True)
args=parser.parse_args()
c=Path(__file__).resolve().parents[3];out=args.out.resolve();out.mkdir(parents=True,exist_ok=False);carrier=args.compiler.absolute()
sys.path.insert(0,str(c/'scripts/support'));from clang_environment import apply
apply();watch=[sys.executable,'-B',str(c/'scripts/support/watch-command.py'),'--']
# One program holds the four probes (PreparationTests.pw); its first argument names one.
# It is built once at -O0 (com-k76d: 110 s in all against 176 s at -O2, whose build is
# single-threaded) and linked as the internal harness gate links a combined program: its
# machine passes, logged under --out, are the progress the supervisor needs.
program=Path(__file__).with_name('PreparationTests.pw')
import llvm_link,native_build
clang=llvm_link.selected_clang(os.environ.get('LLVM_CONFIG','/opt/homebrew/opt/llvm/bin/llvm-config'))
def stage(name,command,**options):native_build.logged(command,stdout_path=options.pop('output',out/(name+'.stdout')),stderr_path=out/(name+'.stderr'),trace_log=out/(name+'.trace.log'),cwd=c,**options)
stage('runtime',[carrier,'--runtime'],output=out/'runtime.c')
stage('compile',[carrier,'--trace-phases',program],output=out/'check.ll')
stage('link',[clang,'-O0','-w','-mllvm','-debug-pass=Executions',out/'check.ll',out/'runtime.c','-o',out/'check'],clang=True)
(out/'std').symlink_to(c/'std',target_is_directory=True)
results=[]
# The probe analyses a caller-owned Comp. An owned projection refusal is located at its
# retained occurrence; the caller-owned one keeps the declaration start (commit dc6c0974b:
# "Raw legacy location behavior is unchanged").
raw_lines={'assoc_type_projection_unknown_assoc':(13,1)}
def raw(name,stderr):
 if name not in raw_lines:return stderr
 owned,caller=(f':{line}: '.encode() for line in raw_lines[name])
 assert stderr.count(owned)==1,(name,stderr)
 return stderr.replace(owned,caller)
cases=[('run','cow_struct'),('run','async_match'),('run','closure_return_boundaries'),('reject','unicode_escape_out_of_range'),('reject','unicode_escape_surrogate'),('reject', 'value_match_no_give'),('reject', 'value_if_no_give'),('reject', 'record_destructure_missing_field'),('reject', 'record_destructure_dup_field'),('reject', 'struct_destructure_missing_field'),('reject', 'struct_destructure_partial'),('reject', 'struct_destructure_type_mismatch'),('reject', 'for_destructure_mismatch'),('reject', 'match_pattern_dup_field'),('reject', 'dict_empty_array_literal'),('reject', 'float_literal_to_int'),('reject', 'array_literal_heterogeneous'),('reject', 'dict_literal_value_type'),('reject', 'compound_assign_literal_out_of_range'),('reject', 'record_constructor_literal_overflow'),('reject', 'generic_body_const_range'),('reject','any_nested_self_input'),('reject', 'duplicate_struct_field'),('reject', 'duplicate_param_label'),('reject', 'duplicate_type_name_struct_enum'),('reject', 'unique_copy'),('reject', 'unique_field_copy'),('reject', 'any_sendable_generic_missing_trait'),('reject', 'access_candidates_private'),('reject', 'any_is_not_static_bound_proof'),('reject', 'factory_gate_same_module'),('reject', 'member_private_method'),('reject', 'arrow_private_field_write'),('reject', 'duplicate_function'),('reject', 'extension_generic_concrete_overload'),('reject', 'extern_c_function_collides_with_function'),('reject','match_literal_no_wildcard'),('reject', 'trait_witness_overload_ambiguous_literal'),('reject', 'assoc_type_projection_parameterized_trait_omitted'),('reject', 'assoc_type_projection_short_ambiguous'),('reject', 'assoc_type_projection_short_no_source'),('reject', 'dup_type_param_fn'),('reject', 'dup_type_param_struct'),('reject', 'assoc_type_projection_source_not_conform'),('reject', 'assoc_type_projection_unknown_assoc'),('reject','borrow_inout_argument'),('reject','receiver_read_inout_overlap'),('reject','receiver_read_inout_global'),('reject','missing_return'),('reject','move_fn_copyable'),('reject','deinit_on_non_unique'),('reject','unique_enum_deinit'),('reject','coalesce_removed'),('partreject','partfreefn/Main'),('reject','unique_field_not_unique'),('reject','enum_unique_payload_nomark'),('reject','array_unique'),('reject','generic_unique_arg'),('reject','any_unbound_assoc'),('reject','any_parameterized_trait'),('partreject','traitprovidedexternalimpl/Main'),('partreject','traitsubjectowner_aowner/Main'),('partreject','import_same_local_name/Main'),('partreject','importcycle/Main'),('partreject','crossmoduleprivate/Main'),('reject','eprint_not_imported'),('partreject','partmissing/Main'),('partreject','partdiamond/Main'),('partreject','phantomdep/Main'),('partreject', 'publicapiclosure/Main'),('partreject', 'publicapiclosure_assocbinding/Main'),('partreject', 'publicapiclosure_global/Main'),('partreject', 'publicapiclosure_public_field/Main'),('partreject', 'publicapiclosure_pkg_alias/Main'),('partreject', 'publicapiclosure_pkg_internal/Main'),('partreject', 'publicapiclosure_same_name/Main'),('partreject', 'publicapiclosure_trait_alias/Main'),('genreject','derive_hash_missing_import/App'),('genreject','derive_eq_missing_import/App'),('reject','async_borrow_param'),('reject','async_inout_param'),('reject','unique_param_no_mode'),('reject','generic_unique_param_no_mode'),('reject','copyable_borrow'),('reject','copyable_move'),('reject', 'trait_incomplete'),('reject', 'conform_unknown_trait'),('reject', 'supertrait_unmet'),('reject', 'via_missing_target'),('reject', 'field_default_refs_field'),('reject', 'field_default_refs_self'),('reject', 'param_default_refs_param'),('reject', 'param_default_refs_self'),('reject', 'field_default_await'),('reject', 'field_default_await_match_expr'),('reject', 'default_arg_await'),('reject', 'default_arg_await_match_expr'),('reject', 'match_unknown_field'),('reject', 'trait_subject_cycle_argument_bare'),('reject', 'trait_subject_cycle_argument_change_grows'),('reject', 'trait_subject_cycle_bare'),('reject', 'trait_subject_cycle_bare_self'),('reject', 'trait_subject_cycle_extension_bundle'),('reject', 'trait_subject_cycle_extension_generic_bundle'),('reject', 'trait_subject_cycle_extension_receiver_irrelevant'),('reject', 'trait_subject_cycle_extension_self'),('reject', 'trait_subject_cycle_extension_stacked'),('reject', 'trait_subject_cycle_extension_with_bare'),('reject', 'trait_subject_cycle_generic_active_view'),('reject', 'trait_subject_cycle_generic_bare'),('reject', 'trait_subject_cycle_generic_duplicate_binder'),('reject', 'trait_subject_cycle_generic_edge_reuse'),('reject', 'trait_subject_cycle_generic_growth'),('reject', 'trait_subject_cycle_generic_nested_bare'),('reject', 'trait_subject_cycle_generic_nested_type_view'),('reject', 'trait_subject_cycle_generic_record_binder_duplicate'),('reject', 'trait_subject_cycle_generic_specialized_bare'),('reject', 'trait_subject_cycle_generic_tuple_growth'),('reject', 'trait_subject_cycle_indirect_bare'),('reject', 'trait_subject_cycle_projection_argument_growth'),('reject', 'trait_subject_cycle_projection_binder_duplicate'),('reject', 'trait_subject_cycle_projection_receiver_generic_exact'),('reject', 'trait_subject_cycle_source_set_type_view'),('partreject', 'trait_subject_cycle_extension_crossmodule/Main')]
def one(kind,name):
 source=c/f'tests/fixtures/{kind}/{name}.pw'; expected=0 if kind=='run' else 1
 flags=['--gen'] if kind=='genreject' else []
 result=subprocess.run([*watch,str(out/'check'),'PreparedProgram',*flags,str(source)],cwd=c,capture_output=True)
 assert result.returncode==expected,(name,result.stderr)
 if expected:
  reference=subprocess.run([*watch,str(carrier),*flags,str(source)],cwd=c,capture_output=True)
  assert result.stderr==raw(name,reference.stderr),(name,result.stderr,reference.stderr)
 else:assert result.stdout==b'prepared\n',result.stdout
 if expected:
  returning=subprocess.run([*watch,str(out/'check'),'PreparedProgram','--return-gen-failure' if kind=='genreject' else '--return-failure',str(source)],cwd=c,capture_output=True)
  assert returning.returncode==0,(name,returning.returncode,returning.stderr)
  assert returning.stdout==b'returned\n',returning.stdout
  assert returning.stderr==raw(name,reference.stderr),(name,returning.stderr,reference.stderr)
 return result.returncode
# Every case runs; a failing one is named and the script fails after the last section.
failed=[]
for kind,name in cases:
 try:code=one(kind,name)
 except AssertionError as error:failed.append(name);print('FAIL program-preparation/'+name,flush=True);print(repr(error)[:2000],file=sys.stderr,flush=True);continue
 results.append({'case':name,'exit':code});print('PASS',name,flush=True)
deps=subprocess.check_output(['/usr/bin/otool','-L',str(out/'check')],text=True)
assert 'LLVM' not in deps,deps

# Explicit requests must ignore the CLI environment and remain independent.
result=subprocess.run([*watch,str(out/'check'),'FrontendInputs','/nonexistent/ignored.pw'],input=b'invalid source input',capture_output=True)
assert result.returncode==0,(result.returncode,result.stderr)
assert result.stdout==Path(__file__).with_name('FrontendInputs.out').read_bytes(),result.stdout
print('PASS explicit frontend inputs',flush=True)
(out/'inputs-results.json').write_text(json.dumps({'status':'passed','dependencies':deps},indent=2))
# Rendering a structured diagnostic must not exit the host process.
result=subprocess.run([*watch,str(out/'check'),'DiagnosticValues'],capture_output=True)
assert result.returncode==0,(result.returncode,result.stderr)
assert result.stdout==Path(__file__).with_name('DiagnosticValues.out').read_bytes(),result.stdout
assert result.stderr==Path(__file__).with_name('DiagnosticValues.err').read_bytes(),result.stderr
print('PASS returning diagnostic rendering',flush=True)
# Literal decoding reports semantic failures without terminating its caller.
result=subprocess.run([*watch,str(out/'check'),'StringLiteralValues'],capture_output=True)
assert result.returncode==0,(result.returncode,result.stderr)
assert result.stdout==Path(__file__).with_name('StringLiteralValues.out').read_bytes(),result.stdout
assert result.stderr==b'',result.stderr
print('PASS returning string literal decoding',flush=True)
(out/'results.json').write_text(json.dumps({'status':'failed' if failed else 'passed','cases':results,'failed':failed,'dependencies':deps},indent=2))
# The last line says every section ran; the normal harness requires it.
print(f'program-preparation: cases={len(cases)} fail={len(failed)}',flush=True)
sys.exit(1 if failed else 0)
