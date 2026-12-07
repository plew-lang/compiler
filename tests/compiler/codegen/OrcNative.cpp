#include "../../../native/llvm_backend.h"
#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <memory>
#include <string>
#include <llvm-c/Target.h>
#include <llvm-c/TargetMachine.h>
#include <llvm/IR/DiagnosticHandler.h>
#include <llvm/IR/LLVMContext.h>
#include <llvm/IR/ValueHandle.h>

static int hostCalls;
extern "C" int64_t hostBump() { return ++hostCalls; }

static std::string nativeLayout() {
  char *triple = LLVMGetDefaultTargetTriple();
  LLVMTargetRef target = nullptr;
  char *error = nullptr;
  assert(LLVMGetTargetFromTriple(triple, &target, &error) == 0);
  auto machine = LLVMCreateTargetMachine(target, triple, "", "",
      LLVMCodeGenLevelDefault, LLVMRelocPIC, LLVMCodeModelDefault);
  assert(machine);
  auto layout = LLVMCreateTargetDataLayout(machine);
  char *text = LLVMCopyStringRepOfTargetData(layout);
  std::string result(text);
  LLVMDisposeMessage(text);
  LLVMDisposeTargetData(layout);
  LLVMDisposeTargetMachine(machine);
  LLVMDisposeMessage(triple);
  return result;
}

static LLVMModuleRef layoutModule(LLVMContextRef context, const char *layout) {
  auto module = LLVMModuleCreateWithNameInContext("layout", context);
  if (layout) LLVMSetDataLayout(module, layout);
  auto type = LLVMInt64TypeInContext(context);
  auto signature = LLVMFunctionType(type, nullptr, 0, 0);
  auto function = LLVMAddFunction(module, "layoutValue", signature);
  auto builder = LLVMCreateBuilderInContext(context);
  LLVMPositionBuilderAtEnd(builder, LLVMAppendBasicBlockInContext(context, function, "entry"));
  LLVMBuildRet(builder, LLVMConstInt(type, 7, 0));
  LLVMDisposeBuilder(builder);
  return module;
}

static LLVMModuleRef layoutDeclarationModule(LLVMContextRef context, const char *layout) {
  auto module = LLVMModuleCreateWithNameInContext("layout-declarations", context);
  if (layout) LLVMSetDataLayout(module, layout);
  auto integer = LLVMInt64TypeInContext(context);
  auto signature = LLVMFunctionType(integer, nullptr, 0, 0);
  auto function = LLVMAddFunction(module, "layoutDeclaration", signature);
  auto identity = LLVMValueAsMetadata(LLVMConstInt(integer, 1, 0));
  LLVMGlobalSetMetadata(function, LLVMGetMDKindIDInContext(context, "plew.body", 9),
                        LLVMMDNodeInContext2(context, &identity, 1));
  return module;
}

static int unusedPrepare(uint64_t, uint64_t, LLVMModuleRef *, LLVMContextRef *) {
  assert(false && "declaration registration and lookup must not prepare a body");
  return 1;
}

static void checkLayouts(const char *objectPath) {
  auto initializer = plew_llvm_jit_create();
  assert(initializer);
  plew_llvm_jit_destroy(initializer);
  const auto native = nativeLayout();
  for (const char *layout : {static_cast<const char *>(nullptr), native.c_str(), "e-p:32:32"}) {
    bool compatible = !layout || native == layout;
    auto context = LLVMContextCreate();
    auto module = layoutModule(context, layout);
    auto previous = std::fopen(objectPath, "wb");
    assert(previous);
    assert(std::fwrite("kept", 1, 4, previous) == 4);
    std::fclose(previous);
    assert((plew_llvm_emit_object(module, objectPath, "", 0) == 0) == compatible);
    if (!compatible) {
      // Object output borrows the pair and preserves both layout and output.
      assert(std::strcmp(LLVMGetDataLayoutStr(module), layout) == 0);
      char bytes[5] = {};
      auto file = std::fopen(objectPath, "rb");
      assert(file && std::fread(bytes, 1, 5, file) == 4);
      std::fclose(file);
      assert(std::strcmp(bytes, "kept") == 0);
    }
    LLVMDisposeModule(module);
    LLVMContextDispose(context);

    auto jit = plew_llvm_jit_create();
    assert(jit);
    context = LLVMContextCreate();
    module = layoutModule(context, layout);
    // Admission consumes both handles on success and failure; ASan/LSan checks cleanup.
    assert((plew_llvm_jit_add(jit, module, context) == 0) == compatible);
    assert(bool(plew_llvm_jit_failed(jit)) == !compatible);
    if (compatible) {
      auto address = plew_llvm_jit_lookup(jit, "layoutValue");
      assert(address);
      auto execute = reinterpret_cast<int64_t (*)()>(static_cast<uintptr_t>(address));
      assert(execute() == 7);
    } else {
      assert(plew_llvm_jit_lookup(jit, "layoutValue") == 0);
    }
    plew_llvm_jit_destroy(jit);

    jit = plew_llvm_jit_create();
    assert(jit);
    context = LLVMContextCreate();
    module = layoutDeclarationModule(context, layout);
    const char *label = !layout ? "absent" : compatible ? "matching" : "incompatible";
    std::fprintf(stderr, "CHECK declaration-layout %s\n", label);
    assert((plew_llvm_jit_declarations(jit, module, context, unusedPrepare, 0) == 0) == compatible);
    assert(bool(plew_llvm_jit_failed(jit)) == !compatible);
    assert(bool(plew_llvm_jit_lookup(jit, "layoutDeclaration")) == compatible);
    std::fprintf(stderr, "END declaration-layout %s\n", label);
    plew_llvm_jit_destroy(jit);
  }
  std::remove(objectPath);
}

