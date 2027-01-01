# Implementation Roadmap

## Phase 0 — contracts, telemetry bridge and first executable kernel

- [x] Establish separate crash-engine repository.
- [x] Document solver architecture and game integration boundary.
- [x] Define NexLang ownership and production ABI requirements.
- [x] Define versioned production C ABI contract in dme_abi.h.
- [x] Define separate experimental packed-buffer kernel ABI in dme_kernel_abi.h.
- [x] Add ABI layout assertions for both headers.
- [x] Remove the previous DriveMaster GDScript damage/deformation path.
- [x] Add bounded Godot collision telemetry bridge and headless contract test.
- [x] Read real contact-manifold data (point, normal, relative contact velocity and impulse).
- [x] Add executable NexLang beam math functions.
- [x] Build and load a native ELF shared library using NexLang's own backend.
- [x] Test exported functions through C-compatible caller-owned buffers.
- [x] Add float32 and f64 single-beam kernels.
- [x] Add preflight-validated batched iterative beam constraints and per-step damage.
- [x] Add localized contact impulse distribution.
- [x] Add a one-step world function with contact, gravity/velocity integration and beam solving.
- [x] Compile/run kernel tests in NexLang VM and native Linux x86-64 CI.
- [ ] Finalize target OS/CPU support matrix.

## Phase 1 — NexLang language/compiler prerequisites

- [x] Implement scalar typed functions, parameters, calls, recursion and return checking in Stage 0.
- [x] Implement i64/f64 arithmetic, comparisons, sqrt and native f64 formatting.
- [x] Implement lexical scopes, shadowing, short-circuit boolean operators, break and continue.
- [x] Implement unsafe pointer-buffer access for 64/32-bit integers, f32/f64 and pointers.
- [x] Emit Linux x86-64 executables and limited ELF shared libraries with exported functions.
- [x] Add bounded borrowed byte spans and typed f32/f64/u32/i64 access in the NexLang frontend (limited to an experimental ABI).
- [ ] Define and implement ownership/borrowing and complete memory semantics.
- [ ] Implement module loading, imports, visibility and diagnostics.
- [ ] Implement typed NexIR, verifier and optimizer in NexLang.
- [ ] Implement lexer, parser, semantic analysis, VM, native code generation and artifact writers in NexLang source.
- [x] Add fixed-width exported scalar/buffer C ABI wrappers and native shared-library output for the supported signature subset.
- [ ] Implement complete C ABI layouts/calling conventions, relocatable objects and general linking.
- [x] Add native shared-library ABI tests that load exported .nexl symbols and check bounds handling.
- [ ] Add compiler, VM, ABI and cross-target conformance tests.
- [ ] Bootstrap the first compiler, compile it with itself, and verify reproducible self-hosting.
- [ ] Move normal builds off the temporary Python Stage 0 seed.

## Phase 2 — standalone crash solver

- [x] Implement and execute scalar beam-math kernels.
- [x] Implement packed node/beam buffers and bounds/reference preflight.
- [x] Implement bounded iterative beam constraints.
- [x] Implement per-beam peak strain, damage accumulation and break marking.
- [x] Implement localized contact impulse distribution.
- [x] Implement a one-call world step with gravity and solver pass.
- [ ] Implement fixed-step accumulator and bounded catch-up scheduling.
- [ ] Implement finite/NaN/Inf checks and pathological-load limits.
- [ ] Implement velocity damping and constraint velocity correction.
- [ ] Implement contact-ID deduplication across frames/vehicles.
- [ ] Implement snapshots and beam/contact event buffers.
- [ ] Run every fixture in tests/solver_contract.json against the new .nexl solver.
- [ ] Add deterministic replay, high-load and long-duration stress tests.

## Phase 3 — vehicle systems

- [x] Generate a generic 45-node/128-beam structure from imported vertex bounds with no per-car script.
- [x] Generate a normalized four-node influence map for each visible vertex.
- [ ] Replace the coarse bounding-box lattice with component/topology-aware chassis reconstruction.
- [ ] Detect wheels, hubs, steering, suspension and separate parts from model structure.
- [ ] Implement panel groups and visual deformation mappings.
- [ ] Implement part anchors, attachment constraints and safe rigid-body handoff.
- [ ] Implement suspension and wheel structures.
- [ ] Implement part/damage event streams and stable snapshots.
- [ ] Author and validate structural profiles for each DriveMaster vehicle.
- [ ] Add configurable mobile/desktop simulation quality tiers.

## Phase 4 — DriveMaster native integration

- [ ] Implement the production ABI in a native library.
- [ ] Implement a thin Godot GDExtension adapter.
- [ ] Register each car's structural definition with the engine.
- [ ] Advance the engine on a fixed simulation clock.
- [ ] Apply engine snapshots to meshes and detached parts.
- [ ] Ensure there is one authoritative chassis-impact response, not two competing solvers.
- [ ] Verify a real collision deforms the correct vehicle region in-game.
- [ ] Validate Windows/Linux/Android exports separately.

## Phase 5 — advanced simulation

- [ ] Improve multi-contact stability and high-speed collision handling.
- [ ] Add glass, tire, suspension and drivetrain failure models.
- [ ] Add replay snapshots and crash telemetry tooling.
- [ ] Profile and optimize node/beam counts, solver iterations and mesh updates.
- [ ] Add multiplayer synchronization only after local simulation is stable.

## Exit criteria

A phase is complete only when code exists, relevant tests pass and behavior is verified in the target runtime. Design documents, ABI declarations and pseudocode do not count as a working physics engine. Phase 0 now includes a tested experimental shared-library solver with a one-step world function, but the complete production ABI, vehicle solver and Godot integration are not complete.
