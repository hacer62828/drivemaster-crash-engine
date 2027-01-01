# DriveMaster Integration API

## Status

The nexlang-auto-deform branch builds the new experimental engine from .nexl source using the separate NexLang compiler branch. CI compiles the shared library and calls it from an external test process.

DriveMaster does not yet load this library in-game. The GDScript bridge still buffers collision telemetry for a future native extension. No GDExtension binary currently translates Godot arrays to the NexLang ABI, calls the engine, or updates a real vehicle mesh from a simulated collision. The importer work in the DriveMaster auto-vehicle-importer branch is the mesh normalization/deformation-mapping layer, not a native library loader.

## Current .nexl source

- src/nexlang/dme_engine.nexl — exported kernel and world functions.
- src/nexlang/modules/beam_math.nexl — beam constraints and damage functions.
- src/nexlang/modules/auto_rig.nexl — generic geometry-derived structure generation.
- include/dme_nexlang_abi.h — C ABI header for the experimental .nexl shared library.

The old src/nexlang/beam_solver.nex implementation is retained as a reference. It is not the active source compiled by the new workflow.

## Borrowed buffer ABI

Every bufferval is represented as:

    typedef struct nexlang_buffer {
        void *data;
        uint64_t byte_length;
    } nexlang_buffer;

The caller owns the memory and must keep it alive throughout each function call. The engine does not keep pointers. Offsets in typed NexLang buffer reads/writes are byte offsets. Bounds are validated before access. Native float32/uint32 representations use host byte order; cross-platform serialized data must be converted to the host representation before calls.

## Packed records

| Record | Layout | Bytes |
|---|---|---:|
| Node | x, y, z, inverse_mass (f32) | 16 |
| Velocity | vx, vy, vz (f32) | 12 |
| Beam | node_a (u32), node_b (u32), rest_length, stiffness, yield_strain, break_strain, damage_rate, damage (f32), broken (u32), peak_strain (f32) | 40 |
| Contact | point xyz, normal xyz, relative velocity xyz, impulse, radius (f32) | 44 |
| Vertex map | four node indices (u32) and four weights (f32) | 32 |

A world call uses one flat contact buffer containing consecutive 44-byte contact records.

## Exports

| Function | Signature summary | Success |
|---|---|---|
| dme_kernel_abi_version | () -> i64 | ABI version 1 |
| dme_kernel_version | () -> i64 | Engine version 1 |
| dme_beam_solve_f32 | (input span, output span) -> i64 | 0 |
| dme_auto_rig_f32 | (vertices, vertex_count, nodes, beams, vertex_map, summary) -> i64 | 0 |
| dme_solve_beam_batch | (nodes, node_count, beams, beam_count, dt, iterations) -> i64 | beam count |
| dme_apply_contact | (nodes, velocities, node_count, contacts, byte_offset) -> i64 | affected nodes |
| dme_step_world_f32 | (nodes, velocities, node_count, beams, beam_count, contacts, contact_count, dt, iterations, gravity xyz) -> i64 | beam count |
| dme_reconcile_velocity_f32 | (previous_nodes, current_nodes, velocities, node_count, dt, damping) -> i64 | node count |

The world step validates counts, capacities, node state, beam references/parameters and contact fields before mutation. It applies closing contact impulses, integrates gravity and velocity into positions, then executes the iterative beam pass and damage update. A follow-up NexLang pass reconciles per-node velocities from the constrained position delta and applies damping; the Godot adapter only snapshots buffers and dispatches that NexLang function. Timestep is constrained to (0, 0.1], iterations to 1..16, contacts to at most 256, nodes to at most 100,000 and beams to at most 200,000.

## Automatic rig

dme_auto_rig_f32 reads a format-neutral xyz f32 vertex buffer and generates a coarse 45-node lattice, 128 beams and four nearest-node influence weights per render vertex. The model-to-engine path does not require vehicle-specific source scripts.

This prototype does not yet infer wheel/suspension geometry, individual body panels, glass, materials, detachable parts or true chassis members. It also does not yet guarantee suitable topology for every arbitrary 3D object. It is a useful first baseline, not a production or BeamNG-equivalent structure.

## Runtime faults and return values

Negative return values indicate count/capacity, geometry, beam reference, contact, iteration or input-state validation failures. The NexLang native export boundary catches runtime access faults and maps them to -127 for integer-returning functions. Detailed error retrieval is not yet exposed as a stable public API. The caller should treat all negative results as a failed operation and not use partially produced outputs unless the function's documented preflight guarantee applies.

## Godot boundary

A future thin GDExtension must:
1. Own/retain Godot PackedByteArray instances for the duration of a call.
2. Build the matching nexlang_buffer descriptor for each array.
3. Call the exported NexLang functions without copying or retaining raw pointers beyond the call.
4. Return node buffers and summary values to GDScript.
5. Keep all beam, contact, damage and auto-rig calculations in NexLang.

The GDExtension must not implement an alternate solver. The game must disable duplicate chassis response only after the NexLang world is running and tested.

## Build

The engine workflow checks out the NexLang compiler branch drivemaster-native-abi, builds the frontend and runs CTest, then runs:

    ./build/nexlang/nexlangc --check src/nexlang/dme_engine.nexl
    ./build/nexlang/nexlangc --shared src/nexlang/dme_engine.nexl -o build/libdme_nexlang.so
    python tests/test_dme_native.py build/libdme_nexlang.so

Linux x86-64 is the only verified native target at this stage. Windows and Android require separate compiler/NDK and GDExtension target builds.