static void checkTargetDescriptions(const char *objectPath) {
  char *generic = plew_llvm_native_data_layout("");
  assert(generic[0] && nativeLayout() == generic);
  char *cpu = LLVMGetHostCPUName();
  char *selected = plew_llvm_native_data_layout(cpu);
  assert(selected[0]);
  auto context = LLVMContextCreate();
  auto module = layoutModule(context, selected);
  assert(plew_llvm_emit_object(module, objectPath, cpu, 0) == 0);
  assert(std::strcmp(LLVMGetDataLayoutStr(module), selected) == 0);
  LLVMDisposeModule(module);
  LLVMContextDispose(context);
  LLVMDisposeMessage(cpu);
  LLVMDisposeMessage(selected);
  LLVMDisposeMessage(generic);

  auto jit = plew_llvm_jit_create();
  assert(jit);
  char *triple = plew_llvm_jit_target_triple(jit);
  char *layout = plew_llvm_jit_data_layout(jit);
  assert(triple[0] && layout[0]);
  context = LLVMContextCreate();
  module = layoutModule(context, layout);
  LLVMSetTarget(module, triple);
  assert(plew_llvm_jit_add(jit, module, context) == 0);
  auto address = plew_llvm_jit_lookup(jit, "layoutValue");
  assert(address);
  auto execute = reinterpret_cast<int64_t (*)()>(static_cast<uintptr_t>(address));
  assert(execute() == 7);
  plew_llvm_jit_destroy(jit);
  // The description is copied/owned, not borrowed from the destroyed engine.
  assert(triple[0] && layout[0]);
  LLVMDisposeMessage(triple);
  LLVMDisposeMessage(layout);
  triple = plew_llvm_jit_target_triple(nullptr);
  layout = plew_llvm_jit_data_layout(nullptr);
  assert(!triple[0] && !layout[0]);
  LLVMDisposeMessage(triple);
  LLVMDisposeMessage(layout);
}

static void addStorage(PlewLlvmJit *jit) {
  auto context = LLVMContextCreate();
  auto module = LLVMModuleCreateWithNameInContext("storage", context);
  auto type = LLVMInt64TypeInContext(context);
  auto global = LLVMAddGlobal(module, type, "counter");
  LLVMSetInitializer(global, LLVMConstInt(type, 40, 0));
  assert(plew_llvm_jit_add(jit, module, context) == 0);
}

static void addNext(PlewLlvmJit *jit) {
  auto context = LLVMContextCreate();
  auto module = LLVMModuleCreateWithNameInContext("callee", context);
  auto type = LLVMInt64TypeInContext(context);
  auto signature = LLVMFunctionType(type, nullptr, 0, 0);
  auto host = LLVMAddFunction(module, "hostBump", signature);
  auto function = LLVMAddFunction(module, "next", signature);
  auto global = LLVMAddGlobal(module, type, "counter");
  auto builder = LLVMCreateBuilderInContext(context);
  LLVMPositionBuilderAtEnd(builder, LLVMAppendBasicBlockInContext(context, function, "entry"));
  LLVMBuildCall2(builder, signature, host, nullptr, 0, "");
  auto old = LLVMBuildLoad2(builder, type, global, "old");
  auto value = LLVMBuildAdd(builder, old, LLVMConstInt(type, 1, 0), "value");
  LLVMBuildStore(builder, value, global);
  LLVMBuildRet(builder, value);
  LLVMDisposeBuilder(builder);
  assert(plew_llvm_jit_add(jit, module, context) == 0);
}

