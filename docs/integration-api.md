# DriveMaster Integration API

## Purpose

This document defines the boundary between the Godot 4.3 game and the Nexlang crash engine. It is a target contract, not a claim that a native library currently exists.

## Native library boundary

The intended engine artifact is a platform-specific shared library exporting a small, versioned C ABI. The Nexlang compiler must eventually support exporting stable C-callable symbols and producing shared libraries for supported targets.

A thin Godot GDExtension adapter will load the library and expose a Godot-friendly API. The adapter transports data only; all structural simulation and damage decisions remain in Nexlang.

## Required operations

Conceptual API (names are provisional):

- `dme_abi_version()` — return ABI version.
- `dme_create_world(config)` — create a simulation world.
- `dme_destroy_world(world)` — release a world.
- `dme_create_vehicle(world, vehicle_desc)` — create a structural vehicle.
- `dme_destroy_vehicle(world, vehicle_id)` — remove a vehicle.
- `dme_submit_contact(world, contact)` — submit a contact event.
- `dme_set_controls(world, vehicle_id, controls)` — submit control inputs.
- `dme_step(world, fixed_dt)` — advance one fixed simulation step.
- `dme_read_vehicle_state(world, vehicle_id, output_buffer)` — read node and part state.
- `dme_read_events(world, output_buffer)` — read beam-break, part-detach and damage events.

All structs must include explicit ABI version/size fields where appropriate. Use fixed-width integer and floating-point types. Do not pass language-managed strings or dynamic arrays across the ABI; use caller-owned buffers and explicit lengths.

## Contact flow

1. Godot detects broad-phase and narrow-phase contacts.
2. The adapter converts contact data into the engine's versioned contact structure.
3. The engine consumes contacts during its next fixed simulation step.
4. The engine advances structural state and emits events.
5. The adapter copies snapshots into Godot-owned arrays.
6. DriveMaster updates body meshes, detached part nodes, wheel/suspension visuals, audio and HUD.

The integration must avoid applying the same impact twice through both Godot rigid-body impulses and the Nexlang solver.

## Threading and memory

- Begin with a single-threaded engine API.
- Each world is owned by one simulation thread.
- Calls must not race with `dme_step`.
- The caller owns all input/output buffers unless a function explicitly says otherwise.
- No pointer may outlive its documented lifetime.
- Never expose internal Nexlang object layouts through the ABI.

## Target packaging

Build separate native artifacts for each supported OS/CPU/ABI. Android needs an Android-compatible ARM64 shared library and a Godot Android export that includes the corresponding adapter/library. Desktop builds need their own target artifacts. A Windows library cannot be reused as a Linux or Android library.

## Current DriveMaster compatibility

DriveMaster currently uses Godot 4.3 and a GDScript vehicle system. Its collision callback and damage routine are in `scripts/main.gd`; vehicle setup also creates structural sample nodes and crumple zones. Those systems are migration points, but the old damage routine must not run in parallel with the Nexlang solver once the engine becomes active.

## Activation policy

Until a verified native library and adapter are available, DriveMaster must continue using its existing damage behavior. The game must never pretend the Nexlang engine is active when it is not loaded. Engine activation should be explicit and report ABI/load errors clearly.

## DriveMaster adapter contract

DriveMaster loads `res://bin/drivemaster_crash_engine.gdextension` when that platform-specific extension is packaged. The extension must register a Godot class named `DriveMasterCrashEngine` exposing `submit_contact(vehicle_id, other_id, point, normal, relative_velocity, simulation_time)`. The current DriveMaster GDScript bridge buffers contacts and forwards them only when this extension class is available. Until then, it plays the existing collision audio and applies no damage. The native extension is not yet built.
