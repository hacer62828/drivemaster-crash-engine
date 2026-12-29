# Implementation Roadmap

## Phase 0 — contracts
- [x] Establish separate crash-engine repository.
- [x] Document solver architecture and game integration boundary.
- [x] Define Nexlang ownership and ABI requirements.
- [ ] Finalize target OS/CPU support matrix.

## Phase 1 — Nexlang language/compiler prerequisites
- [ ] Add structs, enums, functions, modules and arrays to Nexlang.
- [ ] Add numeric types, vector math support or a standard math module.
- [ ] Implement parser, type checker, IR and bytecode/native compiler paths.
- [ ] Implement native shared-library export and C ABI calling conventions.
- [ ] Add compiler and ABI unit tests.

## Phase 2 — standalone crash solver
- [ ] Implement node and beam data structures in Nexlang.
- [ ] Implement stable fixed-step integration.
- [ ] Implement beam constraints and damping.
- [ ] Implement contact event ingestion.
- [ ] Implement localized impact response.
- [ ] Implement beam damage and failure.
- [ ] Add deterministic test fixtures and stress tests.

## Phase 3 — vehicle systems
- [ ] Add suspension and wheel structures.
- [ ] Add panel and detachable-part anchors.
- [ ] Add damage event stream and state snapshots.
- [ ] Add per-vehicle structural profiles.
- [ ] Add quality/performance tiers.

## Phase 4 — DriveMaster integration
- [ ] Build Nexlang engine as native libraries for each supported target.
- [ ] Implement thin Godot GDExtension adapter.
- [ ] Map DriveMaster vehicle structures and imported model vertices to engine nodes.
- [ ] Route collision contacts to the engine.
- [ ] Apply engine snapshots to meshes and detached parts.
- [ ] Disable the old GDScript damage solver only after parity tests pass.
- [ ] Validate Windows/Linux/Android exports separately.

## Phase 5 — advanced simulation
- [ ] Improve multi-contact stability and high-speed collision handling.
- [ ] Add glass, tire, suspension and drivetrain damage.
- [ ] Add replay snapshots and crash telemetry.
- [ ] Profile and optimize node/beam counts and solver iterations.
- [ ] Add multiplayer synchronization after local simulation is stable.

## Exit criteria

A phase is complete only when code exists, tests pass, and behavior is verified in the target runtime. Documentation or pseudocode alone does not count as a working physics engine.