static void addEntry(PlewLlvmJit *jit) {
  auto context = LLVMContextCreate();
  auto module = LLVMModuleCreateWithNameInContext("caller", context);
  auto signature = LLVMFunctionType(LLVMInt64TypeInContext(context), nullptr, 0, 0);
  auto next = LLVMAddFunction(module, "next", signature);
  auto function = LLVMAddFunction(module, "entry", signature);
  auto builder = LLVMCreateBuilderInContext(context);
  LLVMPositionBuilderAtEnd(builder, LLVMAppendBasicBlockInContext(context, function, "entry"));
  LLVMBuildCall2(builder, signature, next, nullptr, 0, "");
  LLVMBuildRet(builder, LLVMBuildCall2(builder, signature, next, nullptr, 0, "value"));
  LLVMDisposeBuilder(builder);
  assert(plew_llvm_jit_add(jit, module, context) == 0);
}

static void checkMemoryIntrinsics() {
  auto jit = plew_llvm_jit_create();
  assert(jit);
  auto context = LLVMContextCreate();
  auto module = LLVMModuleCreateWithNameInContext("memory", context);
  auto pointer = LLVMPointerTypeInContext(context, 0);
  LLVMTypeRef parameters[] = {pointer, pointer, LLVMInt64TypeInContext(context)};
  auto signature = LLVMFunctionType(LLVMVoidTypeInContext(context), parameters, 3, 0);
  auto function = LLVMAddFunction(module, "copyMoveClear", signature);
  auto builder = LLVMCreateBuilderInContext(context);
  LLVMPositionBuilderAtEnd(builder, LLVMAppendBasicBlockInContext(context, function, "entry"));
  auto destination = LLVMGetParam(function, 0);
  auto source = LLVMGetParam(function, 1);
  auto size = LLVMGetParam(function, 2);
  LLVMBuildMemCpy(builder, destination, 1, source, 1, size);
  LLVMBuildMemSet(builder, source, LLVMConstInt(LLVMInt8TypeInContext(context), 0, 0), size, 1);
  LLVMBuildMemMove(builder, source, 1, destination, 1, size);
  LLVMBuildRetVoid(builder);
  LLVMDisposeBuilder(builder);
  // The input IR contains intrinsics, not explicit libc imports.
  assert(!LLVMGetNamedFunction(module, "memcpy"));
  assert(!LLVMGetNamedFunction(module, "memmove"));
  assert(!LLVMGetNamedFunction(module, "memset"));
  assert(plew_llvm_jit_add(jit, module, context) == 0);
  auto address = plew_llvm_jit_lookup(jit, "copyMoveClear");
  assert(address);
  auto execute = reinterpret_cast<void (*)(void *, void *, uint64_t)>(static_cast<uintptr_t>(address));
  unsigned char sourceBytes[513], destinationBytes[513];
  for (unsigned i = 0; i < sizeof(sourceBytes); ++i) sourceBytes[i] = i % 251;
  execute(destinationBytes, sourceBytes, sizeof(sourceBytes));
  for (unsigned i = 0; i < sizeof(sourceBytes); ++i) {
    assert(sourceBytes[i] == i % 251);
    assert(destinationBytes[i] == i % 251);
  }
  // Runtime support does not make unrelated process symbols available.
  assert(plew_llvm_jit_lookup(jit, "hostBump") == 0);
  plew_llvm_jit_destroy(jit);
}

enum class PreparationCase : uint64_t {
  Success,
  FailureWithoutOutput,
  FailureWithOutput,
  FailureWithContext,
  SuccessWithoutOutput,
};

class ObservedFunction : public llvm::CallbackVH {
public:
  void watch(LLVMValueRef function) { setValPtr(llvm::unwrap(function)); }
  void deleted() override {
    std::fputs("test disposal: module function destroyed\n", stderr);
    setValPtr(nullptr);
  }
};

struct ObservedContext : llvm::DiagnosticHandler {
  ~ObservedContext() override {
    std::fputs("test disposal: context destroyed\n", stderr);
  }
};

