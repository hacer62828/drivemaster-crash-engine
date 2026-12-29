# DriveMaster Crash Engine

**DriveMaster Crash Engine** is the dedicated real-time vehicle deformation and crash-physics system for DriveMaster. Its simulation core is intended to be written in NexLang, using NexLang's own compiler and native backend.

The target is an independent structural vehicle simulation: vehicles are node-and-beam systems, and impacts produce localized, progressive deformation that updates while the game runs. This project does not use or copy BeamNG's proprietary engine or source.

> **Current status:** the repository has a NexLang-owned beam-solver kernel in src/nexlang/beam_solver.nex. CI checks it, runs it in NexLang's Stage 0 VM, builds a Linux x86-64 native executable and checks the same deterministic output from both. The compiler supports the scalar math/functions needed by this kernel. This is the first executable solver component, not the complete world or vehicle solver. There is still no exported engine ABI, native shared library, Godot GDExtension or live DriveMaster deformation.

## Repositories

- Game: https://github.com/hacer62828/drivemaster
- Language/compiler: https://github.com/hacer62828/NexLang
- This engine: https://github.com/hacer62828/drivemaster-crash-engine

## Goals

- Real-time soft-body-inspired vehicle deformation.
- Structural nodes, beams, constraints and material profiles.
- Localized impact response based on contact point, normal, relative velocity and impulse.
- Progressive crumpling, beam failure and detachable parts.
- Suspension, wheel, steering and chassis damage states.
- Stable fixed-step simulation with render interpolation.
- Multiple cars in the same physics world.
- Deterministic replay-friendly snapshots where practical.
- Desktop and Android support through target-specific NexLang builds.

## Architecture

DriveMaster (Godot) collects contacts and renders state. A future thin Godot GDExtension transports fixed-width data through a versioned C ABI. The NexLang native engine owns simulation decisions and returns snapshots/events. The adapter is data transport only; it must not implement an alternate damage solver.

## Executable NexLang kernel

src/nexlang/beam_solver.nex currently provides scalar NexLang functions for:

- 3D vector length using NexLang sqrt(f64).
- Beam strain from endpoint positions and rest length.
- Stiffness-limited beam correction.
- Inverse-mass-weighted endpoint displacement.
- Yield-based damage accumulation and clamping.
- Beam break threshold evaluation.

The kernel includes a deterministic regression case. Crash Engine CI checks the source, runs it through the NexLang VM, builds it with the NexLang-owned Linux x86-64 backend and compares the native result. The solver is written in NexLang; the existing Python reference solver remains a test oracle only.

This kernel does not yet hold arrays of nodes/beams, ingest live DriveMaster contact buffers, advance a complete world, publish snapshots, or detach/update vehicle parts. src/nexlang/soft_body.nex remains a design-stage full solver scaffold.

## Repository layout

- docs/architecture.md — simulation architecture
- docs/integration-api.md — ABI, lifecycle and Godot boundary
- docs/solver-spec.md — solver equations and constraints
- docs/vehicle-definition-format.md — structural vehicle authoring contract
- docs/platform-target-matrix.md — planned native library targets and acceptance gates
- docs/roadmap.md — implementation stages and exit gates
- include/dme_abi.h — versioned native ABI contract, not yet implemented by a binary
- src/nexlang/beam_solver.nex — executable scalar solver kernel
- src/nexlang/soft_body.nex — full solver design scaffold, not currently compilable
- tests/ — ABI smoke check and solver contract fixtures/reference tests

## DriveMaster status

The previous GDScript damage/deformation path has been removed from DriveMaster. The game retains ordinary Godot rigid-body collision response and crash audio. Its bridge buffers collision telemetry and can forward it to a future DriveMasterCrashEngine extension. DriveMaster reads contact points, normals, relative contact velocities and impulses from Godot's physics contact manifold and converts them into the vehicle-local frame.

There is currently no crash-engine shared library, GDExtension binary or live deformation. The game's collision telemetry is real, but the game is not presented as having working crash-engine physics yet.

## NexLang compiler dependency

The solver is NexLang source, not a C++/Rust rewrite or a wrapper around another compiler. The permanent NexLang compiler must own its frontend, typed IR, optimizer, native instruction selection, ABI lowering and shared-library writer. The current Python Stage 0 seed is temporary bootstrap machinery. It now supports the functions and f64 math used by the beam kernel, but it does not yet support structs, arrays/slices, exported C ABI functions or native shared-library output.

The full engine cannot be packaged until those language and compiler features exist. See the NexLang compiler architecture and self-hosting contract.

## Design principle

**The simulation is NexLang. Godot displays it.**
