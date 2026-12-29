# DriveMaster Crash Engine

**DriveMaster Crash Engine** is the dedicated real-time vehicle deformation and crash-physics system for DriveMaster. Its simulation core is intended to be written in **Nexlang**, using Nexlang's own compiler and runtime.

The target is a BeamNG-inspired independent simulation: vehicles are structural node-and-beam systems, and impacts produce localized, progressive deformation that updates while the game runs. This project does not use or copy BeamNG's proprietary engine or source.

> **Current status:** the architecture, Nexlang solver design, versioned ABI, vehicle-definition contract and Godot telemetry bridge are in place. Nexlang now has an initial Stage 0 bytecode compiler/VM and a Nexlang-owned Linux x86-64 ELF backend for integer programs, but it does not yet support the systems-language features or C ABI shared-library output required by this solver. The executable solver and native Godot extension are therefore not built, and the game is not currently producing deformation.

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

The previous GDScript damage/deformation path has been removed from DriveMaster. The game retains ordinary Godot rigid-body collision response and crash audio. Its bridge now buffers bounded collision telemetry and can forward it to a future `DriveMasterCrashEngine` extension. DriveMaster now reads contact points, normals, relative contact velocities and impulses from Godot's physics contact manifold and converts them into the vehicle-local frame.

There is currently no crash-engine shared library, GDExtension binary or live deformation. The game's collision telemetry is real, but the game is not presented as having working crash-engine physics yet.

## Compiler requirement

Nexlang's 0.1 language/compiler does not yet support the complete systems feature set used by the proposed engine source. The Stage 0 lexer/parser, semantic checks, bytecode VM and first Linux x86-64 executable backend exist. The advanced typed frontend, NexIR, optimizer, native shared-library output and C ABI code generation still need implementation. The `.nex` files are design-stage source until the Nexlang compiler can build them.

## Design principle

**The simulation is Nexlang. Godot displays it.**
