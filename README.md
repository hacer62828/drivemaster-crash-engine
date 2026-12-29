# DriveMaster Crash Engine

**DriveMaster Crash Engine** is the dedicated real-time vehicle deformation and crash-physics system for DriveMaster. Its simulation core is intended to be written in **Nexlang**, using Nexlang's own self-hosted compiler and native backend.

The target is an independent structural vehicle simulation: vehicles are node-and-beam systems, and impacts produce localized, progressive deformation that updates while the game runs. This project does not use or copy BeamNG's proprietary engine or source.

> **Current status:** the architecture, Nexlang solver design, versioned ABI, vehicle-definition contract and Godot telemetry bridge are in place. Nexlang currently has a temporary Stage 0 bootstrap, bytecode VM and a limited Nexlang-owned Linux x86-64 ELF backend. It is not yet self-hosted and does not yet support the systems features or C ABI shared-library output required by this solver. The executable solver and native Godot extension are therefore not built, and the game is not currently producing deformation.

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
- Desktop and Android support through target-specific Nexlang builds.

## Architecture

```text
DriveMaster (Godot 4.3)
  input / world / visuals / audio / HUD
                  |
       thin Godot GDExtension adapter
             versioned C ABI
                  |
       Nexlang native crash engine
      nodes / beams / contact solver
       damage / detach / snapshots
                  |
       stable state + event buffers
                  |
       DriveMaster updates meshes/parts
```

Godot remains responsible for rendering, input, audio, menus and scene management. Nexlang owns structural simulation and all damage decisions. The adapter is data transport only.

## Repository layout

- `docs/architecture.md` — simulation architecture
- `docs/integration-api.md` — ABI, lifecycle and Godot boundary
- `docs/solver-spec.md` — solver equations and constraints
- `docs/vehicle-definition-format.md` — structural vehicle authoring contract
- `docs/platform-target-matrix.md` — planned native library targets and acceptance gates
- `docs/roadmap.md` — implementation stages and exit gates
- `include/dme_abi.h` — versioned native ABI contract
- `src/nexlang/` — proposed Nexlang simulation source
- `tests/` — ABI smoke check and solver contract fixtures

## DriveMaster status

The previous GDScript damage/deformation path has been removed from DriveMaster. The game retains ordinary Godot rigid-body collision response and crash audio. Its bridge now buffers collision telemetry and can forward it to a future `DriveMasterCrashEngine` extension. DriveMaster reads contact points, normals, relative contact velocities and impulses from Godot's physics contact manifold and converts them into the vehicle-local frame.

There is currently no crash-engine shared library, GDExtension binary or live deformation. The game's collision telemetry is real, but the game is not presented as having working crash-engine physics yet.

## Nexlang compiler dependency

The solver is intended to be Nexlang source, not a C++/Rust rewrite or a wrapper around another compiler. Nexlang's permanent compiler must be implemented in Nexlang and own its frontend, typed IR, optimizer, native instruction selection, ABI lowering and shared-library writer. The current Python Stage 0 seed is temporary bootstrap machinery; it cannot yet compile this solver.

The solver source remains design-stage until the Nexlang compiler supports the required systems features, fixed-width types, f64, structs, arrays/slices, ownership rules, `repr(C)`, C-callable exports and native shared-library output. See the [Nexlang self-hosting contract](https://github.com/hacer62828/NexLang/blob/main/docs/compiler/self-hosting-contract.md).

## Design principle

**The simulation is Nexlang. Godot displays it.**
