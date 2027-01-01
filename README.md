# DriveMaster Crash Engine

An independent NexLang vehicle-structure and deformation engine for DriveMaster. The simulation source is NexLang; this project does not use or copy BeamNG's proprietary code or engine.

## Current branch status

The nexlang-auto-deform branch contains an experimental .nexl solver and a Linux shared-library build. The matching DriveMaster feature branch contains a Godot 4.3 GDExtension and a per-vehicle component that calls the NexLang library. This is a working integration prototype, not a finished production engine or BeamNG-equivalent simulation.

Verified code in this branch:
- NexLang beam math, inverse-mass corrections and strain-based beam damage.
- Bounded borrowed-buffer ABI and exported native functions from the newer NexLang compiler.
- Batched beam constraints, localized contact impulses with Coulomb-limited tangential friction, a fixed-step world function and post-constraint velocity reconciliation.
- A seven-section automatic structure: 63 lattice nodes, four wheel-hub nodes, 186 chassis beams, four spring-damper suspension links and two anti-roll links (67 nodes / 192 beam records).
- Four-node normalized vertex influence maps, plus per-mesh part anchors with material-scaled breakable beams.
- External native tests for ABI bounds, suspension, left/right anti-roll coupling, contact friction, auto-rig generation and part attachment breakage.
- A thin Godot GDExtension adapter is built in the DriveMaster feature branch; the physics solver remains in NexLang.

The auto-rig remains a generic bounding-box lattice, not a topology-aware reconstruction of real frame rails. Suspension is represented by four spring-damper links to wheel hubs, with front/rear anti-roll links coupling each left/right pair; classified wheels, doors, glass, bumpers and panels receive independent attachment nodes and material-tuned breakable beams. Those profiles are currently heuristic defaults, not measured per-car engineering data. Wheels do not yet have a full tire, drivetrain, steering rack or independent tire-contact solver. BeamNG-level fidelity is a long-term target, not a claim about this prototype.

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

## Remaining work

Contact-ID deduplication, stable snapshots/events, topology-aware chassis reconstruction, tire friction/rotation as an independent wheel system, drivetrain and steering-rack simulation, deformation-aware collision hulls, solver profiling and target-specific Windows/Android builds remain unfinished. The GDExtension and native runtime are currently verified on Linux x86-64 only. The normal rigid-body response is still active, so a full single-authority collision response has not yet been established.


Automatic rigging now includes geometry-derived front/rear crumple-zone and upper-structure beam profiles. When four wheel meshes are detected, the `dme_fit_wheel_hubs_f32` NexLang export replaces generic hub guesses with actual wheel centers and rebuilds suspension and anti-roll rest lengths.

The automatic lattice now fits each of its seven longitudinal cross-sections to the imported mesh's local width and height, so tapered front/rear body shapes are not forced into one constant-width bounding box.