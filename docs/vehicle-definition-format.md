# Structural Vehicle Definition Format

## Purpose

This document defines the authoring-time structure that the Nexlang engine consumes when a DriveMaster vehicle is registered. It is a design contract; no loader currently reads this format.

A vehicle definition is independent of the visible GLB mesh. Structural simulation uses a deliberately small graph. Mesh deformation is driven by an explicit mapping from structural nodes or panel handles to visual mesh regions.

## Units and coordinates

- Distance: metres.
- Mass: kilograms.
- Time: seconds.
- Velocity: metres per second.
- Impulse: kilogram-metres per second.
- Strain and damage: unitless values in the range 0–1 unless a field documents otherwise.
- Coordinates: vehicle-local, right-handed, with +Y up. The bridge converts world contacts into this local frame.

## Core records

### Nodes

Each node contains a stable ID, rest position, inverse mass and flags. Fixed nodes have zero inverse mass and cannot move. Avoid placing every visible mesh vertex into the solver; use nodes for structural landmarks such as rails, pillars, cross-members, bumper supports and suspension anchors.

### Beams

Each beam joins two node indices and contains a rest length, stiffness, damping, yield strain, break strain and damage rate. The referenced node indices must be valid and distinct. Rest length must be positive. Break strain must be greater than yield strain.

### Parts

A part record identifies a detachable assembly and its structural anchor. Examples include front/rear bumper assemblies, doors, hood, trunk and mirrors. Detachment is an event/state transition, not a visual-only boolean in DriveMaster.

### Visual mapping

A separate visual map associates structural node IDs with body-mesh regions, panel groups and part anchors. Multiple visual vertices may be influenced by the same structural node using normalized weights. The visual mapping must not change solver topology.

## Example authoring shape

```json
{
  "format": "dme-vehicle",
  "version": 1,
  "vehicle_id": "sample-coupe",
  "contact_radius": 1.8,
  "nodes": [
    {"id": 0, "rest_position": [0.0, 0.45, 1.9], "inverse_mass": 0.002, "flags": []},
    {"id": 1, "rest_position": [-0.8, 0.45, 1.4], "inverse_mass": 0.002, "flags": []},
    {"id": 2, "rest_position": [0.8, 0.45, 1.4], "inverse_mass": 0.002, "flags": []}
  ],
  "beams": [
    {"a": 0, "b": 1, "rest_length": 0.943398, "stiffness": 0.85, "damping": 0.12, "yield_strain": 0.08, "break_strain": 0.32, "damage_rate": 1.0},
    {"a": 0, "b": 2, "rest_length": 0.943398, "stiffness": 0.85, "damping": 0.12, "yield_strain": 0.08, "break_strain": 0.32, "damage_rate": 1.0}
  ],
  "parts": [
    {"id": 10, "anchor_node": 0, "detach_damage": 1.0, "name": "front_bumper"}
  ],
  "visual_map": {
    "body_panels": [],
    "part_meshes": []
  }
}
```

The example is intentionally small and is not a production car profile. A production profile must contain a well-connected structural layout with adequate cross-bracing and region-specific material values.

## Validation rules

A loader must reject:
- unsupported format versions;
- duplicate node, beam or part IDs;
- missing or invalid node references;
- self-connected beams;
- non-finite numeric values;
- negative inverse mass, contact radius or damage rate;
- non-positive rest lengths;
- break strain less than or equal to yield strain;
- visual-map weights that are negative or do not sum to approximately one.

## Runtime conversion

The authoring format is converted into the typed `dme_vehicle_definition` ABI struct and caller-owned arrays. The native engine copies the definition during `dme_create_vehicle`. The game must retain stable mapping IDs for applying returned node/part snapshots to the correct meshes.
