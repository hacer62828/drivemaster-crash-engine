# NexLang 0.3 experimental kernel

This branch is the first migration of the crash engine from the legacy .nex Stage 0 source into the newer .nexl language frontend. The active engine source is:

- src/nexlang/dme_engine.nexl
- src/nexlang/modules/beam_math.nexl
- src/nexlang/modules/auto_rig.nexl

The older src/nexlang/beam_solver.nex remains as a historical/reference implementation while the .nexl port grows. Do not treat the two libraries as identical until their regression fixtures have been compared.

## What this branch currently builds

The NexLang frontend is checked out from hacer62828/nexlang, branch drivemaster-native-abi. Its C11 backend is an internal compiler implementation detail; the simulation source and functions are NexLang. The engine CI builds the compiler, runs its tests, compiles dme_engine.nexl as a native shared library, then calls the exported functions from Python ctypes.

Implemented exports:

| Export | Purpose |
|---|---|
| dme_kernel_abi_version | Experimental kernel ABI version |
| dme_kernel_version | Kernel implementation version |
| dme_beam_solve_f32 | Single beam math entry point |
| dme_auto_rig_f32 | Generate a generic 67-node chassis/hub structure and vertex influence map from xyz vertices |
| dme_attach_parts_f32 | Append one structural node and material-scaled breakable beam per classified mesh part |
| dme_solve_anti_roll_f32 | Apply validated front/rear left-right hub anti-roll impulses |
| dme_solve_beam_batch | Preflight and run bounded iterative beam constraints |
| dme_apply_contact | Apply one localized contact impulse |
| dme_step_world_f32 | Contact, gravity/integration and beam pass in one call |

The exported functions use fixed-width scalar values and a borrowed nexlang_buffer span (pointer + byte length). The host owns all buffers and keeps them alive through the call. Typed reads/writes check byte ranges. Runtime faults are caught at native export boundaries and return the documented generic error sentinel rather than exiting the host process. The DriveMaster branch provides a thin Godot 4.3 GDExtension wrapper for the same ABI.

## Packed records

| Record | Layout | Bytes |
|---|---|---:|
| Node | xyz f32 + inverse mass f32 | 16 |
| Velocity | xyz f32 | 12 |
| Beam | node A u32, node B u32, rest/stiffness/yield/break/damage-rate/damage f32, broken u32, peak strain f32 | 40 |
| Contact | point xyz, normal xyz, relative velocity xyz, impulse, radius (all f32) | 44 |
| Vertex influence | four node indices u32 + four normalized weights f32 | 32 |

Offsets passed to readf32, writef32, readu32 etc. are byte offsets. Floating-point and integer values currently use the host machine's byte order.

## Automatic structure generation

dme_auto_rig_f32 accepts a flat xyz float32 vertex buffer and generates:
- 45 structural nodes in a 5 × 3 × 3 axis-aligned lattice spanning model bounds;
- 128 beams connecting longitudinal, lateral, vertical and diagonal neighbors;
- four nearest-node weights per render vertex, normalized from inverse squared distance;
- a compact summary containing generated node and beam counts.

This is a geometry-derived baseline with no per-vehicle .nexl script. It is not a topology-derived chassis reconstruction. Wheel hubs and spring-damper links are placed heuristically from the model bounds. A second export, dme_attach_parts_f32, accepts a center and five-value material profile for each classified component and appends a dedicated node/beam pair; the beam can accumulate damage and break independently.

The importer prototype canonicalizes mesh positions using bounding-box dimensions: longest axis is length, shortest is height, the remaining axis is width. It maps calculated displacements back into each original mesh coordinate system.

## Current limitations

- The lattice is generic and may not align with real frame rails or rigid subassemblies.
- The suspension links are spring-damper constraints and the anti-roll links couple left/right hub vertical motion at each axle. This is not a complete suspension kinematic model. There is no independent tire friction/rotation, drivetrain, steering rack or tire-ground contact solver yet.
- The lattice is not yet aligned to actual chassis rails or panel topology; profiles are inferred defaults rather than vehicle-specific engineering data.
- Contact-ID deduplication, snapshot/event buffers and multi-vehicle world lifecycle remain unfinished.
- A thin Linux x86-64 Godot GDExtension adapter and per-vehicle GDScript component are present in the DriveMaster feature branch; the integration still needs real-game collision validation.
- Linux x86-64 is the only native shared-library target verified in CI. Windows and Android require their own C compiler/NDK and GDExtension build tests.
- No claim of matching BeamNG's quality or performance is made.

## Build and test

The engine workflow checks out the NexLang compiler branch, configures and builds the frontend, runs CTest, then performs:

    ./build/nexlang/nexlangc --check src/nexlang/dme_engine.nexl
    ./build/nexlang/nexlangc --shared src/nexlang/dme_engine.nexl -o build/libdme_nexlang.so
    python tests/test_dme_native.py build/libdme_nexlang.so

The Python test is an external ABI caller/test harness, not a runtime dependency of the engine.
