#include "llvm_backend.h"
#include "llvm_pipeline.h"
#include "llvm_progress.h"
#include <llvm/Passes/PassBuilder.h>
#include <llvm/Transforms/IPO/ThinLTOBitcodeWriter.h>
#include <llvm/Target/TargetMachine.h>
#include <llvm/Passes/StandardInstrumentations.h>
#include <llvm/ADT/SmallString.h>
#include <llvm/ADT/ScopeExit.h>
#include <llvm/TargetParser/Triple.h>
#include <mutex>

#include <llvm-c/Analysis.h>
#include <llvm/Support/CommandLine.h>
#include <llvm/Support/DynamicLibrary.h>
#include <unordered_set>
#include <unordered_map>
#include <vector>
#include <llvm/ExecutionEngine/Orc/LLJIT.h>
#include <llvm/ExecutionEngine/Orc/JITTargetMachineBuilder.h>
#include <llvm/ExecutionEngine/Orc/ExecutionUtils.h>
#include <llvm/ExecutionEngine/Orc/LazyReexports.h>
#include <llvm/ExecutionEngine/Orc/ThreadSafeModule.h>
#include <llvm/IR/Module.h>
#include <llvm/IR/Constants.h>
#include <llvm/IR/DerivedTypes.h>
#include <llvm/ADT/SmallVector.h>
#include <llvm/IR/Instructions.h>
#include <llvm/IR/Argument.h>
#include <llvm/IR/Metadata.h>
#include <llvm/Support/raw_ostream.h>
#include <llvm/Support/Error.h>
#include <llvm-c/Error.h>
#include <llvm-c/Target.h>
#include <llvm-c/TargetMachine.h>
#include <llvm-c/Transforms/PassBuilder.h>
#include <cstdio>
#include <cstring>
#ifdef __APPLE__
#include <strings.h>
#endif
#include <memory>
#include <cstdlib>
#include <string>
#include <llvm/ADT/DenseMap.h>

#if defined(__has_feature)
#if __has_feature(address_sanitizer)
#define PLEW_JIT_LSAN 1
#endif
#endif
#if defined(__SANITIZE_ADDRESS__) && !defined(PLEW_JIT_LSAN)
#define PLEW_JIT_LSAN 1
#endif
#ifdef PLEW_JIT_LSAN
#include <sanitizer/lsan_interface.h>
#endif

struct PlewLlvmJit {
  // Destroy the engine (and its generators) before the trampoline owners.
  // Pending call-through entries retain SymbolStringPtr values after engine
  // teardown, so their interned storage must outlive the trampoline owners.
  std::shared_ptr<llvm::orc::SymbolStringPool> symbolPool;
  std::unique_ptr<llvm::orc::LazyCallThroughManager> calls;
  std::unique_ptr<llvm::orc::IndirectStubsManager> stubs;
  std::unique_ptr<llvm::orc::LLJIT> engine;
  llvm::orc::JITDylib *bodies = nullptr;
  llvm::orc::JITDylib *compilerRuntime = nullptr;
  llvm::orc::DefinitionGenerator *sourceBodies = nullptr;
  bool failed = false;
  bool preparing = false;
  bool tracePhases = false;
  uint64_t completedUnits = 0;
  uint64_t nextBody = 0;
  int mainParameters = -1;
  std::unordered_set<std::string> hostSymbols;
  struct SharedDefinition { uint64_t session, identity, bytes; };
  std::unordered_map<std::string, SharedDefinition> sharedDefinitions;
#ifdef PLEW_JIT_LSAN
  // JIT static storage lives in mapped memory, outside LSan's loader-discovered
  // globals. Register storage slots, never the objects they happen to contain.
  std::vector<std::pair<const void *, size_t>> roots;
  ~PlewLlvmJit() {
    for (const auto &root : roots)
      __lsan_unregister_root_region(root.first, root.second);
  }
#endif
};

