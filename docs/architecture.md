# Crash Engine Architecture

## 1. Simulation ownership

The eventual NexLang engine owns structural node positions and velocities, beam rest lengths/stiffness/damping/failure state, constraint solving, contact response, damage accumulation, detachable-part state and per-vehicle snapshots.

Godot owns input, world contact collection, rendering, mesh updates, detached-part visuals, audio and HUD. Godot's rigid-body solver must not independently apply a second impact response to the same chassis while the NexLang solver is active.

## 2. Vehicle structural model

Each vehicle is intended to be a graph:
- Nodes: position, previous position, velocity, inverse mass, rest position and damage flags.
- Beams: endpoint indices, rest length, stiffness, damping, yield ratio, break ratio and health.
- Panels: optional surface topology mapping structural nodes to visible body regions.
- Parts: doors, hood, trunk, bumper, mirrors, wheels and suspension assemblies attached to structural anchors.
- Material profile: steel, aluminum, glass, rubber and reinforced members with different response parameters.

The current experimental kernel uses packed caller-owned arrays to avoid waiting for first-class NexLang aggregate types. Its node record has xyz position and inverse mass (four f32 values, 16 bytes). Velocity is a separate xyz f32 array (12 bytes per node). Its beam record is 40 bytes and stores endpoint indices, rest/stiffness/yield/break/damage values, broken state and peak strain.

## 3. Fixed-step solver boundary

The current dme_step_world entry point executes one host-supplied step. The host supplies delta_seconds and a bounded beam iteration count. It rejects dt values outside (0, 0.1] and iteration counts outside 1..16. Contact count is bounded at 256 for each call.

This is not yet a full accumulator. A future host/world wrapper must accumulate frame time, advance a fixed simulation delta up to a bounded catch-up count, and expose snapshots for render interpolation. The game must use the same authoritative step clock once the GDExtension is connected.

## 4. Current world-step order

The tested one-step function performs:

1. Validate world counts, timestep, iteration count and every contact record.
2. Validate every beam node index and rest length before mutating state.
3. Apply each contact impulse to nearby dynamic nodes using a normalized distance falloff and inverse-mass weighting. Separating contacts are ignored.
4. Integrate gravity into velocity, then velocity into node position (semi-implicit Euler).
5. Run the bounded iterative beam constraint pass.
6. Accumulate damage once per beam step using its peak strain across iterations and mark broken beams.

The beam pass skips broken beams, computes the maximum observed per-step strain, applies stiffness/inverse-mass corrections, then updates damage after all iterations. Invalid beam indices are rejected during preflight so the tested failure path does not partially move nodes.

The kernel does not yet apply velocity damping/correction after position constraints, detect non-finite values, deduplicate contact IDs, or guarantee stability under multiple connected beams and high-speed loads. Those remain required solver work, not assumed behavior.

## 5. Contact model

A contact record contains point xyz, response normal xyz, relative contact velocity xyz, impulse magnitude and influence radius (11 float32 values, 44 bytes). Nodes are selected by distance to the contact point. The normal is normalized and the impulse is divided among affected dynamic nodes using squared linear distance falloff and inverse mass. A contact is ignored when its relative velocity is separating along the response normal.

DriveMaster already collects contact points, normals, relative contact-point velocities and impulse estimates from Godot's physics integration callback. Its GDScript bridge buffers these records but does not yet serialize them into the kernel ABI or call the shared library.

The current kernel accepts a contact buffer per world-step; contact IDs, body IDs and simulation time are still part of the future production ABI and need deduplication/ownership rules.

## 6. Damage and detachment

The current kernel accumulates per-beam damage above yield strain and marks a beam broken at break strain or full damage. A broken beam is skipped in later constraint passes.

It does not yet model panels, part anchors, part detachment, suspension, tires, drivetrain or glass. These systems need explicit structural data and event generation before DriveMaster can render them.

## 7. Automatic model rigging and rendering

The .nexl auto-rig prototype accepts a format-neutral, root-local xyz float32 vertex cloud. It infers width/height/length axes from model bounds, generates a 5 × 3 × 3 (45-node) lattice, connects 128 longitudinal/lateral/vertical/diagonal beams, and writes four-nearest-node normalized influence weights for every visible vertex.

DriveMaster's importer prototype normalizes GLB/glTF, OBJ, ASCII/binary STL, ASCII PLY, and Godot-imported FBX/DAE/BLEND resources into a common vertex buffer. OBJ, STL and ASCII PLY are parsed directly. The imported-scene formats must be included in the Godot project and run through Godot's editor import pipeline first. The importer keeps per-surface bindings and can apply a supplied node-position buffer and influence map back to the original mesh coordinate system.

This is a generic starting rig, not an actual vehicle frame reconstruction. It does not yet classify wheels, separate panels, glass, doors, material strengths, chassis rails or suspension. It also does not yet have a GDExtension to obtain the node buffers from the NexLang library in the running game. Mesh normals/tangents and high-frequency update performance still need a production implementation.

## 8. Multiplayer and determinism

The first target is local single-player simulation. Later multiplayer can transmit authoritative state or compact inputs and periodically reconcile snapshots. Cross-platform bitwise determinism is not assumed until floating-point behavior and solver ordering are controlled and tested.

## 9. Performance tiers

- low: reduced node/beam count and fewer iterations;
- medium: standard car structure;
- high: denser body structure and more solver iterations.

Profiles change simulation cost, not the underlying language or engine ownership.

## 10. Current state

The nexlang-auto-deform branch builds a Linux x86-64 shared library from the newer .nexl compiler path. It contains beam math, a float32 beam kernel, batched iterative beam constraints, localized contact impulses, a one-step world function and a geometry-derived auto-rig with per-vertex influence weights. The exact current experimental exports and packed layouts are documented in docs/nexlang-0.3-kernel.md and include/dme_nexlang_abi.h.

The old .nex solver remains as a reference while parity coverage is expanded. There is still no production world lifecycle, fixed-step accumulator, snapshots/events, suspension/part system, compiled GDExtension binary or live DriveMaster deformation. Linux x86-64 is the only verified native target.
