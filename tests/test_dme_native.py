#!/usr/bin/env python3
"""Native integration tests for the NexLang DriveMaster kernel."""
from __future__ import annotations

import ctypes
import math
import struct
import sys
from pathlib import Path


class NexLangBuffer(ctypes.Structure):
    _fields_ = [("data", ctypes.c_void_p), ("byte_length", ctypes.c_uint64)]


def span(array: object, size: int | None = None) -> NexLangBuffer:
    return NexLangBuffer(ctypes.cast(array, ctypes.c_void_p), size if size is not None else ctypes.sizeof(array))


def close(a: float, b: float, *, tol: float = 1e-5) -> bool:
    return math.isclose(a, b, rel_tol=tol, abs_tol=tol)


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: test_dme_native.py /path/to/libdme_nexlang.so")

    lib = ctypes.CDLL(str(Path(sys.argv[1]).resolve()))
    lib.dme_kernel_abi_version.argtypes = []
    lib.dme_kernel_abi_version.restype = ctypes.c_int64
    lib.dme_kernel_version.argtypes = []
    lib.dme_kernel_version.restype = ctypes.c_int64
    assert lib.dme_kernel_abi_version() == 1
    assert lib.dme_kernel_version() == 1

    # f32 scalar beam-kernel parity vector.
    lib.dme_beam_solve_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer)
    ]
    lib.dme_beam_solve_f32.restype = ctypes.c_int64
    source_values = [
        0.0, 0.0, 0.0, 3.0, 4.0, 0.0, 4.0, 0.5,
        1.0, 1.0, 0.1, 1.5, 0.016, 0.0, 0.35,
    ]
    source = (ctypes.c_float * len(source_values))(*source_values)
    output = (ctypes.c_float * 6)(*([-1.0] * 6))
    assert lib.dme_beam_solve_f32(ctypes.byref(span(source)), ctypes.byref(span(output))) == 0
    expected = [0.25, 0.5, 0.15, -0.15, 0.0036, 0.0]
    for index, value in enumerate(expected):
        assert close(output[index], value, tol=2e-5), (index, output[index], value)

    # Automatically derive a 67-node / 192-record structure and four-node
    # deformation weights for an imported cuboid mesh.
    vertices_data = [
        -1.0, -0.5, -2.0,  1.0, -0.5, -2.0,
        -1.0,  0.5, -2.0,  1.0,  0.5, -2.0,
        -1.0, -0.5,  2.0,  1.0, -0.5,  2.0,
        -1.0,  0.5,  2.0,  1.0,  0.5,  2.0,
    ]
    vertices = (ctypes.c_float * len(vertices_data))(*vertices_data)
    node_storage = ctypes.create_string_buffer(67 * 16)
    beam_storage = ctypes.create_string_buffer(192 * 40)
    map_storage = ctypes.create_string_buffer(8 * 32)
    summary = ctypes.create_string_buffer(8)

    lib.dme_auto_rig_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
    ]
    lib.dme_auto_rig_f32.restype = ctypes.c_int64
    status = lib.dme_auto_rig_f32(
        ctypes.byref(span(vertices)),
        8,
        ctypes.byref(span(node_storage)),
        ctypes.byref(span(beam_storage)),
        ctypes.byref(span(map_storage)),
        ctypes.byref(span(summary)),
    )
    assert status == 0, f"auto-rig returned {status}"

    node_count, beam_count = struct.unpack_from("<II", summary.raw)
    assert node_count == 67, node_count
    assert beam_count == 192, beam_count

    for beam_index in range(beam_count):
        node_a, node_b, rest_length = struct.unpack_from("<II f", beam_storage.raw, beam_index * 40)
        assert node_a < node_count and node_b < node_count
        assert rest_length > 0.0001

    for vertex_index in range(8):
        offset = vertex_index * 32
        ids = struct.unpack_from("<4I", map_storage.raw, offset)
        weights = struct.unpack_from("<4f", map_storage.raw, offset + 16)
        assert all(node_id < node_count for node_id in ids)
        assert all(weight >= 0.0 for weight in weights)
        assert close(sum(weights), 1.0, tol=2e-4), (vertex_index, weights)

    antiroll_records = []
    for beam_index in range(beam_count):
        record = beam_storage.raw[beam_index * 40:(beam_index + 1) * 40]
        flag = struct.unpack_from("<I", record, 32)[0]
        if flag == 3:
            antiroll_records.append(struct.unpack_from("<II6f", record, 0))
    assert len(antiroll_records) == 2, antiroll_records
    assert {(record[0], record[1]) for record in antiroll_records} == {(63, 64), (65, 66)}
    assert all(record[3] > 0.0 and record[4] > 0.0 for record in antiroll_records)

    lib.dme_solve_anti_roll_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.c_int64, ctypes.POINTER(NexLangBuffer), ctypes.c_int64, ctypes.c_double,
    ]
    lib.dme_solve_anti_roll_f32.restype = ctypes.c_int64
    antiroll_nodes = ctypes.create_string_buffer(32)
    struct.pack_into("<8f", antiroll_nodes, 0,
                     0.0, -0.2, 0.0, 1.0,
                     0.0, 0.0, 0.0, 1.0)
    antiroll_velocities = ctypes.create_string_buffer(24)
    antiroll_beam = ctypes.create_string_buffer(40)
    struct.pack_into("<II6fIf", antiroll_beam, 0,
                     0, 1, 1.0, 950.0, 0.25, 3200.0, 18.0, 0.0, 3, 0.0)
    antiroll_count = lib.dme_solve_anti_roll_f32(
        ctypes.byref(span(antiroll_nodes)),
        ctypes.byref(span(antiroll_velocities)),
        2,
        ctypes.byref(span(antiroll_beam)),
        1,
        1.0 / 60.0,
    )
    assert antiroll_count == 1, antiroll_count
    antiroll_velocity_values = struct.unpack_from("<6f", antiroll_velocities.raw)
    assert antiroll_velocity_values[1] > 0.0, antiroll_velocity_values
    assert antiroll_velocity_values[4] < 0.0, antiroll_velocity_values

    lib.dme_solve_beam_batch.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
        ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
        ctypes.c_double, ctypes.c_int64,
    ]
    lib.dme_solve_beam_batch.restype = ctypes.c_int64

    # Generate independent part anchors and material-scaled attachment beams.
    lib.dme_attach_parts_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
        ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.c_int64, ctypes.POINTER(NexLangBuffer),
    ]
    lib.dme_attach_parts_f32.restype = ctypes.c_int64
    extended_nodes = ctypes.create_string_buffer(70 * 16)
    extended_beams = ctypes.create_string_buffer(195 * 40)
    ctypes.memmove(extended_nodes, node_storage, 67 * 16)
    ctypes.memmove(extended_beams, beam_storage, 192 * 40)
    part_center_values = (ctypes.c_float * 9)(
        0.9, 0.0, 0.0,      # door
        0.0, 0.6, 0.0,      # glass
        0.0, 0.0, -2.5,     # bumper
    )
    part_profile_values = (ctypes.c_float * 15)(
        0.35, 0.12, 0.35, 8.0, 0.50,
        0.20, 0.08, 0.22, 10.0, 0.85,
        0.28, 0.10, 0.30, 7.0, 0.65,
    )
    part_summary = ctypes.create_string_buffer(8)
    attached_parts = lib.dme_attach_parts_f32(
        ctypes.byref(span(extended_nodes)), 67,
        ctypes.byref(span(extended_beams)), 192,
        ctypes.byref(span(part_center_values)),
        ctypes.byref(span(part_profile_values)),
        3,
        ctypes.byref(span(part_summary)),
    )
    assert attached_parts == 3, attached_parts
    expanded_node_count, expanded_beam_count = struct.unpack_from("<II", part_summary.raw)
    assert expanded_node_count == 70, expanded_node_count
    assert expanded_beam_count == 195, expanded_beam_count
    for part_index in range(3):
        node_a, node_b, rest = struct.unpack_from("<II f", extended_beams.raw, (192 + part_index) * 40)
        assert node_a < 67, node_a
        assert node_b == 67 + part_index, node_b
        assert rest > 0.0001, rest
        assert struct.unpack_from("<I", extended_beams.raw, (192 + part_index) * 40 + 32)[0] == 0
        assert struct.unpack_from("<f", extended_beams.raw, (192 + part_index) * 40 + 20)[0] > 0

    # A part anchor which is displaced beyond its profile's break strain
    # should break its own attachment beam independently of the chassis.
    part_nodes = (ctypes.c_float * 3).from_buffer(extended_nodes, 67 * 16)
    part_nodes[0] += 1.0
    broken_parts = lib.dme_solve_beam_batch(
        ctypes.byref(span(extended_nodes)), 70,
        ctypes.byref(span(extended_beams)), 195,
        1.0 / 60.0, 1,
    )
    assert broken_parts == 195, broken_parts
    first_attachment_state = struct.unpack_from("<I", extended_beams.raw, 192 * 40 + 32)[0]
    assert first_attachment_state == 1, first_attachment_state

    # Run the iterative structural solver against the generated graph after
    # nudging a node; it must return the processed beam count and move state.
    class Node(ctypes.Structure):
        _fields_ = [
            ("x", ctypes.c_float), ("y", ctypes.c_float),
            ("z", ctypes.c_float), ("inverse_mass", ctypes.c_float),
        ]

    nodes = (Node * node_count).from_buffer(node_storage)
    beams_ptr = ctypes.cast(beam_storage, ctypes.c_void_p)
    original_x = nodes[0].x
    nodes[0].x += 0.2
    solved = lib.dme_solve_beam_batch(
        ctypes.byref(span(node_storage)),
        node_count,
        ctypes.byref(span(beam_storage)),
        beam_count,
        1.0 / 60.0,
        4,
    )
    assert solved == beam_count, solved
    assert abs(nodes[0].x - original_x) < 0.2, (original_x, nodes[0].x)

    # Four corner wheel hubs use validated spring-damper constraints.
    lib.dme_solve_suspension_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.c_int64, ctypes.POINTER(NexLangBuffer), ctypes.c_int64, ctypes.c_double,
    ]
    lib.dme_solve_suspension_f32.restype = ctypes.c_int64
    suspension_nodes = ctypes.create_string_buffer(32)
    struct.pack_into("<8f", suspension_nodes, 0,
                     0.0, 0.0, 0.0, 1.0,
                     0.0, -1.2, 0.0, 1.0)
    suspension_velocities = ctypes.create_string_buffer(24)
    suspension_beam = ctypes.create_string_buffer(40)
    struct.pack_into("<II6fIf", suspension_beam, 0,
                     0, 1, 1.0, 180.0, 0.32, 6500.0, 24.0, 0.0, 2, 0.0)
    spring_count = lib.dme_solve_suspension_f32(
        ctypes.byref(span(suspension_nodes)),
        ctypes.byref(span(suspension_velocities)),
        2,
        ctypes.byref(span(suspension_beam)),
        1,
        1.0 / 60.0,
    )
    assert spring_count == 1, spring_count
    spring_vy = struct.unpack_from("<6f", suspension_velocities.raw)
    assert spring_vy[1] < 0.0 and spring_vy[4] > 0.0, spring_vy

    # Generated suspension record layout and four independent hub anchors.
    generated_springs = []
    for beam_index in range(beam_count):
        record = beam_storage.raw[beam_index * 40:(beam_index + 1) * 40]
        flag = struct.unpack_from("<I", record, 32)[0]
        if flag == 2:
            generated_springs.append(struct.unpack_from("<II6f", record, 0))
    assert len(generated_springs) == 4, generated_springs
    assert {spring[1] for spring in generated_springs} == {63, 64, 65, 66}
    assert all(spring[2] > 0.0 and spring[3] > 0.0 for spring in generated_springs)

    # Too-small spans must fail before any access or mutation.
    short_nodes = ctypes.create_string_buffer(15)
    full_beams = ctypes.create_string_buffer(40)
    struct.pack_into("<II f", full_beams, 0, 0, 1, 1.0)
    assert lib.dme_solve_beam_batch(
        ctypes.byref(span(short_nodes)), 2,
        ctypes.byref(span(full_beams)), 1,
        1.0 / 60.0, 1,
    ) == -5

    # Localized contact impulse is distributed only to nodes inside the radius.
    lib.dme_apply_contact.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.c_int64, ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
    ]
    lib.dme_apply_contact.restype = ctypes.c_int64
    contact_nodes = (ctypes.c_float * 8)(
        0.0, 0.0, 0.0, 1.0,
        5.0, 0.0, 0.0, 1.0,
    )
    contact_velocities = (ctypes.c_float * 6)(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    contact_record = (ctypes.c_float * 11)(
        0.0, 0.0, 0.0,
        1.0, 0.0, 0.0,
        -10.0, 0.0, 0.0,
        10.0, 2.0,
    )
    affected = lib.dme_apply_contact(
        ctypes.byref(span(contact_nodes)),
        ctypes.byref(span(contact_velocities)),
        2,
        ctypes.byref(span(contact_record)),
        0,
    )
    assert affected == 1, affected
    assert close(contact_velocities[0], 10.0)
    assert close(contact_velocities[3], 0.0)

    # Coulomb-limited tangential friction: high sideways slip is reduced by
    # at most mu * normal impulse, while the normal response stays unchanged.
    friction_velocities = (ctypes.c_float * 6)(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    friction_contact = (ctypes.c_float * 11)(
        0.0, 0.0, 0.0,
        1.0, 0.0, 0.0,
        -10.0, 100.0, 0.0,
        10.0, 2.0,
    )
    friction_affected = lib.dme_apply_contact(
        ctypes.byref(span(contact_nodes)),
        ctypes.byref(span(friction_velocities)),
        2,
        ctypes.byref(span(friction_contact)),
        0,
    )
    assert friction_affected == 1, friction_affected
    assert close(friction_velocities[0], 10.0)
    assert close(friction_velocities[1], -5.5, tol=2e-5), friction_velocities[1]
    assert close(friction_velocities[3], 0.0)
    assert close(friction_velocities[4], 0.0)

    # Fixed-step world: contact impulse, gravity/integration, and beam pass.
    world_nodes = ctypes.create_string_buffer(32)
    struct.pack_into(
        "<8f", world_nodes, 0,
        0.0, 0.0, 0.0, 1.0,
        2.0, 0.0, 0.0, 1.0,
    )
    world_velocities = ctypes.create_string_buffer(24)
    world_beams = ctypes.create_string_buffer(40)
    struct.pack_into("<II6fIf", world_beams, 0,
                     0, 1, 2.0, 0.5, 0.1, 0.9, 1.5, 0.0, 0, 0.0)
    world_contacts = ctypes.create_string_buffer(44)
    struct.pack_into("<11f", world_contacts, 0,
                     0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
                     -10.0, 0.0, 0.0, 10.0, 2.0)
    lib.dme_step_world_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.c_int64, ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
        ctypes.POINTER(NexLangBuffer), ctypes.c_int64,
        ctypes.c_double, ctypes.c_int64,
        ctypes.c_double, ctypes.c_double, ctypes.c_double,
    ]
    lib.dme_step_world_f32.restype = ctypes.c_int64
    stepped = lib.dme_step_world_f32(
        ctypes.byref(span(world_nodes)),
        ctypes.byref(span(world_velocities)),
        2,
        ctypes.byref(span(world_beams)),
        1,
        ctypes.byref(span(world_contacts)),
        1,
        1.0 / 60.0,
        4,
        0.0, -9.81, 0.0,
    )
    assert stepped == 1, stepped
    world_velocity_values = struct.unpack_from("<6f", world_velocities.raw)
    assert world_velocity_values[0] > 0.0
    assert world_velocity_values[1] < 0.0

    # Invalid beam references must be rejected before contact or integration
    # changes the caller's node/velocity buffers.
    invalid_nodes = ctypes.create_string_buffer(32)
    struct.pack_into("<8f", invalid_nodes, 0,
                     0.0, 0.0, 0.0, 1.0, 2.0, 0.0, 0.0, 1.0)
    invalid_velocity = ctypes.create_string_buffer(24)
    invalid_beam = ctypes.create_string_buffer(40)
    struct.pack_into("<II6fIf", invalid_beam, 0,
                     0, 9, 2.0, 0.5, 0.1, 0.9, 1.5, 0.0, 0, 0.0)
    before_nodes = bytes(invalid_nodes)
    before_velocity = bytes(invalid_velocity)
    invalid_result = lib.dme_step_world_f32(
        ctypes.byref(span(invalid_nodes)),
        ctypes.byref(span(invalid_velocity)),
        2,
        ctypes.byref(span(invalid_beam)),
        1,
        ctypes.byref(span(world_contacts)),
        1,
        1.0 / 60.0,
        4,
        0.0, -9.81, 0.0,
    )
    assert invalid_result == -2, invalid_result
    assert bytes(invalid_nodes) == before_nodes
    assert bytes(invalid_velocity) == before_velocity

    # Position correction must update node velocities after constraints.
    lib.dme_reconcile_velocity_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.POINTER(NexLangBuffer), ctypes.c_int64, ctypes.c_double, ctypes.c_double,
    ]
    lib.dme_reconcile_velocity_f32.restype = ctypes.c_int64
    old_nodes = ctypes.create_string_buffer(32)
    new_nodes = ctypes.create_string_buffer(32)
    reconciled_velocities = ctypes.create_string_buffer(24)
    struct.pack_into("<8f", old_nodes, 0,
                     0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0)
    struct.pack_into("<8f", new_nodes, 0,
                     1.0, 2.0, -1.0, 1.0, 0.0, 0.0, 0.0, 0.0)
    reconcile_result = lib.dme_reconcile_velocity_f32(
        ctypes.byref(span(old_nodes)), ctypes.byref(span(new_nodes)),
        ctypes.byref(span(reconciled_velocities)), 2, 0.05, 0.9,
    )
    assert reconcile_result == 2, f"velocity reconciliation returned {reconcile_result}"
    reconciled = struct.unpack_from("<6f", reconciled_velocities.raw)
    assert close(reconciled[0], 18.0)
    assert close(reconciled[1], 36.0)
    assert close(reconciled[2], -18.0)
    assert reconciled[3:] == (0.0, 0.0, 0.0)

    # Fitting real imported wheel centers must move the four hubs and
    # recompute suspension and anti-roll rest lengths in NexLang.
    lib.dme_fit_wheel_hubs_f32.argtypes = [
        ctypes.POINTER(NexLangBuffer), ctypes.POINTER(NexLangBuffer),
        ctypes.POINTER(NexLangBuffer),
    ]
    lib.dme_fit_wheel_hubs_f32.restype = ctypes.c_int64
    wheel_nodes = ctypes.create_string_buffer(67 * 16)
    wheel_beams = ctypes.create_string_buffer(192 * 40)
    wheel_centers = ctypes.create_string_buffer(48)
    sample_vertices = ctypes.create_string_buffer(8 * 12)
    struct.pack_into("<24f", sample_vertices, 0,
                     -2.0, -0.5, -1.0, 2.0, -0.5, -1.0,
                     -2.0, 0.5, -1.0, 2.0, 0.5, -1.0,
                     -2.0, -0.5, 1.0, 2.0, -0.5, 1.0,
                     -2.0, 0.5, 1.0, 2.0, 0.5, 1.0)
    wheel_rig_summary = ctypes.create_string_buffer(8)
    wheel_map = ctypes.create_string_buffer(8 * 32)
    assert lib.dme_auto_rig_f32(
        ctypes.byref(span(sample_vertices)), 8,
        ctypes.byref(span(wheel_nodes)), ctypes.byref(span(wheel_beams)),
        ctypes.byref(span(wheel_map)), ctypes.byref(span(wheel_rig_summary)),
    ) == 0

    # Automatic structural zones should produce softer front/rear crumple
    # beams and a distinct lighter upper-structure profile.
    generated_stiffness = [
        struct.unpack_from("<f", wheel_beams.raw, beam_index * 40 + 12)[0]
        for beam_index in range(192)
        if struct.unpack_from("<I", wheel_beams.raw, beam_index * 40 + 32)[0] == 0
    ]
    assert generated_stiffness, "automatic rig did not create structural beams"
    assert any(close(value, 0.48) for value in generated_stiffness), generated_stiffness
    assert any(close(value, 0.56) for value in generated_stiffness), generated_stiffness
    assert any(close(value, 0.74) for value in generated_stiffness), generated_stiffness
    generated_inverse_masses = [
        struct.unpack_from("<f", wheel_nodes.raw, node_index * 16 + 12)[0]
        for node_index in range(63)
    ]
    assert any(close(value, 0.72) for value in generated_inverse_masses), generated_inverse_masses
    assert any(close(value, 1.38) for value in generated_inverse_masses), generated_inverse_masses

    struct.pack_into("<12f", wheel_centers, 0,
                     -1.0, -0.4, 1.5, 1.0, -0.4, 1.5,
                     -1.0, -0.4, -1.5, 1.0, -0.4, -1.5)
    assert lib.dme_fit_wheel_hubs_f32(
        ctypes.byref(span(wheel_nodes)), ctypes.byref(span(wheel_beams)),
        ctypes.byref(span(wheel_centers)),
    ) == 4
    fitted_nodes = struct.unpack_from("<268f", wheel_nodes.raw)
    assert close(fitted_nodes[63 * 4], -1.0)
    assert close(fitted_nodes[63 * 4 + 2], 1.5)
    suspension_lengths = []
    antiroll_lengths = []
    for beam_index in range(192):
        offset = beam_index * 40
        beam_kind = struct.unpack_from("<I", wheel_beams.raw, offset + 32)[0]
        rest_length = struct.unpack_from("<f", wheel_beams.raw, offset + 8)[0]
        if beam_kind == 2:
            suspension_lengths.append(rest_length)
        elif beam_kind == 3:
            antiroll_lengths.append(rest_length)
    assert len(suspension_lengths) == 4 and all(value > 0.1 for value in suspension_lengths)
    assert len(antiroll_lengths) == 2 and all(value > 0.1 for value in antiroll_lengths)

    # A tapered model must produce station-specific cross sections rather
    # than a uniform bounding-box lattice.
    tapered_vertices = ctypes.create_string_buffer(28 * 12)
    vertex_cursor = 0
    for station_index in range(7):
        z = -3.0 + station_index
        if station_index in (0, 6):
            half_width = 0.5
        elif station_index == 3:
            half_width = 1.5
        else:
            half_width = 0.9
        for x, y in [
            (-half_width, -0.5), (half_width, -0.5),
            (-half_width, 0.5), (half_width, 0.5),
        ]:
            struct.pack_into("<3f", tapered_vertices, vertex_cursor * 12, x, y, z)
            vertex_cursor += 1
    tapered_nodes = ctypes.create_string_buffer(67 * 16)
    tapered_beams = ctypes.create_string_buffer(192 * 40)
    tapered_map = ctypes.create_string_buffer(28 * 32)
    tapered_summary = ctypes.create_string_buffer(8)
    assert lib.dme_auto_rig_f32(
        ctypes.byref(span(tapered_vertices)), 28,
        ctypes.byref(span(tapered_nodes)), ctypes.byref(span(tapered_beams)),
        ctypes.byref(span(tapered_map)), ctypes.byref(span(tapered_summary)),
    ) == 0
    tapered_first_station_left = struct.unpack_from("<f", tapered_nodes.raw, 0)[0]
    tapered_middle_station_left = struct.unpack_from("<f", tapered_nodes.raw, 27 * 16)[0]
    assert close(tapered_first_station_left, -0.5), tapered_first_station_left
    assert close(tapered_middle_station_left, -1.5), tapered_middle_station_left

    print("NexLang engine ABI exports: passed")
    print("Localized contact impulse: passed")
    print("Coulomb-limited tangential friction: passed")
    print("Fixed-step contact/gravity/beam world: passed")
    print("World preflight leaves invalid inputs unchanged: passed")
    print("f32 beam solver regression vector: passed")
    print("Automatic 67-node / 192-beam chassis, suspension and anti-roll rig: passed")
    print("Geometry-fitted tapered chassis cross-sections: passed")
    print("Anti-roll left/right wheel coupling: passed")
    print("Four-node vertex deformation weights: passed")
    print("Generated vehicle graph solver pass: passed")
    print("Undersized buffer preflight: passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
