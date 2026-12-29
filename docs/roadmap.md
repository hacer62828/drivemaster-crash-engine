# Implementation Roadmap

## Phase 0 — contracts and telemetry bridge

- [x] Establish separate crash-engine repository.
- [x] Document solver architecture and game integration boundary.
- [x] Define Nexlang ownership and ABI requirements.
- [x] Define a versioned C ABI with vehicle definitions, snapshots, events and error codes.
- [x] Define structural vehicle authoring data and validation rules.
- [x] Add solver-invariant fixtures and ABI header smoke checks.
- [x] Remove the previous DriveMaster GDScript damage/deformation path.
- [x] Add the bounded Godot collision telemetry bridge and headless contract test.
- [x] Replace approximate body-origin contact estimates with real contact-manifold data.
- [ ] Finalize target OS/CPU support matrix.

## Phase 1 — Nexlang language/compiler prerequisites

- [ ] Finalize the 0.2 systems grammar and memory/ownership semantics.
- [ ] Implement lexer, parser, source spans and diagnostics in the Nexlang compiler source.
- [ ] Implement symbol resolution and static type checking.
- [ ] Define and verify versioned NexIR with basic blocks and typed operations.
- [ ] Implement Nexlang bytecode format and VM in Nexlang.
- [ ] Implement Nexlang-owned native machine-code generation and object/executable writers.
- [ ] Implement C ABI layout, calling conventions and shared-library output.
- [ ] Add compiler, VM, ABI and cross-target conformance tests.
- [ ] Bootstrap the first compiler, compile it with itself, and verify reproducible self-hosting.
- [ ] Move normal builds off the temporary Python Stage 0 seed.

## Phase 2 — standalone crash solver

- [ ] Turn the design-stage node/beam/contact source into compilable Nexlang modules.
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

- [ ] Build Nexlang engine libraries for each supported OS/CPU/ABI.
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

A phase is complete only when code exists, relevant tests pass and behavior is verified in the target runtime. Design documents, ABI declarations and pseudocode do not count as a working physics engine. The current repository is contract-complete for the first integration milestone, not solver-complete.
