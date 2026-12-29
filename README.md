# DriveMaster Crash Engine

**DriveMaster Crash Engine** is the dedicated real-time vehicle deformation and crash-physics system for DriveMaster. Its simulation core is written in NexLang source and compiled by the NexLang-owned Stage 0 native backend.

The target is an independent structural vehicle simulation: vehicles are node-and-beam systems, and impacts produce localized, progressive deformation that updates while the game runs. This project does not use or copy BeamNG's proprietary engine or source.

> **Current status:** the repository contains an executable NexLang solver kernel and an experimental Linux x86-64 ELF shared library. CI compiles the source in the NexLang VM and native compiler, loads the .so, and calls its exported functions using C-compatible caller-owned buffers. Tests cover beam math, float32/f64 buffers, batched iterative beam constraints, localized contact impulse distribution, and a one-step world function with gravity and beam solving. This is a tested solver slice, not a finished production engine. There is still no Godot GDExtension or live DriveMaster deformation.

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

DriveMaster (Godot) collects contacts and renders state. A future thin Godot GDExtension transports fixed-width data through a versioned production C ABI. The NexLang native engine owns simulation decisions and returns snapshots/events. The adapter is data transport only; it must not implement an alternate damage solver.

## Executable NexLang kernel

src/nexlang/beam_solver.nex contains the following executable components:

- 3D vector length, beam strain and stiffness-limited correction using f64 functions.
- Inverse-mass-weighted endpoint displacement.
- Yield-based damage accumulation, peak-strain tracking and beam-break evaluation.
- Single-beam f64 and float32 buffer entry points.
- Batched beam constraints over caller-owned node and beam arrays, with 1–16 bounded iterations and validation before mutation.
- Localized contact impulse distribution over nearby dynamic nodes using distance falloff and inverse mass.
- A one-step world entry point that validates queued contact and beam inputs, applies contact impulses, integrates gravity/velocity into positions and runs the iterative beam solver.

The host owns the packed buffers. The kernel does not allocate or retain their pointers. Current native tests load the generated .so and call all the above functions using ctypes with layouts matching include/dme_kernel_abi.h.

The current solver is deliberately small. It does not yet implement a vehicle-definition loader, complete world lifecycle, fixed-time accumulator/catch-up, contact-ID deduplication, damping/energy management, snapshots/events, panels/parts, suspension or detachments. The beam kernel is not yet a production vehicle solver. src/nexlang/soft_body.nex remains a design-stage full solver scaffold.

## Repository layout

- docs/architecture.md — simulation architecture and current boundaries
- docs/integration-api.md — experimental kernel ABI and future Godot boundary
- docs/solver-spec.md — solver equations, scope and validation
- docs/vehicle-definition-format.md — structural vehicle authoring contract
- docs/platform-target-matrix.md — planned native library targets and acceptance gates
- docs/roadmap.md — implementation stages and exit gates
- include/dme_abi.h — intended production world/vehicle/events ABI; not implemented by the current kernel
- include/dme_kernel_abi.h — implemented experimental packed-buffer ABI
- src/nexlang/beam_solver.nex — executable beam/contact/world-step kernel
- src/nexlang/soft_body.nex — full solver design scaffold, not currently compilable
- tests/test_nexlang_shared.py — loads and calls the NexLang-built shared library
- tests/ — ABI layout checks and solver contract fixtures/reference tests

## DriveMaster status

The previous GDScript damage/deformation path has been removed from DriveMaster. The game retains ordinary Godot rigid-body collision response and crash audio. Its bridge collects real collision telemetry (contact points, normals, relative contact-point velocities and impulses) and keeps a bounded diagnostic queue. It can forward contacts only when a future DriveMasterCrashEngine GDExtension is installed.

There is currently no GDExtension binary, no native solver loaded by the game and no live deformation. The game’s collision telemetry is real; the tested shared library is currently exercised by the Crash Engine CI harness, not by DriveMaster at runtime.

## NexLang compiler dependency

The solver is NexLang source, not a C++/Rust rewrite or a wrapper around another compiler. The permanent NexLang compiler must own its frontend, typed IR, optimizer, native instruction selection, ABI lowering and shared-library writer. The current Python Stage 0 seed is temporary bootstrap machinery. It now supports the functions, f64 math, unsafe pointer-buffer access and limited Linux shared-library exports required by this experimental kernel. It is not yet self-hosted and does not yet support first-class structs/arrays or the full production ABI.

The production engine cannot be packaged until the language and ABI features, remaining simulation systems and Godot adapter are complete.

## Design principle

**The simulation is NexLang. Godot displays it.**