static int prepareDeferred(uint64_t session, uint64_t, LLVMModuleRef *module,
                           LLVMContextRef *context) {
  auto scenario = static_cast<PreparationCase>(session);
  if (scenario == PreparationCase::Success ||
      scenario == PreparationCase::FailureWithOutput ||
      scenario == PreparationCase::FailureWithContext)
    *context = LLVMContextCreate();
  if (scenario == PreparationCase::Success || scenario == PreparationCase::FailureWithOutput)
    *module = layoutModule(*context, nullptr);
  if (scenario == PreparationCase::FailureWithOutput || scenario == PreparationCase::FailureWithContext)
    llvm::unwrap(*context)->setDiagnosticHandler(std::make_unique<ObservedContext>());
  if (scenario == PreparationCase::FailureWithOutput) {
    static ObservedFunction observed;
    auto function = LLVMGetNamedFunction(*module, "layoutValue");
    observed.watch(function);
    LLVMAppendBasicBlockInContext(*context, function, "incomplete");
  }
  if (scenario == PreparationCase::FailureWithoutOutput ||
      scenario == PreparationCase::FailureWithOutput ||
      scenario == PreparationCase::FailureWithContext) {
    std::fputs("test compiler callback: body rejected\n", stderr);
    return 1;
  }
  return 0;
}

static void checkDeferred(PreparationCase scenario) {
  auto jit = plew_llvm_jit_create();
  assert(jit);
  assert(plew_llvm_jit_defer(jit, "layoutValue", 1, prepareDeferred,
                            static_cast<uint64_t>(scenario)) == 0);
  auto address = plew_llvm_jit_lookup(jit, "layoutValue");
  assert(address);
  auto execute = reinterpret_cast<int64_t (*)()>(static_cast<uintptr_t>(address));
  auto result = execute();
  assert(scenario == PreparationCase::Success && result == 7);
  assert(!plew_llvm_jit_failed(jit));
  plew_llvm_jit_destroy(jit);
}

int main(int argc, char **argv) {
  if (argc == 3) {
    const std::string mode(argv[2]);
    if (mode == "failure-without-output")
      checkDeferred(PreparationCase::FailureWithoutOutput);
    else if (mode == "failure-with-output")
      checkDeferred(PreparationCase::FailureWithOutput);
    else if (mode == "failure-with-context")
      checkDeferred(PreparationCase::FailureWithContext);
    else if (mode == "success-without-output")
      checkDeferred(PreparationCase::SuccessWithoutOutput);
    else
      assert(false && "unknown callback test mode");
    return 0;
  }
  assert(argc == 2);
  checkLayouts(argv[1]);
  checkTargetDescriptions(argv[1]);
  checkMemoryIntrinsics();
  checkDeferred(PreparationCase::Success);
  auto jit = plew_llvm_jit_create();
  assert(jit);
  assert(plew_llvm_jit_define(jit, "hostBump", reinterpret_cast<uintptr_t>(&hostBump), 1) == 0);
  addEntry(jit); // Definitions may arrive in either dependency order.
  addStorage(jit);
  addNext(jit);
  assert(hostCalls == 0);
  auto address = plew_llvm_jit_lookup(jit, "entry");
  assert(address && hostCalls == 0);
  auto entry = reinterpret_cast<int64_t (*)()>(static_cast<uintptr_t>(address));
  assert(entry() == 42 && hostCalls == 2);
  assert(entry() == 44 && hostCalls == 4);
  assert(plew_llvm_jit_lookup(jit, "entry") == address);
  assert(plew_llvm_jit_lookup(jit, "missing") == 0);
  assert(plew_llvm_jit_lookup(jit, "entry") == 0);
  auto context = LLVMContextCreate();
  auto module = LLVMModuleCreateWithNameInContext("rejected", context);
  assert(plew_llvm_jit_add(jit, module, context) != 0); // Still consumes both.
  plew_llvm_jit_destroy(jit);

  jit = plew_llvm_jit_create();
  assert(jit);
  assert(plew_llvm_jit_define(jit, "hostBump", reinterpret_cast<uintptr_t>(&hostBump), 1) == 0);
  assert(plew_llvm_jit_define(jit, "hostBump", reinterpret_cast<uintptr_t>(&hostBump), 1) != 0);
  assert(plew_llvm_jit_lookup(jit, "hostBump") == 0);
  plew_llvm_jit_destroy(jit);

  jit = plew_llvm_jit_create();
  assert(jit);
  context = LLVMContextCreate();
  module = LLVMModuleCreateWithNameInContext("invalid", context);
  auto signature = LLVMFunctionType(LLVMVoidTypeInContext(context), nullptr, 0, 0);
  auto broken = LLVMAddFunction(module, "broken", signature);
  LLVMAppendBasicBlockInContext(context, broken, "unterminated");
  assert(plew_llvm_jit_add(jit, module, context) != 0);
  assert(plew_llvm_jit_lookup(jit, "broken") == 0);
  plew_llvm_jit_destroy(jit);
}
