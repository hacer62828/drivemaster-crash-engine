# DriveMaster Crash Engine

An independent NexLang vehicle-structure and deformation engine for DriveMaster. The simulation source is NexLang; this project does not use or copy BeamNG's proprietary code or engine.

## Current branch status

The nexlang-auto-deform branch contains a working first .nexl engine port and a native shared-library test path. This is an experimental solver slice, not a finished production engine. It does not yet deform cars inside DriveMaster because there is no compiled Godot GDExtension or live game connection.

Verified code in this branch:
- NexLang beam math, inverse-mass corrections and strain-based beam damage.
- Bounded borrowed-buffer ABI and exported native functions from the newer NexLang compiler.
- Batched beam constraints, localized contact impulses, a one-call gravity/contact/beam world step and post-constraint velocity reconciliation.
- Generic automatic structure generation from raw mesh vertices: 45 nodes, 128 beams and a four-node normalized influence map for every vertex.
- External native tests for the ABI and generated structure.

The auto-rig is currently a generic bounding-box lattice. It is not yet a full reconstruction of a vehicle chassis and does not infer suspension, wheel hubs, material profiles, separate panels or detachable parts. BeamNG-level fidelity is a long-term target, not a claim about this prototype.

## Repositories

- Game: https://github.com/hacer62828/drivemaster
- Language/compiler: https://github.com/hacer62828/nexlang/tree/drivemaster-native-abi
- Crash engine: https://github.com/hacer62828/drivemaster-crash-engine/tree/nexlang-auto-deform

## NexLang sources

- src/nexlang/dme_engine.nexl — native exports and world API
- src/nexlang/modules/beam_math.nexl — beam and damage math
- src/nexlang/modules/auto_rig.nexl — geometry-derived structural lattice and vertex weights
- src/nexlang/beam_solver.nex — older executable source retained as a parity/reference baseline
- src/nexlang/soft_body.nex — earlier design scaffold, not the current build target

The compiler emits C11 as an internal intermediate representation and invokes a host C compiler for final shared-library linking. This does not move physics logic into C: the simulation remains in .nexl.

## Build and test

The GitHub Actions workflow builds the NexLang frontend, runs its tests, compiles the engine to a native library and calls the exported ABI from a separate test process.

    ./build/nexlang/nexlangc --check src/nexlang/dme_engine.nexl
    ./build/nexlang/nexlangc --shared src/nexlang/dme_engine.nexl -o build/libdme_nexlang.so
    python tests/test_dme_native.py build/libdme_nexlang.so

See docs/nexlang-0.3-kernel.md, docs/architecture.md, docs/integration-api.md and docs/roadmap.md.

## Current gaps before in-game deformation

The production vehicle/world ABI, fixed-step accumulator, damping and velocity correction, contact deduplication, stable snapshots/events, wheel/suspension/part structures, a native GDExtension adapter and multi-platform runtime builds remain unfinished. The library currently has Linux x86-64 CI coverage only.
