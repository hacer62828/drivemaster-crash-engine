# Initial Native Target Matrix

This is the planned first target set for the Nexlang crash engine. A target is **planned**, not supported, until Nexlang can emit the library, the ABI conformance test passes on that target, and DriveMaster loads and exercises it in an actual build.

| Target | CPU | Object / library format | Calling convention | Intended artifact |
|---|---|---|---|---|
| Windows desktop | x86_64 | PE/COFF | Microsoft x64 | `.dll` |
| Linux desktop | x86_64 | ELF | System V AMD64 | `.so` |
| Android | arm64-v8a / AArch64 | ELF | AAPCS64 | `.so` inside APK |

## Backend order

1. **Linux x86_64** is the first native-backend engineering target because compiler and test workflows can run in a common CI environment.
2. **Windows x86_64** follows, with its own register/stack rules, relocations and PE/COFF writer.
3. **Android arm64-v8a** follows with AArch64 instruction selection, AAPCS64 lowering, ELF shared-library output and Android packaging validation.

The backends are Nexlang-owned implementations. They must not delegate code generation or object-file production to LLVM, GCC, Rust, a C++ compiler framework or another language's compiler backend. A temporary bootstrap may help build the first Nexlang compiler, but it is not the permanent code-generation backend.

## Per-target acceptance

Each target needs all of the following before being marked supported:
- compiler executable built from the repository's documented bootstrap/self-host path;
- compile and link a minimal Nexlang program;
- ABI conformance for exported functions, struct sizes, alignment and offsets;
- shared-library load test from a small host program;
- crash-engine tests for finite output and deterministic fixed-step behavior;
- DriveMaster platform build that loads the extension and completes a controlled collision test.

## Explicit non-goals for the first engine milestone

- No cross-platform binary reuse.
- No claim of support based only on successful compilation.
- No macOS artifact in the initial DriveMaster target set.
- No cloud service requirement for local compilation or execution.