namespace {
void traceJitUnit(PlewLlvmJit &jit, uint64_t session, uint64_t body,
                  const char *stage) {
  if (!jit.tracePhases) return;
  // Called only at completed work boundaries, never on a timer or repeated
  // lookup. Submission is deliberately not called machine-code completion.
  std::fprintf(stderr,
      "[trace-phase] jit=%p session=%llu body=%llu completed=%llu %s\n",
      static_cast<void *>(&jit), static_cast<unsigned long long>(session),
      static_cast<unsigned long long>(body),
      static_cast<unsigned long long>(++jit.completedUnits), stage);
  std::fflush(stderr);
}

struct MessageDisposer {
  void operator()(char *message) const { LLVMDisposeMessage(message); }
};
using Message = std::unique_ptr<char, MessageDisposer>;

using TargetMachine = std::unique_ptr<LLVMOpaqueTargetMachine,
                                    decltype(&LLVMDisposeTargetMachine)>;

TargetMachine nativeTargetMachine(const char *triple, const char *cpu) {
  TargetMachine machine(nullptr, LLVMDisposeTargetMachine);
  if (LLVMInitializeNativeTarget() || LLVMInitializeNativeAsmPrinter()) {
    std::fprintf(stderr, "plew: native LLVM target unavailable\n");
    return machine;
  }
  LLVMTargetRef target = nullptr;
  char *error = nullptr;
  if (LLVMGetTargetFromTriple(triple, &target, &error)) {
    Message message(error);
    std::fprintf(stderr, "plew: LLVM target unavailable: %s\n", error);
    return machine;
  }
  machine.reset(LLVMCreateTargetMachine(target, triple, cpu, "",
                                      LLVMCodeGenLevelDefault, LLVMRelocPIC,
                                      LLVMCodeModelDefault));
  if (!machine)
    std::fprintf(stderr, "plew: cannot create LLVM target machine\n");
  return machine;
}

bool compatibleDataLayout(LLVMModuleRef module, llvm::StringRef expected) {
  llvm::StringRef actual(LLVMGetDataLayoutStr(module));
  return actual.empty() || actual == expected;
}

int jitError(PlewLlvmJit *jit, llvm::Error error) {
  if (jit)
    jit->failed = true;
  std::fprintf(stderr, "plew: LLVM JIT failed: %s\n",
               llvm::toString(std::move(error)).c_str());
  return 1;
}

bool verify(LLVMModuleRef module) {
  char *error = nullptr;
  int failed = LLVMVerifyModule(module, LLVMReturnStatusAction, &error);
  Message message(error);
  if (failed)
    std::fprintf(stderr, "plew: invalid LLVM module: %s\n", error);
  return !failed;
}

bool verboseLlvmTrace(int trace) {
  const char *value = std::getenv("PLEW_LLVM_TRACE");
  return trace && value && std::strcmp(value, "1") == 0;
}

bool optimize(LLVMModuleRef module, LLVMTargetMachineRef machine,
              const char *pipeline, const char *stage,
              plew::native::LlvmProgress &progress, bool verbose,
              llvm::raw_ostream *thinOutput = nullptr) {
  // Match LLVMRunPasses' default setup, adding observation callbacks only. The
  // C API does not expose these callbacks; do not maintain a second pipeline.
  // See llvm/lib/Passes/PassBuilderBindings.cpp (LLVM20/22).
  progress.begin(stage);
  llvm::PassInstrumentationCallbacks callbacks;
  if (progress.active()) {
    callbacks.registerAfterPassCallback(
        [&](llvm::StringRef, llvm::Any, const llvm::PreservedAnalyses &) {
          progress.checkpoint();
        });
    callbacks.registerAfterPassInvalidatedCallback(
        [&](llvm::StringRef, const llvm::PreservedAnalyses &) {
          progress.checkpoint();
        });
  }
  auto *target = reinterpret_cast<llvm::TargetMachine *>(machine);
  llvm::PassBuilder builder(target, llvm::PipelineTuningOptions(), std::nullopt, &callbacks);
  llvm::LoopAnalysisManager loops;
  llvm::FunctionAnalysisManager functions;
  llvm::CGSCCAnalysisManager sccs;
  llvm::ModuleAnalysisManager modules;
  builder.registerLoopAnalyses(loops);
  builder.registerFunctionAnalyses(functions);
  builder.registerCGSCCAnalyses(sccs);
  builder.registerModuleAnalyses(modules);
  builder.crossRegisterProxies(loops, functions, sccs, modules);
  llvm::StandardInstrumentations instrumentation(llvm::unwrap(module)->getContext(), verbose, false);
  instrumentation.registerCallbacks(callbacks, &modules);
  llvm::ModulePassManager passes;
  if (auto error = builder.parsePassPipeline(passes, pipeline)) {
    std::fprintf(stderr, "plew: LLVM optimization failed: %s\n",
                 llvm::toString(std::move(error)).c_str());
    return false;
  }
  if (thinOutput)
    passes.addPass(llvm::ThinLTOBitcodeWriterPass(*thinOutput, nullptr));
  passes.run(*llvm::unwrap(module), modules);
  progress.finish();
  return true;
}

LLVMBool emitObjectBuffer(LLVMTargetMachineRef target, LLVMModuleRef module,
                         plew::native::LlvmProgress &progress,
                         char **error, LLVMMemoryBufferRef *buffer) {
  // Same owned-buffer path as LLVMTargetMachineEmitToMemoryBuffer, with an
  // observing legacy manager instead of verbose debug-pass output.
  auto *machine = reinterpret_cast<llvm::TargetMachine *>(target);
  llvm::SmallString<0> bytes;
  llvm::raw_svector_ostream output(bytes);
  plew::native::ObjectPassManager passes(progress);
  llvm::unwrap(module)->setDataLayout(machine->createDataLayout());
  progress.begin("codegen");
  if (machine->addPassesToEmitFile(passes, output, nullptr, llvm::CodeGenFileType::ObjectFile)) {
    *error = strdup("TargetMachine cannot emit an object file");
    return true;
  }
  passes.run(*llvm::unwrap(module));
  *buffer = LLVMCreateMemoryBufferWithMemoryRangeCopy(bytes.data(), bytes.size(), "");
  progress.finish();
  return false;
}

} // namespace

extern "C" const unsigned char *plew_llvm_empty_name(void) {
  static const unsigned char empty[] = "";
  return empty;
}

extern "C" char *plew_llvm_native_data_layout(const char *cpu) {
  Message triple(LLVMGetDefaultTargetTriple());
  auto machine = nativeTargetMachine(triple.get(), cpu);
  if (!machine) return LLVMCreateMessage("");
  auto layout = LLVMCreateTargetDataLayout(machine.get());
  char *description = LLVMCopyStringRepOfTargetData(layout);
  LLVMDisposeTargetData(layout);
  return description;
}

extern "C" uint64_t plew_llvm_module_identity(LLVMModuleRef module) {
  return static_cast<uint64_t>(reinterpret_cast<uintptr_t>(module));
}

extern "C" uint64_t plew_llvm_context_identity(LLVMContextRef context) {
  return static_cast<uint64_t>(reinterpret_cast<uintptr_t>(context));
}

