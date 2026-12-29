# Implementation Roadmap

## Phase 0 — contracts, telemetry bridge and first executable kernel

- [x] Establish separate crash-engine repository.
- [x] Document solver architecture and game integration boundary.
- [x] Define NexLang ownership and ABI requirements.
- [x] Define a versioned C ABI with vehicle definitions, snapshots, events and error codes.
- [x] Define structural vehicle authoring data and validation rules.
- [x] Add solver-invariant fixtures and ABI header smoke checks.
- [x] Remove the previous DriveMaster GDScript damage/deformation path.
- [x] Add the bounded Godot collision telemetry bridge and headless contract test.
- [x] Replace approximate body-origin contact estimates with real contact-manifold data.
- [x] Add an executable NexLang beam kernel using typed f64 functions and sqrt.
- [x] Compile/run the kernel in NexLang VM and native Linux x86-64 CI with matching expected output.
- [ ] Finalize target OS/CPU support matrix.

## Phase 1 — NexLang language/compiler prerequisites

- [x] Implement scalar typed functions, parameters, calls, recursion and return checking in Stage 0.
- [x] Implement f64 arithmetic/comparisons and sqrt in Stage 0 VM and Linux x86-64 backend.
- [ ] Implement strings/byte buffers, structs, arrays/slices and field/index access in NexLang.
- [ ] Define and implement ownership/borrowing and complete memory semantics.
- [ ] Implement module loading, imports, visibility and diagnostics.
- [ ] Implement lexer, parser, source spans and semantic analysis in NexLang source.
- [ ] Implement symbol resolution and full static type checking.
- [ ] Define and verify versioned NexIR with basic blocks and typed operations.
- [ ] Implement NexLang bytecode format and VM in NexLang.
- [ ] Implement NexLang-owned native machine-code generation and object/executable writers in NexLang.
- [ ] Implement C ABI layout, calling conventions and shared-library output.
- [ ] Add compiler, VM, ABI and cross-target conformance tests.
- [ ] Bootstrap the first compiler, compile it with itself, and verify reproducible self-hosting.
- [ ] Move normal builds off the temporary Python Stage 0 seed.

## Phase 2 — standalone crash solver

- [x] Implement and execute scalar beam-math kernels for length, strain, correction, endpoint movement, damage and break thresholds.
- [ ] Turn the design-stage node/beam/contact source into compilable NexLang modules.
- [ ] Implement node and beam arrays with bounds-safe access.
- [ ] Implement world accumulator, bounded fixed-step catch-up and snapshots.
- [ ] Implement stable node integration and beam constraints.
- [ ] Validate damping and energy behavior under repeated impacts.
- [ ] Implement contact ingestion, local-coordinate conversion and deduplication.
- [ ] Implement localized contact response with finite-value and load limits.
- [ ] Implement beam yielding, failure and event generation.
- [ ] Run every fixture in tests/solver_contract.json against the executable solver.
- [ ] Add deterministic replay, high-load and long-duration stress tests.

## Phase 3 — vehicle systems

- [ ] Implement panel groups and visual deformation mappings.
- [ ] Implement part anchors, attachment constraints and safe rigid-body handoff.
- [ ] Implement suspension and wheel structures.
- [ ] Implement part/damage event streams and stable snapshots.
- [ ] Author and validate structural profiles for each DriveMaster vehicle.
- [ ] Add configurable mobile/desktop simulation quality tiers.

## Phase 4 — DriveMaster native integration

- [ ] Build NexLang engine libraries for each supported OS/CPU/ABI.
- [ ] Implement a thin Godot GDExtension adapter for the versioned ABI.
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

A phase is complete only when code exists, relevant tests pass and behavior is verified in the target runtime. Design documents, ABI declarations and pseudocode do not count as a working physics engine. Phase 0 now includes a tested executable beam kernel, but the complete solver and Godot integration are not complete.
