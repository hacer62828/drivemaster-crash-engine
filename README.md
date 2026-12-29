# DriveMaster Crash Engine

**DriveMaster Crash Engine** is the dedicated real-time vehicle deformation and crash-physics system for DriveMaster. Its simulation core is intended to be written in **Nexlang**, using Nexlang's own compiler and runtime.

The goal is a BeamNG-inspired game simulation: vehicles are represented by connected structural nodes and beams, and impacts cause local deformation that updates continuously while the game is running. This is an independent implementation; it does not use or copy BeamNG's proprietary engine or source.

> **Status:** architecture and integration contract are being established. The Nexlang compiler/runtime is not implemented yet, so the simulation is not currently executable and is not yet connected to a playable DriveMaster build.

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
- Multiple cars colliding in the same physics world.
- Deterministic replay-friendly state snapshots where practical.
- Desktop and Android support through target-specific Nexlang builds.

## Architecture

```text
DriveMaster (Godot 4.3)
  vehicle visuals / input / camera / audio / HUD
                  |
           Crash Engine adapter
             stable C ABI
                  |
       Nexlang native engine library
                  |
       Nexlang-owned simulation core
        nodes / beams / constraints
        contacts / damage / detach
                  |
       per-frame state snapshots
                  |
       Godot updates meshes and parts
```

Godot remains responsible for rendering, input, audio, menus and scene management. The Nexlang engine owns the vehicle structural simulation and damage calculations. The adapter is only a transport layer; it must not become a second crash solver.

## Repository layout

- `docs/architecture.md` — simulation architecture and solver design
- `docs/integration-api.md` — game/engine boundary and C ABI contract
- `docs/roadmap.md` — implementation stages
- `src/nexlang/` — planned Nexlang simulation source
- `tests/` — future deterministic physics and regression tests

## Important implementation constraint

Nexlang's current language draft does not yet define all constructs needed by a physics engine (such as structs, arrays, functions, modules and numeric/vector operations), and its compiler is not implemented. Files under `src/nexlang/` are therefore **proposed Nexlang source design**, not currently compilable programs. The next Nexlang language/compiler work must add and implement the required features before this engine can run.

## Build status

There is no runnable engine binary, Godot extension or live game integration yet. Do not treat the current design as an implemented soft-body solver. The integration contract is designed so the game can connect once the Nexlang compiler can build a native library for each target.

## Design principle

**The simulation is Nexlang. Godot displays it.**