// These inspect live LLVM objects only. They do not establish source lifetime,
// alias, or ownership facts; those belong to the verified Mid storage plan.
extern "C" int plew_llvm_function_matches(LLVMModuleRef module, LLVMValueRef function, LLVMTypeRef signature) {
    return module && function && signature && LLVMIsAFunction(function) &&
           LLVMGetGlobalParent(function) == module && LLVMGlobalGetValueType(function) == signature;
}
extern "C" int plew_llvm_value_scope_matches(LLVMValueRef value, LLVMValueRef function) {
    if (!value || !function || !LLVMIsAFunction(function)) return 0;
    if (LLVMGetTypeContext(LLVMTypeOf(value)) != LLVMGetTypeContext(LLVMTypeOf(function))) return 0;
    if (LLVMIsAInstruction(value)) {
        auto block = LLVMGetInstructionParent(value);
        return block && LLVMGetBasicBlockParent(block) == function;
    }
    if (LLVMIsAArgument(value)) return LLVMGetParamParent(value) == function;
    if (LLVMIsAGlobalValue(value)) return LLVMGetGlobalParent(value) == LLVMGetGlobalParent(function);
    if (!LLVMIsAConstant(value)) return 0;
    // Constant expressions/aggregate constants can hide references to globals
    // from a different module even when their LLVMContext and type coincide.
    for (unsigned index = 0; index < LLVMGetNumOperands(value); ++index)
        if (!plew_llvm_value_scope_matches(LLVMGetOperand(value, index), function)) return 0;
    return 1;
}
// Typed home provenance is independent of semantic interval stability. Accept
// only whole allocations/typed inputs and constant, non-boxed struct fields.
struct PlewHomeLayout { llvm::Type *type = nullptr; uint64_t alignment = 0; };
static PlewHomeLayout plewHomeLayout(llvm::Value *value, llvm::Value *root = nullptr,
                                     const uint64_t *indices = nullptr, uint64_t count = 0,
                                     llvm::Type *inoutReferent = nullptr) {
    llvm::SmallVector<llvm::GetElementPtrInst *, 4> fields;
    while (auto *field = llvm::dyn_cast<llvm::GetElementPtrInst>(value)) {
        if (field->getNumIndices() != 2) return {};
        auto *parent = llvm::dyn_cast<llvm::StructType>(field->getSourceElementType());
        auto *zero = llvm::dyn_cast<llvm::ConstantInt>(field->getOperand(1));
        auto *index = llvm::dyn_cast<llvm::ConstantInt>(field->getOperand(2));
        if (!parent || parent->isOpaque() || !zero || !zero->isZero() || !index || index->getValue().uge(parent->getNumElements())) return {};
        if (root && (!count || index->getValue() != indices[--count])) return {};
        fields.push_back(field);
        value = field->getPointerOperand();
    }
    if (root && (count || value != root)) return {};
    PlewHomeLayout result;
    if (auto *allocation = llvm::dyn_cast<llvm::AllocaInst>(value)) result = { allocation->getAllocatedType(), allocation->getAlign().value() };
    if (auto *argument = llvm::dyn_cast<llvm::Argument>(value)) {
        if (inoutReferent) {
            // The caller already proved the argument's exact formal identity.
            // This is the referent alignment assumed by the existing load.
            const auto &layout = argument->getParent()->getParent()->getDataLayout();
            result = { inoutReferent, layout.getABITypeAlign(inoutReferent).value() };
        } else if (argument->hasByValAttr()) result.type = argument->getParamByValType();
        else if (argument->hasByRefAttr()) result.type = argument->getParamByRefType();
        if (!inoutReferent) {
            if (auto alignment = argument->getParamAlign()) result.alignment = alignment->value();
            else if (argument->hasByValAttr()) result.alignment = argument->getParent()->getParent()->getDataLayout().getABITypeAlign(result.type).value();
        }
    }
    if (!result.type) return {};
    for (auto iterator = fields.rbegin(); iterator != fields.rend(); ++iterator) {
        auto *field = *iterator;
        if (field->getSourceElementType() != result.type) return {};
        auto *parent = llvm::cast<llvm::StructType>(result.type);
        const auto index = llvm::cast<llvm::ConstantInt>(field->getOperand(2))->getZExtValue();
        const auto offset = field->getModule()->getDataLayout().getStructLayout(parent)->getElementOffset(index);
        if (result.alignment) result.alignment = llvm::commonAlignment(llvm::Align(result.alignment), offset).value();
        result.type = parent->getElementType(index);
    }
    return result;
}
extern "C" int plew_llvm_home_type_matches(LLVMValueRef address, LLVMTypeRef type) {
    return address && type && plewHomeLayout(llvm::unwrap(address)).type == llvm::unwrap(type);
}
extern "C" uint64_t plew_llvm_home_alignment(LLVMValueRef address) {
    return address ? plewHomeLayout(llvm::unwrap(address)).alignment : 0;
}
// Validate an exact admitted root/layout/index chain in linear depth, separate
// from the semantic stability and operation/argument receipt.
extern "C" int plew_llvm_projected_home_matches(LLVMValueRef address, LLVMValueRef root, LLVMTypeRef rootType,
                                                const uint64_t *indices, uint64_t count, LLVMTypeRef resultType) {
    if (!address || !root || !rootType || !resultType || (count && !indices)) return 0;
    auto *nativeRoot = llvm::unwrap(root);
    return plewHomeLayout(nativeRoot).type == llvm::unwrap(rootType) &&
           plewHomeLayout(llvm::unwrap(address), nativeRoot, indices, count).type == llvm::unwrap(resultType);
}
extern "C" int plew_llvm_guaranteed_parameter_matches(LLVMValueRef address, LLVMTypeRef type, uint64_t alignment) {
    if (!address || !type || !alignment) return 0;
    auto *argument = llvm::dyn_cast<llvm::Argument>(llvm::unwrap(address));
    return argument && argument->hasByRefAttr() &&
           argument->getParamByRefType() == llvm::unwrap(type) &&
           plew_llvm_home_alignment(address) >= alignment;
}

extern "C" int plew_llvm_argument_matches(LLVMValueRef address, LLVMValueRef slot, LLVMValueRef function, uint64_t index) {
    if (!address || address != slot || !function) return 0;
    auto *argument = llvm::dyn_cast<llvm::Argument>(llvm::unwrap(address));
    return argument && llvm::wrap(argument->getParent()) == function &&
           argument->getArgNo() == index;
}

// Older bootstrap inputs may still use the original exported spelling.
extern "C" int plew_llvm_inout_parameter_matches(LLVMValueRef address, LLVMValueRef slot, LLVMValueRef function, uint64_t index) {
    return plew_llvm_argument_matches(address, slot, function, index);
}

extern "C" uint64_t plew_llvm_inout_home_alignment(LLVMValueRef address, LLVMValueRef root, LLVMValueRef function,
                                                  uint64_t index, LLVMTypeRef rootType, const uint64_t *fields,
                                                  uint64_t count, LLVMTypeRef leafType) {
    if (!address || !rootType || !leafType || (count && !fields) ||
        !plew_llvm_argument_matches(root, root, function, index)) return 0;
    auto *referent = llvm::unwrap(rootType);
    if (!referent->isSized()) return 0;
    const auto home = plewHomeLayout(llvm::unwrap(address), llvm::unwrap(root), fields, count, referent);
    return home.type == llvm::unwrap(leafType) ? home.alignment : 0;
}

extern "C" int plew_llvm_guaranteed_home_matches(LLVMValueRef address, LLVMValueRef root, LLVMValueRef function,
                                                uint64_t index, LLVMTypeRef rootType, const uint64_t *fields,
                                                uint64_t count, LLVMTypeRef leafType, uint64_t alignment) {
    if (!address || !rootType || !leafType || !alignment || (count && !fields) ||
        !plew_llvm_argument_matches(root, root, function, index)) return 0;
    auto *argument = llvm::cast<llvm::Argument>(llvm::unwrap(root));
    if (!argument->hasByRefAttr() || argument->getParamByRefType() != llvm::unwrap(rootType)) return 0;
    const auto home = plewHomeLayout(llvm::unwrap(address), argument, fields, count);
    return home.type == llvm::unwrap(leafType) && home.alignment >= alignment;
}

extern "C" char *plew_llvm_jit_target_triple(const PlewLlvmJit *jit) {
  return LLVMCreateMessage(jit && jit->engine
      ? jit->engine->getTargetTriple().str().c_str() : "");
}

