#!/usr/bin/env python3
"""Load and exercise the NexLang-owned beam solver shared library."""
from __future__ import annotations

import ctypes
import math
import pathlib
import sys


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: test_nexlang_shared.py /path/to/libdme_nexlang.so")

    library_path = pathlib.Path(sys.argv[1]).resolve()
    library = ctypes.CDLL(str(library_path))

    library.dme_kernel_abi_version.argtypes = []
    library.dme_kernel_abi_version.restype = ctypes.c_uint32
    version = library.dme_kernel_abi_version()
    assert version == 1, f"unexpected public DME ABI version: {version}"

    library.dme_kernel_version.argtypes = []
    library.dme_kernel_version.restype = ctypes.c_int64
    kernel_version = library.dme_kernel_version()
    assert kernel_version == 1, f"unexpected kernel ABI version: {kernel_version}"
    print("stage: abi version", flush=True)

    library.dme_beam_solve.argtypes = [
        ctypes.POINTER(ctypes.c_double),
        ctypes.POINTER(ctypes.c_double),
    ]
    library.dme_beam_solve.restype = ctypes.c_int64

    # A and B positions, rest length, stiffness, inverse masses,
    # yield strain, damage rate, dt, existing damage, break strain.
    source_values = [
        0.0, 0.0, 0.0,
        3.0, 4.0, 0.0,
        4.0, 0.5, 1.0, 1.0,
        0.1, 1.5, 0.016, 0.0, 0.35,
    ]
    source = (ctypes.c_double * len(source_values))(*source_values)
    output = (ctypes.c_double * 6)(*([-1.0] * 6))

    status = library.dme_beam_solve(source, output)
    assert status == 0, f"beam solve failed: {status}"

    expected = [0.25, 0.5, 0.15, -0.15, 0.0036, 0.0]
    for index, value in enumerate(expected):
        assert math.isclose(output[index], value, rel_tol=1e-11, abs_tol=1e-12), (
            f"output[{index}] expected {value}, got {output[index]}"
        )
    print("stage: f64 beam function", flush=True)

    # Exercise the float32 entry point that matches Godot-facing scalar fields.
    library.dme_beam_solve_f32.argtypes = [
        ctypes.POINTER(ctypes.c_float),
        ctypes.POINTER(ctypes.c_float),
    ]
    library.dme_beam_solve_f32.restype = ctypes.c_int64
    f32_source_values = [
        0.0, 0.0, 0.0,
        3.0, 4.0, 0.0,
        4.0, 0.5, 1.0, 1.0,
        0.1, 1.5, 0.016, 0.0, 0.35,
    ]
    f32_source = (ctypes.c_float * len(f32_source_values))(*f32_source_values)
    f32_output = (ctypes.c_float * 6)(*([-1.0] * 6))
    f32_status = library.dme_beam_solve_f32(f32_source, f32_output)
    assert f32_status == 0, f"float32 beam solve failed: {f32_status}"
    f32_expected = [0.25, 0.5, 0.15, -0.15, 0.0036, 0.0]
    for index, value in enumerate(f32_expected):
        assert math.isclose(f32_output[index], value, rel_tol=1e-5, abs_tol=1e-7), (
            f"f32 output[{index}] expected {value}, got {f32_output[index]}"
        )
    print("stage: f32 beam function", flush=True)

    # Batch solver uses packed arrays of float32 nodes and beams.
    class Node(ctypes.Structure):
        _fields_ = [
            ("x", ctypes.c_float), ("y", ctypes.c_float),
            ("z", ctypes.c_float), ("inverse_mass", ctypes.c_float),
        ]

    class Beam(ctypes.Structure):
        _fields_ = [
            ("node_a", ctypes.c_uint32), ("node_b", ctypes.c_uint32),
            ("rest_length", ctypes.c_float), ("stiffness", ctypes.c_float),
            ("yield_strain", ctypes.c_float), ("break_strain", ctypes.c_float),
            ("damage_rate", ctypes.c_float), ("damage", ctypes.c_float),
            ("broken", ctypes.c_uint32), ("peak_strain", ctypes.c_float),
        ]

    library.dme_solve_beam_batch.argtypes = [
        ctypes.POINTER(Node), ctypes.c_int64,
        ctypes.POINTER(Beam), ctypes.c_int64,
        ctypes.POINTER(ctypes.c_float), ctypes.c_int64,
    ]
    library.dme_solve_beam_batch.restype = ctypes.c_int64
    nodes = (Node * 3)(
        Node(0.0, 0.0, 0.0, 1.0),
        Node(3.0, 4.0, 0.0, 1.0),
        Node(6.0, 4.0, 0.0, 1.0),
    )
    beams = (Beam * 2)(
        Beam(0, 1, 4.0, 0.5, 0.1, 0.35, 1.5, 0.0, 0, 0.0),
        Beam(1, 2, 3.0, 0.5, 0.1, 0.4, 1.5, 0.2, 1, 0.0),
    )
    delta_seconds = ctypes.c_float(0.016)
    processed = library.dme_solve_beam_batch(
        nodes, len(nodes), beams, len(beams), ctypes.byref(delta_seconds), 4
    )
    assert processed == 2, f"batch solver processed unexpected count: {processed}"
    assert math.isclose(nodes[0].x, 0.28125, rel_tol=1e-5, abs_tol=1e-6)
    assert math.isclose(nodes[0].y, 0.375, rel_tol=1e-5, abs_tol=1e-6)
    assert math.isclose(nodes[1].x, 2.71875, rel_tol=1e-5, abs_tol=1e-6)
    assert math.isclose(nodes[1].y, 3.625, rel_tol=1e-5, abs_tol=1e-6)
    assert math.isclose(nodes[2].x, 6.0, abs_tol=1e-7)
    assert math.isclose(beams[0].damage, 0.0036, rel_tol=1e-5, abs_tol=1e-7)
    assert beams[0].broken == 0
    assert math.isclose(beams[1].damage, 0.2, abs_tol=1e-7)
    assert beams[1].broken == 1
    print("stage: batched beam function", flush=True)

    # A bad index is found in the preflight pass before any node is moved.
    untouched_nodes = (Node * 2)(
        Node(0.0, 0.0, 0.0, 1.0),
        Node(3.0, 4.0, 0.0, 1.0),
    )
    invalid_beams = (Beam * 2)(
        Beam(0, 1, 4.0, 0.5, 0.1, 0.35, 1.5, 0.0, 0, 0.0),
        Beam(0, 9, 4.0, 0.5, 0.1, 0.35, 1.5, 0.0, 0, 0.0),
    )
    invalid_status = library.dme_solve_beam_batch(
        untouched_nodes, len(untouched_nodes), invalid_beams,
        len(invalid_beams), ctypes.byref(delta_seconds), 4
    )
    assert invalid_status == -2, f"invalid node index should return -2, got {invalid_status}"
    assert untouched_nodes[0].x == 0.0 and untouched_nodes[1].x == 3.0, (
        "batch validation modified nodes before rejecting invalid beam index"
    )

    # Apply a localized impulse using the exact point/normal/relative-velocity
    # concepts collected by DriveMaster's Godot contact bridge.
    library.dme_apply_contact.argtypes = [
        ctypes.POINTER(Node), ctypes.POINTER(ctypes.c_float),
        ctypes.c_int64, ctypes.POINTER(ctypes.c_float),
    ]
    library.dme_apply_contact.restype = ctypes.c_int64
    contact_nodes = (Node * 2)(
        Node(0.0, 0.0, 0.0, 1.0),
        Node(2.0, 0.0, 0.0, 1.0),
    )
    contact_velocities = (ctypes.c_float * 6)(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    # point(0,0,0), normal(+X), relative velocity(-10,0,0),
    # impulse=2, influence radius=3.
    contact_record = (ctypes.c_float * 11)(
        0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
        -10.0, 0.0, 0.0, 2.0, 3.0,
    )
    affected = library.dme_apply_contact(
        contact_nodes, contact_velocities, 2, contact_record
    )
    assert affected == 2, f"contact should affect two nodes, got {affected}"
    assert math.isclose(contact_velocities[0], 1.8, rel_tol=1e-5, abs_tol=1e-6)
    assert math.isclose(contact_velocities[3], 0.2, rel_tol=1e-5, abs_tol=1e-6)
    assert contact_velocities[1] == 0.0 and contact_velocities[2] == 0.0

    # Separating contacts are ignored and do not change velocities.
    separating_velocities = (ctypes.c_float * 6)(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    separating_record = (ctypes.c_float * 11)(
        0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
        10.0, 0.0, 0.0, 2.0, 3.0,
    )
    separating_count = library.dme_apply_contact(
        contact_nodes, separating_velocities, 2, separating_record
    )
    assert separating_count == 0
    assert list(separating_velocities) == [0.0] * 6
    print("stage: standalone contact function", flush=True)

    # Exercise one entire world step: contact impulse, gravity/velocity
    # integration, and iterative structural constraints.
    class WorldStep(ctypes.Structure):
        _fields_ = [
            ("nodes", ctypes.POINTER(Node)),
            ("node_count", ctypes.c_int64),
            ("velocities", ctypes.POINTER(ctypes.c_float)),
            ("beams", ctypes.POINTER(Beam)),
            ("beam_count", ctypes.c_int64),
            ("contacts", ctypes.POINTER(ctypes.c_float)),
            ("contact_count", ctypes.c_int64),
            ("delta_seconds", ctypes.POINTER(ctypes.c_float)),
            ("iterations", ctypes.c_int64),
            ("gravity_x", ctypes.c_float),
            ("gravity_y", ctypes.c_float),
            ("gravity_z", ctypes.c_float),
        ]

    library.dme_step_world.argtypes = [ctypes.POINTER(WorldStep)]
    library.dme_step_world.restype = ctypes.c_int64
    world_nodes = (Node * 2)(
        Node(0.0, 0.0, 0.0, 1.0),
        Node(2.0, 0.0, 0.0, 1.0),
    )
    world_velocities = (ctypes.c_float * 6)(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    world_beams = (Beam * 1)(
        Beam(0, 1, 2.0, 0.5, 0.1, 0.4, 1.5, 0.0, 0, 0.0),
    )
    world_contacts = (ctypes.c_float * 11)(
        0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
        -10.0, 0.0, 0.0, 2.0, 3.0,
    )
    world_dt = ctypes.c_float(0.016)
    world = WorldStep(
        world_nodes, 2, world_velocities, world_beams, 1,
        world_contacts, 1, ctypes.pointer(world_dt), 4, 0.0, -9.81, 0.0,
    )
    print("stage: before world step", flush=True)
    world_result = library.dme_step_world(ctypes.byref(world))
    print("stage: after world step", flush=True)
    assert world_result == 1, f"world step failed: {world_result}"
    assert math.isclose(world_velocities[0], 1.8, rel_tol=1e-5, abs_tol=1e-6)
    assert math.isclose(world_velocities[3], 0.2, rel_tol=1e-5, abs_tol=1e-6)
    assert math.isclose(world_velocities[1], -9.81 * 0.016, rel_tol=1e-5, abs_tol=1e-6)
    final_length = math.dist(
        (world_nodes[0].x, world_nodes[0].y, world_nodes[0].z),
        (world_nodes[1].x, world_nodes[1].y, world_nodes[1].z),
    )
    assert abs(final_length - 2.0) < 0.002, f"constraint solve did not converge: {final_length}"
    assert world_beams[0].peak_strain > 0.0

    # Invalid rest length must return a status without writing a result.
    invalid_source_values = source_values.copy()
    invalid_source_values[6] = 0.0
    invalid_source = (ctypes.c_double * len(invalid_source_values))(*invalid_source_values)
    invalid_output = (ctypes.c_double * 6)(*([-9.0] * 6))
    invalid_status = library.dme_beam_solve(invalid_source, invalid_output)
    assert invalid_status == 1, f"invalid input should return status 1, got {invalid_status}"
    assert list(invalid_output) == [-9.0] * 6, "invalid input partially modified output buffer"

    print("NexLang shared library: loaded")
    print(f"Kernel buffer ABI version: {version} (kernel ABI version {kernel_version})")
    print("Beam solve: strain=0.25 correction=0.5 node_deltas=(0.15,-0.15) damage=0.0036")
    print("Float32 Godot-facing buffer: passed")
    print("Batched node/beam pass: passed")
    print("Localized contact impulse distribution: passed")
    print("Integrated contact/gravity/beam world step: passed")
    print("Invalid beam index preflight: passed")
    print("Invalid rest length: rejected without modifying output")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
