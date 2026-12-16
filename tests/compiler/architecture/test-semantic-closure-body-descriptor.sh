#!/bin/sh
# A closure body is a normal semantic body with an environment ABI, not an
# LLVM-side re-parse of Expr.Closure. Keep every body-navigation and ABI fact
# needed by the Mid builder in the frontend-owned descriptor and sealed header.
set -eu
cd "$(dirname "$0")/../../.."

require() {
    if ! grep -F "$1" "$2" >/dev/null; then
        echo "FAIL missing $1 in $2" >&2
        exit 1
    fi
}

require 'pub struct SemanticClosureParameter' src/Ir.pw
require 'pub val bindingTarget: U64 = 0U64' src/Ir.pw
require 'pub val bodyBlock: U64 = 0U64' src/Ir.pw
require 'pub val parameters: Array[SemanticClosureParameter] = []' src/Ir.pw
require 'pub val hasReturn: Bool = false' src/Ir.pw
require 'pub val returnTypeTerm: U64 = 0U64' src/Ir.pw
require 'Expr.Closure' src/Codegen/Mono/Call.pw
require 'SemanticClosureParameter bindingTarget=parameter.nameStart' src/Codegen/Mono/Call.pw
require 'parameters=frozenParameters' src/Codegen/Mono/Call.pw
require 'bodyBlock=body' src/Codegen/Mono/Call.pw
# A closure body is lexically inside its enclosing generic body. Its synthetic
# body key distinguishes call rows, but it must retain the enclosing instance
# environment which grounds the captured type terms and body templates.
# Demand preparation reconstructs this environment from the registered
# instance, rather than retaining an enclosing Cursor. The executable
# tests/compiler/run/FinalClosureDemand.pw checks generic capture/result types and calls.
require 'self.cur.bodyEnvironment = instance.environment' src/Codegen/Mono/Call.pw
require 'pub val declarationIndex: U64 = 0U64' src/Ir.pw
require 'return self.scanFinalClosureBody(bodyId: bodyId)' src/Codegen/Mono/Call.pw
# The synthetic closure body is a real frontend BodyInstance before its calls
# are scanned, so its frozen CallTemplates have the same authoritative owner
# that Mid later uses through bodyKey.
require 'val closureBodyId = self.currentBodyInstanceId()' src/Codegen/Mono/Call.pw
require 'self.cur.bodyId = closureBodyId' src/Codegen/Mono/Call.pw
# The Mid closure-body builder consumes the sealed header and frozen captures; it must not
# reopen Expr.Closure. Environment-bound captures are usable inside a closure
# but are not lexical owners of the environment's value/cell.
require 'buildParametricMidClosureBody' src/Mid/Build.pw
require 'c.preparedClosureSemanticFacts(closure: closure)' src/Mid/Build.pw
require 'facts.functionSignature()' src/Mid/Build.pw
require 'signature.parameters' src/Mid/Build.pw
require 'closure.captures' src/Mid/Build.pw
require 'closure.bodyBlock' src/Mid/Build.pw
require 'blockId: signature.block' src/Mid/Build.pw
require 'if declaration.isBorrowed || declaration.isInout { }' src/Mid/Drop.pw
# A Mid body owns its ABI return contract. Synthetic closure body keys are not
# Func indices, so shared return lowering must never rediscover a return type
# through arena.funcs[sourceFunction].
require 'pub mut val returnTypeTerm: U64 = 0U64' src/Mid/Build.pw
require 'typeTerm=state.returnTypeTerm' src/Mid/Build.pw
# Closure construction registers exactly one parametric body in the canonical
# arena. LLVM will later instantiate that registered body; it must not create
# an ad-hoc body by walking the AST.
require 'pub struct MidClosureBody' src/Mid/Ir.pw
require 'pub mut val closureBodies: Array[MidClosureBody] = []' src/Mid/Ir.pw
require 'ensureParametricMidClosureBody' src/Mid/Build.pw
require 'ensureParametricMidClosureBody(c: inout c, closure: closure)' src/Mid/Build.pw

echo 'PASS semantic closure body descriptor' >&2
