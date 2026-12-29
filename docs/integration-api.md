# DriveMaster Integration API

## Purpose and status

This document distinguishes the implemented experimental kernel ABI from the intended production ABI. The two are not interchangeable.

DriveMaster's previous GDScript damage/deformation implementation has been removed. The game still uses Godot's ordinary rigid-body collision response and crash audio. Its bridge collects real Godot contact-manifold telemetry and buffers it for a future native extension; it does not deform vehicles or call the current shared library.

## Current executable component

src/nexlang/beam_solver.nex is NexLang source compiled into a Linux x86-64 ELF shared library by NexLang's own Stage 0 backend. CI loads that generated library and calls its functions through caller-owned buffers.

The tested functions include:
- dme_kernel_abi_version and dme_kernel_version.
- dme_beam_solve and dme_beam_solve_f32.
- dme_solve_beam_batch.
- dme_apply_contact.
- dme_step_world.

The implementation and exact record layouts are declared in include/dme_kernel_abi.h. CI compiles that C header with layout assertions and uses matching ctypes layouts to call the real generated .so.

## Experimental kernel ABI

The kernel ABI is Linux x86-64 specific and deliberately low-level. All memory is caller-owned; the library does not retain pointers after a call. The caller must pass valid, correctly aligned buffers and counts that match their allocation sizes.

### Node record

A dme_kernel_node is 16 bytes:
- x, y, z: float32 position;
- inverse_mass: float32 (zero means fixed).

Node velocities are a separate packed xyz float32 array with 12 bytes per node.

### Beam record

A dme_kernel_beam is 40 bytes:
- node_a and node_b: uint32 node indices;
- rest_length, stiffness, yield_strain, break_strain, damage_rate and damage: float32;
- broken: uint32;
- peak_strain: float32.

### Contact record

Each contact is 44 bytes (11 float32 values):
- point xyz;
- response normal xyz;
- relative velocity xyz;
- impulse magnitude;
- influence radius.

The response normal is normalized by the kernel. A contact is only applied when relative velocity is closing along that normal. The impulse is distributed among nearby dynamic nodes using squared distance falloff and inverse-mass weighting.

### World-step descriptor

dme_kernel_world_step is 88 bytes on the 64-bit target:
- +0 nodes pointer; +8 node_count (i64);
- +16 velocities pointer; +24 beams pointer; +32 beam_count (i64);
- +40 contacts pointer; +48 contact_count (i64);
- +56 delta_seconds pointer to one f32 value; +64 iterations (i64);
- +72/+76/+80 gravity xyz (f32).

One call validates the input descriptors and references, applies contacts, integrates gravity/velocity/position and runs the iterative beam constraints. Delta time must be in (0, 0.1], contact count cannot exceed 256, and iterations must be 1..16.

### Status behavior

- Zero from the single-beam functions means success.
- Negative values indicate invalid counts, beam indices/rest lengths, iteration bounds or contact validation errors.
- dme_solve_beam_batch and dme_step_world return the number of beams processed on success.
- The buffers are mutated in place. The caller must not assume transactional rollback for arbitrary invalid pointers; only the documented preflight validation cases are guaranteed to reject before mutation.

This is an experimental kernel ABI, not the production vehicle ABI. Its version symbol is dme_kernel_abi_version, not dme_abi_version.

## Intended production ABI

include/dme_abi.h remains the future production world/vehicle/events contract. It describes opaque world and vehicle handles, vehicle definitions, snapshots, events, capacity-aware buffers and lifecycle calls. The current kernel .so does not implement that complete contract. The production header is contract-only.

The final adapter should use a Godot GDExtension class and pass buffers through the production ABI. The extension must remain transport glue; simulation logic stays in NexLang. Do not claim that a GDScript bridge has loaded the current library until a GDExtension binary exists and is actually loaded by Godot.

## Ownership

- NexLang engine: structural nodes and beams, constraint solving, contact response, per-beam damage/failure and future state snapshots.
- Godot game: controls, world contact collection, rendering, imported asset loading, audio, HUD and game modes.
- GDExtension adapter: data conversion and transport only. It must not contain a second physics or damage solver.
- NexLang compiler: compiles solver source and produces native artifacts; its permanent frontend/backend must be NexLang implementations.

## DriveMaster contact flow

DriveMaster registers a PhysicsServer3D force-integration callback for each active vehicle. The callback reads actual contact point, body-local normal, relative contact-point velocities and contact impulse from PhysicsDirectBodyState3D, converts values into vehicle-local coordinates and submits them to crash_engine_bridge.gd.

The bridge assigns monotonically increasing contact IDs, keeps a bounded 256-contact diagnostic queue, counts dropped records and forwards only when DriveMasterCrashEngine GDExtension is loaded. Currently it has no GDExtension target to load, so contacts remain buffered diagnostics.

The experimental kernel's contact record does not yet carry vehicle ID, collider ID, contact ID or simulation time. A future production ABI adapter must map these fields and deduplicate callbacks across vehicles and physics frames.

## Verification gates

The game/engine integration is not complete until:
- The production ABI is implemented by the native library.
- A vehicle definition can be created and removed safely.
- Contact IDs are deduplicated.
- A fixed-step accumulator advances within a bounded catch-up limit.
- Snapshot/event buffers report capacities correctly.
- A deterministic fixture produces expected invariants.
- Imported vehicle node-to-mesh mappings are validated.
- A real Godot collision visibly deforms the correct vehicle region.
- The previous damage system is confirmed absent and no duplicate solver is active.
