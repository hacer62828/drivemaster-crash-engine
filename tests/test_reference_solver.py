import math
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from reference_solver import Beam, Contact, Node, Vec3, Vehicle, apply_contact, make_two_node_vehicle, step


class ReferenceSolverTests(unittest.TestCase):
    def test_pinned_node_never_moves(self):
        v = make_two_node_vehicle(distance=1.5)
        step(v, [], 1.0 / 60.0, iterations=12)
        self.assertEqual(v.nodes[0].position, Vec3())

    def test_beam_constraint_reduces_extension(self):
        v = make_two_node_vehicle(distance=1.5, stiffness=0.8)
        before = abs(v.nodes[1].position.x - v.nodes[0].position.x - 1.0)
        step(v, [], 1.0 / 60.0, iterations=8)
        after = abs(v.nodes[1].position.x - v.nodes[0].position.x - 1.0)
        self.assertLess(after, before)

    def test_contact_impulse_changes_nearby_node_velocity(self):
        v = Vehicle(nodes=[Node(Vec3(0, 0, 0)), Node(Vec3(20, 0, 0))], beams=[], contact_radius=2.0)
        ok = apply_contact(v, Contact(1, Vec3(), Vec3(1, 0, 0), 10.0))
        self.assertTrue(ok)
        self.assertGreater(v.nodes[0].velocity.x, 0.0)
        self.assertEqual(v.nodes[1].velocity, Vec3())

    def test_duplicate_contact_is_ignored(self):
        v = Vehicle(nodes=[Node(Vec3())], beams=[], contact_radius=2.0)
        c = Contact(7, Vec3(), Vec3(0, 1, 0), 5.0)
        self.assertTrue(apply_contact(v, c))
        first = v.nodes[0].velocity
        self.assertFalse(apply_contact(v, c))
        self.assertEqual(v.nodes[0].velocity, first)

    def test_fixed_step_is_repeatable(self):
        def simulate():
            v = make_two_node_vehicle(1.2)
            for _ in range(30):
                step(v, [], 1.0 / 60.0, gravity=Vec3(0, -9.81, 0), iterations=8)
            return [(n.position.x, n.position.y, n.position.z) for n in v.nodes]
        self.assertEqual(simulate(), simulate())

    def test_break_strain_marks_beam_broken(self):
        v = make_two_node_vehicle(distance=2.0, stiffness=0.0)
        v.beams[0].break_strain = 0.2
        step(v, [], 1.0 / 60.0, iterations=1)
        self.assertTrue(v.beams[0].broken)
        self.assertEqual(v.broken_beams, 1)

    def test_invalid_contact_is_rejected(self):
        v = Vehicle(nodes=[Node(Vec3())], beams=[], contact_radius=2.0)
        self.assertFalse(apply_contact(v, Contact(1, Vec3(), Vec3(), 10.0)))
        self.assertFalse(apply_contact(v, Contact(2, Vec3(), Vec3(1, 0, 0), float("nan"))))

    def test_invalid_step_is_rejected(self):
        v = make_two_node_vehicle()
        with self.assertRaises(ValueError):
            step(v, [], 0.0)

    def test_contact_limit_is_bounded(self):
        v = Vehicle(nodes=[Node(Vec3())], beams=[], contact_radius=2.0, max_contacts_per_step=2)
        contacts = [Contact(i, Vec3(), Vec3(1, 0, 0), 1.0) for i in range(5)]
        step(v, contacts, 1.0 / 60.0)
        self.assertEqual(len(v._seen), 2)


if __name__ == "__main__":
    unittest.main()
