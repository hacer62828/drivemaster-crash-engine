# DriveMaster Integration API

## Purpose and status

This document defines the intended boundary between the Godot game and the NexLang crash engine. It is an implementation contract, not a claim that the native engine currently exists.

DriveMaster's previous GDScript damage/deformation implementation has been removed. The game still uses Godot's ordinary rigid-body collision response and crash audio. Its bridge collects real Godot contact-manifold telemetry and buffers it for a future native extension; it does not deform vehicles or apply damage. There is no crash-engine shared library or GDExtension packaged yet.

## Current executable component

src/nexlang/beam_solver.nex is an executable NexLang scalar kernel. It implements vector length, beam strain, stiffness correction, inverse-mass-weighted endpoint deltas, damage accumulation and beam-break evaluation. The Crash Engine CI checks it in the NexLang VM and as a native Linux x86-64 executable.

The kernel is not yet connected to DriveMaster's live contact buffer. It does not contain the full vehicle arrays/structs, world accumulator, fixed-step loop, snapshot/event buffers or native ABI exports.

## Ownership

- NexLang engine: structural nodes and beams, fixed-step simulation, localized contact response, deformation, damage, beam failure, part detachment and state snapshots.
- Godot game: controls, rigid-body/world integration, rendering, imported asset loading, audio, HUD and game modes.
- GDExtension adapter: data conversion and transport only. It must not contain a second physics or damage solver.
- NexLang compiler: compiles the solver source and produces the native library. It must own the compiler pipeline and native backend; another language's compiler framework is not an acceptable substitute.

## Native library boundary

The intended engine artifact is a platform-specific shared library exporting the versioned C ABI in include/dme_abi.h. NexLang must eventually emit stable C-callable symbols and shared libraries for each supported target. Internal NexLang object layouts must never cross the ABI.

The ABI uses fixed-width integers, float32 interchange values, explicit struct-size/version fields where applicable, opaque world handles, caller-owned input/output buffers and explicit capacities. Vehicle definition arrays are borrowed only for the duration of the create call; the engine copies the data it needs.

NexLang Stage 0 currently does not implement C ABI exports or shared-library output. The ABI header is a contract for future implementation, not evidence that a compatible binary exists. The NexLang compiler does now compile and run the scalar beam kernel but cannot yet produce the DriveMaster runtime library.

## Required simulation lifecycle

1. Query dme_abi_version() and reject incompatible ABI versions.
2. Create a world with a fixed step, solver iteration count, catch-up limit, contact capacity and gravity.
3. Create each vehicle from a validated structural definition.
4. Submit contact records using monotonically assigned contact IDs.
5. Advance the world in fixed-size steps, bounded by the configured catch-up limit.
6. Read node and part snapshots into caller-owned buffers.
7. Drain events such as yielded/broken beams and detached parts.
8. Destroy vehicle and world handles deterministically.

Never retain a caller-owned pointer beyond the documented call. Buffer functions must report the required/written count and return DME_STATUS_CAPACITY_TOO_SMALL instead of writing beyond capacity.

## Contact flow

DriveMaster now registers a PhysicsServer3D force-integration callback for each active vehicle. The callback reads the reported contact count, collider object, world contact point, body-local contact normal, both bodies' contact-point velocities and the contact impulse from PhysicsDirectBodyState3D. It converts the world point and relative velocity into the vehicle-local frame before calling the bridge. The configured max_contacts_reported value bounds the reported manifold size.

DriveMaster currently submits actual contact points, body-local normals, relative contact-point velocities and impulse magnitudes from the physics integration state, converted into vehicle-local coordinates. The bridge assigns contact IDs and keeps a bounded diagnostic queue. A future native engine must still deduplicate contacts across callbacks/vehicles and consume them during its next fixed simulation step.

Do not apply the same chassis impact twice through independent Godot and NexLang solvers. When NexLang simulation becomes authoritative, define a controlled handoff for rigid-body motion and disable the corresponding duplicate impact response.

## DriveMaster adapter contract

DriveMaster looks for res://bin/drivemaster_crash_engine.gdextension. The extension must register DriveMasterCrashEngine and expose submit_contact with contact ID, vehicle ID, other body ID, local point, local normal, local relative velocity, simulation time and impulse estimate.

The GDScript bridge assigns monotonically increasing contact IDs, normalizes usable normals, retains the non-negative contact impulse estimate, keeps a bounded 256-contact diagnostic queue, counts queue drops and forwards the contact data to the extension only when the class and method are present. It also exposes a diagnostics dictionary for future in-game telemetry/debug UI.

The bridge does not fabricate engine state. Until the extension is successfully loaded, the status remains NEXLANG ENGINE NOT BUILT — CONTACTS BUFFERED ONLY.

## Threading and memory

Start single-threaded. One simulation thread owns a world; calls must not race with dme_step. The caller owns all buffers. No engine pointer may outlive its documented lifetime. Threading can be introduced only after deterministic ownership and snapshot synchronization are tested.

## Target packaging

Build separate native artifacts for every supported OS/CPU/ABI. Initial targets should be selected deliberately (for example Windows x86_64, Linux x86_64 and Android arm64-v8a) and marked supported only after CI builds and executes a smoke test for each. Godot Android export must include the Android-compatible extension/library. Desktop artifacts are not interchangeable with Android libraries.

## Verification gates

The game/engine integration is not complete until:
- ABI version and struct-size checks pass.
- A vehicle definition can be created and removed safely.
- Contact IDs are deduplicated.
- A fixed-step advances and produces finite snapshots.
- Snapshot buffers report capacities correctly.
- A deterministic fixture produces the expected invariants.
- Imported vehicle node-to-mesh mappings are validated.
- At least one real Godot collision visibly deforms the correct vehicle region.
- The previous damage system is confirmed absent and no duplicate solver is active.