extern "C" char *plew_llvm_jit_data_layout(const PlewLlvmJit *jit) {
  return LLVMCreateMessage(jit && jit->engine
      ? jit->engine->getDataLayout().getStringRepresentation().c_str() : "");
}

extern "C" void plew_llvm_jit_set_trace(PlewLlvmJit *jit, int enabled) {
  if (jit) jit->tracePhases = enabled != 0;
}

extern "C" PlewLlvmJit *plew_llvm_jit_create(void) {
  if (LLVMInitializeNativeTarget() || LLVMInitializeNativeAsmPrinter()) {
    std::fprintf(stderr, "plew: native LLVM JIT target unavailable\n");
    return nullptr;
  }
  // The ORC platform needs process symbols for its own support, but source
  // modules must resolve only their declared imports, not compiler globals.
  auto machine = llvm::orc::JITTargetMachineBuilder::detectHost();
  if (!machine) {
    jitError(nullptr, machine.takeError());
    return nullptr;
  }
  // Demand execution prioritizes materialization latency. The default target
  // pipeline runs greedy register allocation even on unoptimized source IR,
  // which can dominate the first call of large functions. This changes only
  // JIT machine-code optimization, not the shared runtime or AOT pipeline.
  machine->setCodeGenOptLevel(llvm::CodeGenOptLevel::None);
  auto engine = llvm::orc::LLJITBuilder()
      .setJITTargetMachineBuilder(std::move(*machine))
      .setLinkProcessSymbolsByDefault(false)
      .setProcessSymbolsJITDylibSetup([](llvm::orc::LLJIT &engine)
          -> llvm::Expected<llvm::orc::JITDylibSP> {
        auto &process = engine.getExecutionSession().createBareJITDylib("plew.platform.process");
        auto search = llvm::orc::DynamicLibrarySearchGenerator::GetForCurrentProcess(
            engine.getDataLayout().getGlobalPrefix());
        if (!search) return search.takeError();
        process.addGenerator(std::move(*search));
        return llvm::orc::JITDylibSP(&process);
      }).setNumCompileThreads(0).create();
  if (!engine) {
    jitError(nullptr, engine.takeError());
    return nullptr;
  }
  auto jit = std::make_unique<PlewLlvmJit>();
  jit->engine = std::move(*engine);
  jit->symbolPool = jit->engine->getExecutionSession().getSymbolStringPool();
  // Memory intrinsics can become libc calls during machine-code lowering,
  // after the frontend's explicit host-import scan. Supply their shared host
  // implementations in a separate fallback library, without exposing the
  // process symbol table to source modules or shadowing explicit definitions.
  auto runtime = jit->engine->createJITDylib("plew.compiler.runtime");
  if (!runtime) {
    jitError(jit.get(), runtime.takeError());
    return nullptr;
  }
  jit->compilerRuntime = &*runtime;
  llvm::orc::SymbolMap symbols;
  const auto flags = llvm::JITSymbolFlags::Exported | llvm::JITSymbolFlags::Callable;
  auto add = [&](const char *name, auto *function) {
    symbols[jit->engine->mangleAndIntern(name)] =
        llvm::orc::ExecutorSymbolDef(llvm::orc::ExecutorAddr::fromPtr(function), flags);
  };
  add("memcpy", &std::memcpy);
  add("memmove", &std::memmove);
  add("memset", &std::memset);
#ifdef __APPLE__
  // Darwin lowers zero-filled memset to bzero.
  add("bzero", &::bzero);
#endif
  if (auto error = runtime->define(llvm::orc::absoluteSymbols(std::move(symbols)))) {
    jitError(jit.get(), std::move(error));
    return nullptr;
  }
  jit->engine->getMainJITDylib().addToLinkOrder(*jit->compilerRuntime);
  return jit.release();
}

extern "C" void plew_llvm_jit_destroy(PlewLlvmJit *jit) { delete jit; }
extern "C" int plew_llvm_jit_failed(const PlewLlvmJit *jit) {
  return !jit || jit->failed;
}

extern "C" int plew_llvm_jit_define(PlewLlvmJit *jit, const char *name,
                                    uint64_t address, int callable) {
  if (!jit || jit->failed)
    return 1;
  if (!name || !*name || !address)
    return jitError(jit, llvm::createStringError("invalid host symbol"));
  auto flags = llvm::JITSymbolFlags::Exported;
  if (callable)
    flags |= llvm::JITSymbolFlags::Callable;
  llvm::orc::SymbolMap symbols;
  symbols[jit->engine->mangleAndIntern(name)] =
      llvm::orc::ExecutorSymbolDef(llvm::orc::ExecutorAddr(address), flags);
  if (auto error = jit->engine->getMainJITDylib().define(
          llvm::orc::absoluteSymbols(std::move(symbols))))
    return jitError(jit, std::move(error));
  jit->hostSymbols.insert(name);
  return 0;
}

namespace {
struct OwnedModulePair {
  // Member destruction releases the module before its context.
  std::unique_ptr<llvm::LLVMContext> context;
  std::unique_ptr<llvm::Module> module;

