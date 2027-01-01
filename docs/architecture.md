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

The current experimental kernel uses packed caller-owned arrays. Its node record has xyz position and inverse mass (four f32 values, 16 bytes). Velocity is a separate xyz f32 array (12 bytes per node). Its beam record is 40 bytes and stores endpoint indices, rest/stiffness/yield/break/damage values, broken state and peak strain. Suspension records use the same stride with type flag 2 and spring rate, travel, max force and damping fields. Anti-roll records use type flag 3 and couple a left/right hub pair using spring and damping values. Part records are added as an independent node plus a standard breakable beam using material-specific heuristic profiles.

## 3. Fixed-step solver boundary

The dme_step_world entry point executes one host-supplied step. The host supplies delta_seconds and a bounded beam iteration count. It rejects dt values outside (0, 0.1] and iteration counts outside 1..16. Contact count is bounded at 256 for each call.

The DriveMaster component currently uses a 60 Hz host-side accumulator with a maximum of four catch-up steps. Snapshot interpolation and cross-vehicle/world scheduling remain future work.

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

A contact record contains point xyz, response normal xyz, relative contact velocity xyz, impulse magnitude and influence radius (11 float32 values, 44 bytes). Nodes are selected by distance to the contact point. The normal is normalized and the normal impulse is divided among affected dynamic nodes using squared linear distance falloff and inverse mass. A contact is ignored when its relative velocity is separating along the response normal. A tangential impulse is also applied with a fixed Coulomb coefficient of 0.55; it is capped by both the normal impulse and the impulse needed to stop the measured tangential slip.

DriveMaster collects contact points, normals, relative contact-point velocities and impulse estimates from Godot's physics integration callback. Its per-vehicle component serializes the 44-byte contact records and calls the NexLang world step through the GDExtension. The existing rigid-body collision response remains active; single-authority collision handling is not yet established.

The current kernel accepts a contact buffer per world-step; contact IDs, body IDs and simulation time are still part of the future production ABI and need deduplication/ownership rules.

## 6. Damage and detachment

The current kernel accumulates per-beam damage above yield strain and marks a beam broken at break strain or full damage. A broken beam is skipped in later constraint passes.

It does not yet reconstruct true chassis rails or model tire contact/friction, a steering rack or drivetrain. Separate named parts can receive anchor nodes and breakable links; suspension/anti-roll are simple spring-damper and paired-hub constraints rather than a full vehicle suspension model.

## 7. Automatic model rigging and rendering

The .nexl auto-rig prototype accepts a format-neutral, root-local xyz float32 vertex cloud. It infers width/height/length axes from model bounds, generates a 7 × 3 × 3 (63-node) lattice, appends four wheel hubs (67 nodes total), connects 186 longitudinal/lateral/vertical/diagonal beams and adds four spring-damper suspension links and two front/rear anti-roll links (192 base records total), and writes four-nearest-node normalized influence weights for every visible vertex.

DriveMaster's importer prototype normalizes GLB/glTF, OBJ, ASCII/binary STL, ASCII PLY, and Godot-imported FBX/DAE/BLEND resources into a common vertex buffer. OBJ, STL and ASCII PLY are parsed directly. The imported-scene formats must be included in the Godot project and run through Godot's editor import pipeline first. The importer keeps per-surface bindings and can apply a supplied node-position buffer and influence map back to the original mesh coordinate system.

This is a generic starting rig, not an actual vehicle frame reconstruction. The DriveMaster importer classifies wheel, glass, door, bumper and panel meshes and gives each a dedicated structural attachment node/beam using an inferred material profile. Wheel meshes are steered/spun visually from the vehicle velocity and steering input. Four contact spheres follow the wheel-hub nodes. Mesh normals are recalculated after deformation. The adapter and per-vehicle component exist in the game feature branch, but topology-aware chassis reconstruction, independent tire dynamics, deformation-aware collision hulls and high-frequency update performance remain future work.

## 8. Multiplayer and determinism

The first target is local single-player simulation. Later multiplayer can transmit authoritative state or compact inputs and periodically reconcile snapshots. Cross-platform bitwise determinism is not assumed until floating-point behavior and solver ordering are controlled and tested.

## 9. Performance tiers

- low: reduced node/beam count and fewer iterations;
- medium: standard car structure;
- high: denser body structure and more solver iterations.

Profiles change simulation cost, not the underlying language or engine ownership.

## 10. Current state

The nexlang-auto-deform branch builds a Linux x86-64 shared library from the newer .nexl compiler path. It contains beam math, a float32 beam kernel, batched iterative beam constraints, localized contact impulses, a one-step world function and a geometry-derived auto-rig with per-vertex influence weights. The exact current experimental exports and packed layouts are documented in docs/nexlang-0.3-kernel.md and include/dme_nexlang_abi.h.

The old .nex solver remains as a reference while parity coverage is expanded. A bounded 60 Hz host-side fixed-step component, suspension/anti-roll and per-part attachment/detachment prototype are present. Contact-ID deduplication, stable snapshots/events, topology-aware chassis generation, full tire/drivetrain behavior and a single-authority collision response remain unfinished. Linux x86-64 is the only verified native target.
