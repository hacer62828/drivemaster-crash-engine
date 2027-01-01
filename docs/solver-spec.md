# Nexlang Crash Solver — Algorithm Specification

## Purpose

This document defines the first implementable solver milestone. The engine is a structural soft-body-inspired vehicle model, not a cosmetic dent system. The solver state is authoritative: DriveMaster must render the positions and part states it receives rather than inventing additional deformation.

## State model

A vehicle owns:
- structural nodes with position, previous position, velocity, inverse mass and fixed flag;
- beams connecting node pairs, with rest length, stiffness, damping, yield strain, failure strain and damage accumulation;
- contact events with vehicle-local point, response normal, relative velocity and impulse estimate;
- part anchors and attachment constraints;
- a versioned state snapshot.

Use f64 for the initial reference solver and evaluate f32 only after stability and target performance are measured. Avoid allocations inside the fixed-step loop.

## Fixed-step integration

The first reference solver uses a fixed timestep and bounded substeps. Each substep:
1. apply gravity and queued contact impulses;
2. integrate free nodes;
3. run a fixed number of beam constraint iterations;
4. compute strain and accumulate damage;
5. mark failed beams and attachment constraints;
6. publish the updated state.

A production solver must use a consistent integration method. The first implementation should use position-based distance constraints with explicit damping. Do not mix arbitrary force impulses with position corrections.

## Distance constraint

For a beam connecting nodes A and B:
- delta = positionB - positionA;
- length = magnitude(delta);
- error = length - restLength;
- if length is near zero, skip direction normalization safely;
- compute inverse-mass weights;
- apply a stiffness-scaled correction along delta/length;
- apply damping using relative velocity projected onto the beam direction.

Pinned nodes have inverse mass zero. If both endpoints have zero inverse mass, skip the constraint.

## Failure and damage

Use strain = absolute(length - restLength) / max(restLength, epsilon).

Below yield strain, damage does not accumulate. Above yield strain, accumulate a material-scaled damage value. When damage reaches the configured failure threshold, mark the beam broken. A broken beam no longer contributes a distance constraint.

Do not use one global health/durability scalar as the deformation model. Structural response is represented by per-beam state and node motion. A game may derive gameplay outcomes from the structural state later, but that is not the solver's core representation.

## Contact distribution

For each contact:
- convert the contact point and relative velocity into vehicle-local coordinates before submission;
- orient the normal in the direction of the impulse applied to the vehicle (against approach relative velocity);
- find nearby structural nodes using precomputed spatial buckets;
- distribute the contact impulse by distance weights and inverse mass;
- avoid applying duplicate contact IDs twice in one simulation step;
- clamp pathological input values and reject NaN/Infinity.

Define relative velocity as vehicle contact-point velocity minus collider contact-point velocity. The submitted normal must point in the response direction for the receiving vehicle; the scalar impulse estimate is non-negative. The engine must receive collision contacts from DriveMaster's world collision system. The engine then owns the vehicle structural response. A later native adapter may also take over chassis contact response if the architecture is upgraded to a fully custom broad/narrow phase.

## Mesh mapping

The engine does not need to know about GLB meshes. A vehicle definition maps structural node indices to mesh vertices or panel anchors. DriveMaster applies the returned node displacement to the mapped mesh vertices using precomputed weights.

Each vehicle asset must have its own mapping data. Do not assume one mapping fits every car model.

## Tests

Before game integration, add:
- single beam extension/compression test;
- pinned-node test;
- two-node impulse response test;
- beam yield/failure test;
- repeated contact deduplication test;
- finite-value and zero-length guards;
- fixed-step repeatability test;
- multi-beam chassis impact test;
- performance benchmark for the chosen structural node count.

## Executable conformance oracle

`tests/reference_solver.py` is a deterministic Python test oracle for the first solver contract. It exercises pinned nodes, beam constraint response, localized contact impulse distribution, duplicate-contact rejection, fixed-step repeatability, beam break thresholds, finite-value guards and contact-count limits. It is test-only: DriveMaster does not load it, and it is not the production simulation engine. The Nexlang implementation must match these cases before its output is connected to the game.

## Implementation status

The NexLang native solver runtime is now implemented in `src/nexlang/dme_engine.nexl` and `src/nexlang/modules/auto_rig.nexl`. It includes automatic 67-node / 192-beam chassis generation, wheel suspension and anti-roll constraints, contact impulse distribution, beam strain/damage/break state, detachable-part anchors, and post-constraint velocity reconciliation. The shared-library ABI is exercised by `tests/test_dme_native.py`.

The current automatic rig is a 67-node / 192-beam lattice whose seven longitudinal cross-sections are fitted to local mesh bounds, allowing tapered body geometry. It remains a simplified structural approximation inferred from the imported point cloud. The latest wheel-fitting export replaces generic wheel-hub guesses with detected mesh centers and recalculates suspension and anti-roll rest lengths. Auto-rigging also assigns distinct geometry-derived beam profiles to front/rear crumple zones, the upper structure and the default lower chassis, plus broad inverse-mass weights for the lower floor, upper shell and end zones. It does not infer a real vehicle's exact chassis rails, materials, suspension geometry or collision topology. The reference solver remains a test oracle, not the production runtime.