  OwnedModulePair(LLVMModuleRef module, LLVMContextRef context)
      : context(llvm::unwrap(context)), module(llvm::unwrap(module)) {}
};

llvm::Expected<llvm::orc::ThreadSafeModule>
consumeModule(PlewLlvmJit *jit, OwnedModulePair pair) {
  if (!pair.module || !pair.context)
    return llvm::createStringError("missing module/context pair");
  auto module = llvm::wrap(pair.module.get());
  llvm::orc::ThreadSafeModule owned(std::move(pair.module), std::move(pair.context));
  if (!jit || jit->failed)
    return llvm::createStringError("terminal JIT session");
  if (!verify(module))
    return llvm::createStringError("module verification failed");
  const auto &triple = jit->engine->getTargetTriple();
  const char *actual = LLVMGetTarget(module);
  if (*actual && llvm::Triple(actual) != triple)
    return llvm::createStringError("module target is not the native JIT target");
  const auto &layout = jit->engine->getDataLayout();
  if (!compatibleDataLayout(module, layout.getStringRepresentation()))
    return llvm::createStringError("incompatible LLVM data layout");
  LLVMSetTarget(module, triple.str().c_str());
  owned.withModuleDo([&](llvm::Module &value) {
    value.setDataLayout(layout);
  });
  return std::move(owned);
}

[[noreturn]] void lazyFailure() {
  // A trampoline cannot return an arbitrary result with the callee's ABI.
  // The run contract is terminal failure, without application unwinding.
  std::fputs("plew: lazy compilation failed\n", stderr);
  std::_Exit(1);
}

// Context-local LLVM handles and nominal IR names are not cross-module ABI
// identities. Cache structural encodings while inspecting one module; only the
// resulting bytes survive the consumed context. Opaque pointers end recursion.
using SourceAbiTypes = llvm::DenseMap<llvm::Type *, std::string>;
static bool sourceAbiType(llvm::Type *type, SourceAbiTypes &types,
                          std::string &result) {
  auto found = types.find(type);
  if (found != types.end()) { result += found->second; return true; }
  std::string encoding;
  llvm::raw_string_ostream out(encoding);
  out << type->getTypeID() << ':';
  if (auto *integer = llvm::dyn_cast<llvm::IntegerType>(type)) {
    out << integer->getBitWidth();
  } else if (auto *pointer = llvm::dyn_cast<llvm::PointerType>(type)) {
    out << pointer->getAddressSpace();
  } else if (auto *array = llvm::dyn_cast<llvm::ArrayType>(type)) {
    out << array->getNumElements() << '[';
    std::string element;
    if (!sourceAbiType(array->getElementType(), types, element)) return false;
    out << element << ']';
  } else if (auto *structure = llvm::dyn_cast<llvm::StructType>(type)) {
    if (structure->isOpaque() || !structure->isSized()) return false;
    out << structure->isPacked() << ':' << structure->getNumElements() << '{';
    for (auto *field : structure->elements()) {
      std::string element;
      if (!sourceAbiType(field, types, element)) return false;
      out << element << ';';
    }
    out << '}';
  } else if (auto *vector = llvm::dyn_cast<llvm::FixedVectorType>(type)) {
    out << vector->getNumElements() << '<';
    std::string element;
    if (!sourceAbiType(vector->getElementType(), types, element)) return false;
    out << element << '>';
  } else if (!type->isVoidTy() && !type->isFloatingPointTy()) {
    // Do not equate unsupported scalable/target/function/token types by size.
    return false;
  }
  out.flush();
  types.try_emplace(type, encoding);
  result += encoding;
  return true;
}

static llvm::Expected<std::string> sourceAbiReceipt(llvm::Function &function,
                                                   SourceAbiTypes &types) {
  std::string receipt;
  llvm::raw_string_ostream out(receipt);
  auto *signature = function.getFunctionType();
  out << function.getCallingConv() << ':' << signature->isVarArg() << ':'
      << signature->getNumParams() << '|';
  for (unsigned index = 0; index <= signature->getNumParams(); ++index) {
    auto *type = index == 0 ? signature->getReturnType() : signature->getParamType(index - 1);
    std::string encoding;
    if (!sourceAbiType(type, types, encoding))
      return llvm::createStringError("unsupported source entry ABI type");
    out << encoding << '(';
    auto attributes = index == 0 ? function.getAttributes().getRetAttrs()
                                : function.getAttributes().getParamAttrs(index - 1);
    for (auto attribute : attributes) {
      if (attribute.isStringAttribute()) {
        auto key = attribute.getKindAsString(), value = attribute.getValueAsString();
        out << 's' << key.size() << ':' << key << value.size() << ':' << value;
      } else {
        out << 'e' << attribute.getKindAsEnum() << ':';
        if (attribute.isTypeAttribute()) {
          std::string payload;
          if (!sourceAbiType(attribute.getValueAsType(), types, payload))
            return llvm::createStringError("unsupported source entry ABI attribute type");
          out << 't' << payload;
        } else if (attribute.isIntAttribute()) {
          out << 'i' << attribute.getValueAsInt();
        } else if (!attribute.isEnumAttribute()) {
          return llvm::createStringError("unsupported source entry ABI attribute payload");
        }
      }
      out << ';';
    }
    out << ')';
  }
  out.flush();
  return receipt;
}

static llvm::Error registerSourceEntry(PlewLlvmJit &, llvm::Function &, uint64_t,
                                      PlewLlvmPrepareBody, uint64_t, SourceAbiTypes &);

class SourceBodyGenerator;
static llvm::Expected<uint64_t> sourceBodyIdentity(llvm::Function &, SourceBodyGenerator *);

class SourceBodyGenerator final : public llvm::orc::DefinitionGenerator {
  struct Body {
    std::string name, implementation;
    uint64_t body;
    PlewLlvmPrepareBody prepare;
    uint64_t session;
    bool requested = false;
    bool emitted = false;
    std::string abiReceipt;
  };
  PlewLlvmJit &jit;
  llvm::DenseMap<llvm::orc::SymbolStringPtr, Body> bodies;
  llvm::DenseMap<llvm::orc::SymbolStringPtr, llvm::orc::SymbolStringPtr> publicBodies;
public:
  explicit SourceBodyGenerator(PlewLlvmJit &jit) : jit(jit) {}
  Body *find(llvm::StringRef name) {
    auto found = publicBodies.find(jit.engine->mangleAndIntern(name));
    return found == publicBodies.end() ? nullptr : &bodies.find(found->second)->second;
  }
  bool hasAbiReceipt(llvm::StringRef name) {
    auto *entry = find(name);
    return entry && !entry->abiReceipt.empty();
  }
  llvm::Error checkAbiReceipt(llvm::StringRef name, const std::string &receipt) {
    auto *existing = find(name);
    if (existing && !existing->abiReceipt.empty() && existing->abiReceipt != receipt)
      return llvm::createStringError("conflicting source entry ABI: " + name.str());
    return llvm::Error::success();
  }
  void rememberAbiReceipt(llvm::StringRef name, std::string receipt) {
    find(name)->abiReceipt = std::move(receipt);
  }
  void add(std::string name, std::string implementation, uint64_t body,
           PlewLlvmPrepareBody prepare, uint64_t session) {
    auto symbol = jit.engine->mangleAndIntern(implementation);
    publicBodies.try_emplace(jit.engine->mangleAndIntern(name), symbol);
    bodies.try_emplace(symbol, Body{std::move(name), std::move(implementation),
                                   body, prepare, session});
  }
  llvm::Error tryToGenerate(llvm::orc::LookupState &, llvm::orc::LookupKind,
                           llvm::orc::JITDylib &destination,
                           llvm::orc::JITDylibLookupFlags,
                           const llvm::orc::SymbolLookupSet &symbols) override {
    for (const auto &entry : symbols) {
      auto found = bodies.find(entry.first);
      if (found == bodies.end() || found->second.emitted)
        continue;
      // Preparing a body may register more bodies and rehash the index.
      // Copy the descriptor before invoking the compiler callback.
      auto body = found->second;
      found->second.requested = true;
      if (auto error = generate(destination, body))
        return error;
    }
    return llvm::Error::success();
  }
private:
  llvm::Error generate(llvm::orc::JITDylib &destination, Body &descriptor) {
    const auto &name = descriptor.name;
    auto body = descriptor.body;
    auto prepare = descriptor.prepare;
    auto session = descriptor.session;
    auto &requested = descriptor.requested;
    if (requested || jit.failed || jit.preparing) {
      jit.failed = true;
      return llvm::createStringError("invalid recursive source preparation");
    }
    requested = true;
    jit.preparing = true;
    LLVMModuleRef module = nullptr;
    LLVMContextRef context = nullptr;
    int status = prepare(session, body, &module, &context);
    jit.preparing = false;
    OwnedModulePair output(module, context);
    if (status != 0) {
      jit.failed = true;
      return llvm::createStringError("source body preparation failed");
    }
    auto owned = consumeModule(&jit, std::move(output));
    if (!owned) {
      jit.failed = true;
      return owned.takeError();
    }
    auto error = owned->withModuleDo([&](llvm::Module &value) -> llvm::Error {
      auto *function = value.getFunction(name);
      if (!function || function->isDeclaration())
        return llvm::createStringError("prepared module lacks its requested body");
      SourceAbiTypes abiTypes;
      // The frontend explicitly identifies immutable session-owned metadata.
      // Keep the first definition; later modules import that same address.
      for (auto &global : value.globals()) {
        auto *metadata = global.getMetadata("plew.shared");
        if (!metadata) continue;
        auto *identity = metadata->getNumOperands() == 1
            ? llvm::mdconst::dyn_extract<llvm::ConstantInt>(metadata->getOperand(0))
            : nullptr;
        if (!identity || identity->getBitWidth() != 64 || identity->isZero() ||
            !global.isConstant() || !global.hasExternalLinkage() || global.isDeclaration())
          return llvm::createStringError("invalid shared metadata definition");
        auto bytes = value.getDataLayout().getTypeAllocSize(global.getValueType()).getFixedValue();
        auto inserted = jit.sharedDefinitions.emplace(global.getName().str(),
            PlewLlvmJit::SharedDefinition{session, identity->getZExtValue(), bytes});
        if (!inserted.second) {
          const auto &existing = inserted.first->second;
          if (existing.session != session || existing.identity != identity->getZExtValue() || existing.bytes != bytes)
            return llvm::createStringError("conflicting shared metadata identity");
          global.setInitializer(nullptr);
        }
      }
      // Declarations carry frozen body identities. Register dependencies before
      // linking without preparing their source bodies or decoding symbol names.
      std::vector<llvm::Function *> definitions;
      for (auto &candidate : value) {
        auto identity = sourceBodyIdentity(candidate, this);
        if (!identity) return identity.takeError();
        if (*identity == 0) {
          if (candidate.isDeclaration() && !candidate.use_empty() &&
              !candidate.isIntrinsic() && candidate.getMetadata("plew.host")) {
            auto symbol = candidate.getName().str();
            if (!find(symbol) && jit.hostSymbols.find(symbol) == jit.hostSymbols.end()) {
              auto host = llvm::sys::DynamicLibrary::getPermanentLibrary(nullptr);
              void *address = host.isValid() ? host.getAddressOfSymbol(symbol.c_str()) : nullptr;
              if (!address)
                return llvm::createStringError("unresolved host import: " + symbol);
              if (plew_llvm_jit_define(&jit, symbol.c_str(),
                      llvm::orc::ExecutorAddr::fromPtr(address).getValue(), 1))
                return llvm::createStringError("host import registration failed: " + symbol);
              jit.hostSymbols.insert(symbol);
            }
          }
          continue;
        }
        auto candidateBody = *identity;
        if (!candidate.isDeclaration() && candidateBody != body)
          return llvm::createStringError("prepared module defines another source body");
        if (auto error = registerSourceEntry(jit, candidate, candidateBody, prepare, session, abiTypes))
          return error;
        if (!candidate.isDeclaration())
          definitions.push_back(&candidate);
      }
      // Generic native clients may provide a single entry without metadata.
      if (!function->getMetadata("plew.body"))
        definitions.push_back(function);
      for (auto *definition : definitions) {
        auto originalName = definition->getName().str();
        auto *registered = find(originalName);
        if (!registered || registered->body != body || registered->emitted)
          return llvm::createStringError("inconsistent source body entry");
        // All addresses, including self references and sibling entry addresses,
        // remain canonical stubs. One callback defines every entry of this body.
        definition->setName(registered->implementation);
        auto *entry = llvm::Function::Create(definition->getFunctionType(),
            llvm::GlobalValue::ExternalLinkage, originalName, value);
        entry->setCallingConv(definition->getCallingConv());
        entry->setAttributes(definition->getAttributes());
        definition->replaceAllUsesWith(entry);
        registered->emitted = true;
      }
      return llvm::Error::success();
    });
    if (!error) {
      traceJitUnit(jit, session, body, "source:prepared");
      error = jit.engine->addIRModule(destination, std::move(*owned));
      if (!error) traceJitUnit(jit, session, body, "module:submitted");
    }
    if (error)
      jit.failed = true;
    return error;
  }
};

static llvm::Expected<uint64_t> sourceBodyIdentity(llvm::Function &function,
                                                     SourceBodyGenerator *registry) {
  auto *metadata = function.getMetadata("plew.body");
  if (!metadata) {
    if (registry && registry->hasAbiReceipt(function.getName()))
      return llvm::createStringError("prepared source entry lacks body identity: " + function.getName().str());
    return 0;
  }
  auto *identity = metadata->getNumOperands() == 1
      ? llvm::mdconst::dyn_extract<llvm::ConstantInt>(metadata->getOperand(0)) : nullptr;
  if (!identity || identity->getBitWidth() != 64 || identity->isZero())
    return llvm::createStringError("invalid source body identity");
  return identity->getZExtValue();
}

static llvm::Error registerSourceEntry(PlewLlvmJit &jit, llvm::Function &function,
                                      uint64_t body, PlewLlvmPrepareBody prepare,
                                      uint64_t session, SourceAbiTypes &types) {
  auto receipt = sourceAbiReceipt(function, types);
  if (!receipt) return receipt.takeError();
  auto name = function.getName();
  if (jit.sourceBodies) {
    if (auto error = static_cast<SourceBodyGenerator *>(jit.sourceBodies)->checkAbiReceipt(name, *receipt))
      return error;
  }
  if (plew_llvm_jit_defer(&jit, name.str().c_str(), body, prepare, session))
    return llvm::createStringError("source entry registration failed");
  static_cast<SourceBodyGenerator *>(jit.sourceBodies)->rememberAbiReceipt(name, std::move(*receipt));
  return llvm::Error::success();
}
} // namespace

