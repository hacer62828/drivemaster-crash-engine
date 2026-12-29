"""Deterministic reference model for Nexlang crash-solver conformance.

This Python implementation is a test oracle only. It is not shipped or used by
DriveMaster at runtime and does not replace the Nexlang implementation.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import math


@dataclass
class Vec3:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def __add__(self, o): return Vec3(self.x + o.x, self.y + o.y, self.z + o.z)
    def __sub__(self, o): return Vec3(self.x - o.x, self.y - o.y, self.z - o.z)
    def scale(self, k): return Vec3(self.x * k, self.y * k, self.z * k)
    def dot(self, o): return self.x * o.x + self.y * o.y + self.z * o.z
    def length(self): return math.sqrt(self.dot(self))
    def finite(self): return math.isfinite(self.x) and math.isfinite(self.y) and math.isfinite(self.z)
    def normalized(self):
        n = self.length()
        return self.scale(1.0 / n) if n > 1e-9 else Vec3()


@dataclass
class Node:
    position: Vec3
    velocity: Vec3 = field(default_factory=Vec3)
    inverse_mass: float = 1.0
    fixed: bool = False


@dataclass
class Beam:
    a: int
    b: int
    rest_length: float
    stiffness: float = 0.8
    damping: float = 0.05
    yield_strain: float = 0.08
    break_strain: float = 0.35
    damage_rate: float = 1.0
    damage: float = 0.0
    broken: bool = False


@dataclass(frozen=True)
class Contact:
    contact_id: int
    point: Vec3
    normal: Vec3
    impulse: float


@dataclass
class Vehicle:
    nodes: list[Node]
    beams: list[Beam]
    contact_radius: float = 1.5
    max_contacts_per_step: int = 128
    step_index: int = 0
    broken_beams: int = 0
    _seen: set[int] = field(default_factory=set)


def _valid_scalar(x: float) -> bool:
    return math.isfinite(x)


def apply_contact(vehicle: Vehicle, contact: Contact) -> bool:
    if not _valid_scalar(contact.impulse) or contact.impulse <= 0.0:
        return False
    if not contact.point.finite() or not contact.normal.finite():
        return False
    if contact.contact_id in vehicle._seen or len(vehicle._seen) >= vehicle.max_contacts_per_step:
        return False
    if not _valid_scalar(vehicle.contact_radius) or vehicle.contact_radius <= 1e-9:
        return False
    normal = contact.normal.normalized()
    if normal.length() <= 1e-9:
        return False

    weights = []
    total = 0.0
    for node in vehicle.nodes:
        distance = (node.position - contact.point).length()
        weight = max(0.0, 1.0 - distance / vehicle.contact_radius) ** 2
        if node.fixed or node.inverse_mass <= 0.0:
            weight = 0.0
        weights.append(weight)
        total += weight
    if total <= 1e-12:
        return False

    for node, weight in zip(vehicle.nodes, weights):
        if weight <= 0.0:
            continue
        node.velocity = node.velocity + normal.scale(contact.impulse * weight / total * node.inverse_mass)
    vehicle._seen.add(contact.contact_id)
    return True


def solve_beam(vehicle: Vehicle, beam: Beam, dt: float) -> None:
    if beam.broken:
        return
    if beam.a < 0 or beam.b < 0 or beam.a >= len(vehicle.nodes) or beam.b >= len(vehicle.nodes) or beam.a == beam.b:
        return
    if not all(_valid_scalar(x) for x in (beam.rest_length, beam.stiffness, beam.damping, beam.yield_strain, beam.break_strain, beam.damage_rate)):
        return
    a, b = vehicle.nodes[beam.a], vehicle.nodes[beam.b]
    delta = b.position - a.position
    length = delta.length()
    if length <= 1e-9 or beam.rest_length <= 1e-9:
        return
    wa = 0.0 if a.fixed else max(0.0, a.inverse_mass)
    wb = 0.0 if b.fixed else max(0.0, b.inverse_mass)
    total = wa + wb
    if total <= 1e-12:
        return
    direction = delta.scale(1.0 / length)
    error = length - beam.rest_length
    correction = error * min(1.0, max(0.0, beam.stiffness))
    a.position = a.position + direction.scale(correction * wa / total)
    b.position = b.position - direction.scale(correction * wb / total)
    relative_speed = (b.velocity - a.velocity).dot(direction)
    damp = relative_speed * min(1.0, max(0.0, beam.damping)) / total
    a.velocity = a.velocity + direction.scale(damp * wa)
    b.velocity = b.velocity - direction.scale(damp * wb)
    strain = abs(length - beam.rest_length) / max(beam.rest_length, 1e-9)
    if strain > beam.yield_strain:
        beam.damage = min(1.0, beam.damage + (strain - beam.yield_strain) * beam.damage_rate * dt)
    if strain >= beam.break_strain or beam.damage >= 1.0:
        beam.broken = True
        vehicle.broken_beams += 1


def step(vehicle: Vehicle, contacts: list[Contact], dt: float, gravity: Vec3 = Vec3(), iterations: int = 8) -> None:
    if not _valid_scalar(dt) or dt <= 0.0 or iterations <= 0:
        raise ValueError("dt and iterations must be positive and finite")
    if not gravity.finite():
        raise ValueError("gravity must be finite")
    vehicle._seen.clear()
    for contact in contacts[:vehicle.max_contacts_per_step]:
        apply_contact(vehicle, contact)
    for node in vehicle.nodes:
        if node.fixed or node.inverse_mass <= 0.0:
            continue
        node.velocity = node.velocity + gravity.scale(dt)
        node.position = node.position + node.velocity.scale(dt)
    for _ in range(iterations):
        for beam in vehicle.beams:
            solve_beam(vehicle, beam, dt)
    vehicle.step_index += 1
    for node in vehicle.nodes:
        if not node.position.finite() or not node.velocity.finite():
            raise FloatingPointError("solver produced a non-finite node state")


def make_two_node_vehicle(distance: float = 1.0, stiffness: float = 1.0) -> Vehicle:
    return Vehicle(
        nodes=[Node(Vec3(0, 0, 0), inverse_mass=0, fixed=True), Node(Vec3(distance, 0, 0))],
        beams=[Beam(0, 1, 1.0, stiffness=stiffness)]
    )
