# Crash Engine Architecture

## 1. Simulation ownership

The Nexlang engine owns structural node positions and velocities, beam rest lengths/stiffness/damping/failure state, constraint solving, contact response, damage accumulation, detachable-part state and per-vehicle snapshots.

Godot owns input, world contact collection, rendering, mesh updates, detached-part visuals, audio and HUD. Godot's rigid-body solver must not independently apply a second impact response to the same chassis while the Nexlang solver is active.

## 2. Vehicle structural model

Each vehicle is a graph:
- **Nodes:** position, previous position, velocity, inverse mass, rest position and damage flags.
- **Beams:** endpoint indices, rest length, stiffness, damping, yield ratio, break ratio and health.
- **Panels:** optional surface topology mapping structural nodes to visible body regions.
- **Parts:** doors, hood, trunk, bumper, mirrors, wheels and suspension assemblies attached to structural anchors.
- **Material profile:** steel, aluminum, glass, rubber and reinforced members with different response parameters.

The first version should use a modest node count and low-cost solver. Mesh detail must not dictate structural simulation complexity.

## 3. Fixed-step solver

Use a fixed simulation timestep independent of rendering frame rate. A typical starting point is 120 Hz on desktop and a configurable lower rate on mobile, validated by profiling. The host accumulates elapsed time, advances fixed steps up to a bounded catch-up count, then interpolates the latest two snapshots for rendering.

Each substep:
1. apply queued control and contact inputs;
2. integrate external forces;
3. solve beam and structural constraints iteratively;
4. apply collision/contact constraints;
5. evaluate beam strain and damage;
6. break beams or detach parts when thresholds are crossed;
7. update suspension/wheel state;
8. publish a state snapshot.

Use bounded solver iterations, finite-value checks and maximum displacement/velocity safeguards.

## 4. Beam response

For a beam between nodes A and B, compute current length and direction, compare current length with rest length, calculate extension/compression strain, apply stiffness and damping response, accumulate damage, then transition to broken when the material failure condition is met.

The exact solver (position-based dynamics, sequential impulse, or another documented method) must be selected and validated in a standalone test harness. Do not mix incompatible force and position corrections without a clear integration scheme.

## 5. Impact model

An impact event contains vehicle ID, contact point in world coordinates, contact normal, relative velocity, impulse or estimated impact energy, other body ID/static-world marker and contact category.

Convert contact data to vehicle-local coordinates. Distribute response across nearby structural nodes using spatial weights and beam connectivity. Damage must be localized: a front-left impact should not uniformly shrink the entire vehicle.

Impact response should account for relative motion and effective mass, not just vehicle speed. Repeated callbacks must be deduplicated by contact identity and simulation step.

## 6. Damage and detachment

Track separate states for structural deformation, beam failure, panel deformation, part attachment, suspension/wheel condition and later drivetrain/engine damage.

A part detaches when its attachment constraints fail or damage threshold is exceeded. Detached parts become independent game objects driven by a documented rigid-body handoff. The handoff must preserve a reasonable portion of motion and avoid duplicate impulses.

## 7. Rendering

The engine publishes node positions and part states. DriveMaster maps structural nodes to mesh vertices or deformation handles. Use GPU-friendly buffers or batched mesh updates; do not rebuild every mesh resource from scratch every frame.

For imported GLB vehicles, author a per-vehicle mapping from engine node IDs to body mesh regions and part anchors. For procedural vehicles, generate the mapping alongside the geometry.

## 8. Multiplayer and determinism

The first target is local single-player simulation. Later multiplayer can transmit authoritative state or compact inputs and periodically reconcile snapshots. Cross-platform bitwise determinism is not assumed until floating-point behavior and solver ordering are controlled and tested.

## 9. Performance tiers

- low: reduced node/beam count and fewer iterations;
- medium: standard car structure;
- high: denser body structure and more solver iterations.

Profiles change simulation cost, not the underlying language or engine ownership.

## 10. Current state

This document specifies the intended design. No solver has been implemented yet. The Nexlang compiler and required language features must exist before the simulation source can be compiled.