extern "C" int plew_llvm_jit_add(PlewLlvmJit *jit, LLVMModuleRef module,
                                 LLVMContextRef context) {
  auto owned = consumeModule(jit, OwnedModulePair(module, context));
  if (!owned)
    return jitError(jit, owned.takeError());
#ifdef PLEW_JIT_LSAN
  std::vector<std::pair<std::string, size_t>> globals;
  owned->withModuleDo([&](llvm::Module &input) {
    for (auto &global : input.globals()) {
      if (!global.isDeclaration() && !global.isConstant() &&
          global.hasExternalLinkage())
        globals.emplace_back(global.getName().str(),
            jit->engine->getDataLayout().getTypeAllocSize(global.getValueType()));
    }
  });
#endif
  if (auto error = jit->engine->addIRModule(std::move(*owned)))
    return jitError(jit, std::move(error));
#ifdef PLEW_JIT_LSAN
  for (const auto &global : globals) {
    auto address = jit->engine->lookup(global.first);
    if (!address) return jitError(jit, address.takeError());
    if (!global.second) continue;
    const void *storage = address->toPtr<const void *>();
    __lsan_register_root_region(storage, global.second);
    jit->roots.emplace_back(storage, global.second);
  }
#endif
  return 0;
}

extern "C" int plew_llvm_jit_defer(PlewLlvmJit *jit, const char *name,
                                   uint64_t body, PlewLlvmPrepareBody prepare,
                                   uint64_t session) {
  if (!jit || jit->failed)
    return 1;
  if (!name || !*name || !prepare)
    return jitError(jit, llvm::createStringError("invalid deferred body"));
  if (!jit->bodies) {
    auto bodies = jit->engine->createJITDylib("plew.bodies");
    if (!bodies)
      return jitError(jit, bodies.takeError());
    jit->bodies = &*bodies;
    jit->bodies->addToLinkOrder(jit->engine->getMainJITDylib());
    jit->bodies->addToLinkOrder(*jit->compilerRuntime);
    auto generator = std::make_unique<SourceBodyGenerator>(*jit);
    jit->sourceBodies = generator.get();
    jit->bodies->addGenerator(std::move(generator));
    auto calls = llvm::orc::createLocalLazyCallThroughManager(
        jit->engine->getTargetTriple(), jit->engine->getExecutionSession(),
        llvm::orc::ExecutorAddr::fromPtr(&lazyFailure));
    if (!calls)
      return jitError(jit, calls.takeError());
    jit->calls = std::move(*calls);
    jit->stubs = llvm::orc::createLocalIndirectStubsManagerBuilder(
        jit->engine->getTargetTriple())();
  }
  auto *existing = static_cast<SourceBodyGenerator *>(jit->sourceBodies)->find(name);
  if (existing) {
    if (existing->body == body && existing->prepare == prepare && existing->session == session)
      return 0;
    return jitError(jit, llvm::createStringError("conflicting source body identity"));
  }
  std::string implementation = "__plew_lazy_body." + std::to_string(jit->nextBody++);
  static_cast<SourceBodyGenerator *>(jit->sourceBodies)->add(
      name, implementation, body, prepare, session);
  llvm::orc::SymbolAliasMap aliases;
  aliases[jit->engine->mangleAndIntern(name)] = {
      jit->engine->mangleAndIntern(implementation),
      llvm::JITSymbolFlags::Exported | llvm::JITSymbolFlags::Callable};
  if (auto error = jit->engine->getMainJITDylib().define(llvm::orc::lazyReexports(
          *jit->calls, *jit->stubs, *jit->bodies, std::move(aliases))))
    return jitError(jit, std::move(error));
  return 0;
}

extern "C" int plew_llvm_jit_declarations(PlewLlvmJit *jit, LLVMModuleRef module,
                                          LLVMContextRef context,
                                          PlewLlvmPrepareBody prepare, uint64_t session) {
  auto owned = consumeModule(jit, OwnedModulePair(module, context));
  if (!owned)
    return jitError(jit, owned.takeError());
  auto error = owned->withModuleDo([&](llvm::Module &value) -> llvm::Error {
    if (!value.global_empty())
      return llvm::createStringError("declaration module contains global storage");
    SourceAbiTypes abiTypes;
    for (auto &function : value) {
      if (!function.isDeclaration())
        return llvm::createStringError("declaration module contains executable code");
      auto identity = sourceBodyIdentity(function, static_cast<SourceBodyGenerator *>(jit->sourceBodies));
      if (!identity) return identity.takeError();
      int mainParameters = -1;
      if (function.getName() == "main") {
        auto *type = function.getFunctionType();
        auto count = type->getNumParams();
        if (!type->getReturnType()->isIntegerTy(32) || type->isVarArg() ||
            (count != 0 && (count != 2 || !type->getParamType(0)->isIntegerTy(32) ||
                            !type->getParamType(1)->isPointerTy())))
          return llvm::createStringError("invalid process entry ABI");
        mainParameters = static_cast<int>(count);
      }
      if (*identity != 0) {
        if (auto error = registerSourceEntry(*jit, function, *identity, prepare, session, abiTypes))
          return error;
      }
      if (mainParameters >= 0) jit->mainParameters = mainParameters;
    }
    return llvm::Error::success();
  });
  return error ? jitError(jit, std::move(error)) : 0;
}

extern "C" int plew_llvm_jit_call_main(PlewLlvmJit *jit, int argc, char **argv) {
  if (!jit || jit->mainParameters < 0) return 1;
  auto address = plew_llvm_jit_lookup(jit, "main");
  if (!address) return 1;
  if (jit->mainParameters == 0)
    return llvm::orc::ExecutorAddr(address).toPtr<int (*)()>()();
  return llvm::orc::ExecutorAddr(address).toPtr<int (*)(int, char **)>()(argc, argv);
}

extern "C" uint64_t plew_llvm_jit_lookup(PlewLlvmJit *jit, const char *name) {
  if (!jit || jit->failed)
    return 0;
  if (jit->preparing) {
    jitError(jit, llvm::createStringError("symbol lookup during source preparation"));
    return 0;
  }
  if (!name || !*name) {
    jitError(jit, llvm::createStringError("invalid lookup symbol"));
    return 0;
  }
  auto address = jit->engine->lookup(name);
  if (!address) {
    jitError(jit, address.takeError());
    return 0;
  }
  return address->getValue();
}

extern "C" void plew_llvm_initialize_worker(int trace) {
  // These LLVM options are process-global; this entry configures a one-shot
  // worker, not a per-request logging toggle for an execution session.
  if (verboseLlvmTrace(trace)) {
    static std::once_flag initialized;
    std::call_once(initialized, [] {
      const char *arguments[] = {"plew-object", "-debug-pass=Executions"};
      llvm::cl::ParseCommandLineOptions(2, arguments);
    });
  }
}

enum class NativeObjectFormat { Machine, ThinLTO };

static int emitArtifact(LLVMModuleRef module, const char *output,
                        const char *cpu, int trace, NativeObjectFormat format) {
  Message triple(LLVMGetDefaultTargetTriple());
  const char *moduleTriple = LLVMGetTarget(module);
  if (moduleTriple[0] && std::strcmp(moduleTriple, triple.get()) != 0) {
    std::fprintf(stderr, "plew: object backend requires native triple %s, got %s\n",
                 triple.get(), moduleTriple);
    return 1;
  }
  auto machine = nativeTargetMachine(triple.get(), cpu);
  if (!machine) return 1;
  LLVMSetTarget(module, triple.get());
  auto layout = LLVMCreateTargetDataLayout(machine.get());
  Message layoutText(LLVMCopyStringRepOfTargetData(layout));
  if (!compatibleDataLayout(module, layoutText.get())) {
    LLVMDisposeTargetData(layout);
    std::fprintf(stderr, "plew: incompatible LLVM data layout\n");
    return 1;
  }
  LLVMSetModuleDataLayout(module, layout);
  LLVMDisposeTargetData(layout);
  if (!verify(module))
    return 1;

  bool sanitize = false;
  auto sanitizeKind = LLVMGetEnumAttributeKindForName("sanitize_address", 16);
  for (auto function = LLVMGetFirstFunction(module); function;
       function = LLVMGetNextFunction(function)) {
    if (LLVMGetEnumAttributeAtIndex(function, LLVMAttributeFunctionIndex, sanitizeKind)) {
      sanitize = true;
      break;
    }
  }
  plew::native::LlvmProgress progress(trace != 0);
  bool verbose = verboseLlvmTrace(trace);
  if (format == NativeObjectFormat::ThinLTO && sanitize) {
    std::fprintf(stderr, "plew: ThinLTO compiler objects do not support sanitizer output; use the ordinary object path\n");
    return 1;
  }
  if (!optimize(module, machine.get(), PLEW_LLVM_PIPELINE, "ir-shared", progress, verbose))
    return 1;

  LLVMMemoryBufferRef buffer = nullptr;
  auto object = std::unique_ptr<LLVMOpaqueMemoryBuffer,
                               decltype(&LLVMDisposeMemoryBuffer)>(nullptr, LLVMDisposeMemoryBuffer);
  llvm::SmallString<0> thinBytes;
  const char *data = nullptr;
  size_t size = 0;
  if (format == NativeObjectFormat::ThinLTO) {
    auto &ir = *llvm::unwrap(module);
    auto *target = reinterpret_cast<llvm::TargetMachine *>(machine.get());
    const auto selectedCpu = target->getTargetCPU().empty() ? "generic" : target->getTargetCPU().str();
    for (auto &function : ir) {
      if (function.isDeclaration()) continue;
      if (!function.hasFnAttribute("target-cpu"))
        function.addFnAttr("target-cpu", selectedCpu);
      if (!function.hasFnAttribute("target-features"))
        function.addFnAttr("target-features", target->getTargetFeatureString());
    }
    if (!ir.getModuleFlag("EnableSplitLTOUnit"))
      ir.addModuleFlag(llvm::Module::Error, "EnableSplitLTOUnit", 0U);
    // Mach-O LTO requires a platform triple rather than a Darwin kernel
    // spelling. Keep the same LLVM-derived deployment floor as native objects;
    // this is not a new SDK or deployment-target selection policy.
    const std::string originalTriple = LLVMGetTarget(module);
    auto restoreTriple = llvm::make_scope_exit([&] { LLVMSetTarget(module, originalTriple.c_str()); });
    llvm::Triple serializedTriple(originalTriple);
    if (serializedTriple.getOS() == llvm::Triple::Darwin) {
      llvm::VersionTuple version;
      if (!serializedTriple.getMacOSXVersion(version)) {
        std::fprintf(stderr, "plew: cannot represent native Darwin target for ThinLTO\n");
        return 1;
      }
      serializedTriple.setOSName("macosx" + version.getAsString());
      LLVMSetTarget(module, serializedTriple.str().c_str());
    }
    llvm::raw_svector_ostream stream(thinBytes);
    if (!optimize(module, machine.get(), "thinlto-pre-link<O2>", "thinlto-prelink", progress, verbose, &stream) ||
        !verify(module))
      return 1;
    data = thinBytes.data();
    size = thinBytes.size();
  } else {
    // Preserve the ordinary object pipeline and sanitizer ordering exactly.
    if (!optimize(module, machine.get(), "default<O2>", "ir-o2", progress, verbose) ||
        (sanitize && !optimize(module, machine.get(), "asan", "asan", progress, verbose)) ||
        !verify(module))
      return 1;
    char *error = nullptr;
    if (emitObjectBuffer(machine.get(), module, progress, &error, &buffer)) {
      Message message(error);
      std::fprintf(stderr, "plew: LLVM object generation failed: %s\n", error);
      return 1;
    }
    object.reset(buffer);
    data = LLVMGetBufferStart(buffer);
    size = LLVMGetBufferSize(buffer);
  }
  if (size == 0) {
    std::fprintf(stderr, "plew: LLVM produced an empty object\n");
    return 1;
  }
  FILE *file = std::fopen(output, "wb");
  if (!file) {
    std::perror(output);
    return 1;
  }
  bool complete = std::fwrite(data, 1, size, file) == size;
  if (std::fclose(file) != 0)
    complete = false;
  if (!complete) {
    std::fprintf(stderr, "plew: cannot write object: %s\n", output);
    std::remove(output);
    return 1;
  }
  return 0;
}

extern "C" int plew_llvm_emit_object(LLVMModuleRef module, const char *output,
                                     const char *cpu, int trace) {
  return emitArtifact(module, output, cpu, trace, NativeObjectFormat::Machine);
}

extern "C" int plew_llvm_emit_thinlto_object(LLVMModuleRef module, const char *output,
                                             const char *cpu, int trace) {
  return emitArtifact(module, output, cpu, trace, NativeObjectFormat::ThinLTO);
}
