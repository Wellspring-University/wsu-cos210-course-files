# WSU-COS 210 LabBook | tests for Practical 2: the Resource hierarchy
import unittest

from labbook.resources import KINDS, Equipment, Resource, resource_from_row


class ResourceTest(unittest.TestCase):
    def test_resource_is_abstract(self):
        with self.assertRaises(TypeError):
            Resource("X-1", "anything")

    def test_equipment_rules(self):
        scope = Equipment("SCOPE-1", "Oscilloscope", needs_training=True)
        self.assertEqual((scope.max_hours("student"), scope.max_hours("staff")), (3, 8))
        self.assertFalse(scope.can_book("student"))
        self.assertTrue(scope.can_book("student", trained=True))
        self.assertTrue(scope.can_book("staff"))
        self.assertFalse(scope.can_book("visitor"))

    def test_room(self):
        room = KINDS["room"]("LAB-A", "Computing Lab A", 40)
        self.assertIsInstance(room, Resource)
        self.assertEqual((room.max_hours("student"), room.max_hours("staff")), (2, 10))
        self.assertEqual(room.describe(), "Computing Lab A (room), 40 seats")
        self.assertEqual(room.to_row()["capacity"], 40)
        with self.assertRaises(ValueError):
            KINDS["room"]("LAB-Z", "Empty", 0)

    def test_kit(self):
        kit = KINDS["kit"]("UNO-01", "Arduino Kit", ["Uno", "breadboard"])
        self.assertEqual(kit.max_hours("student"), 4)
        self.assertEqual(kit.describe(), "Arduino Kit (kit), 2 items")
        self.assertEqual(kit.to_row()["items"], "Uno;breadboard")

    def test_polymorphism(self):
        """The same call works on every kind: no if-statements on the type are needed."""
        things = [Equipment("PSU-1", "PSU"), KINDS["room"]("LAB-B", "Lab B", 30), KINDS["kit"]("ESP-01", "ESP32 Kit", ["ESP32"])]
        self.assertEqual([t.max_hours("student") for t in things], [3, 2, 4])
        self.assertEqual([t.kind for t in things], ["equipment", "room", "kit"])

    def test_factory(self):
        row = {"id": "LAB-A", "kind": "room", "name": "Lab A", "capacity": 40, "needs_training": 0, "items": None}
        self.assertEqual(type(resource_from_row(row)).__name__, "Room")
        row = {"id": "UNO-01", "kind": "kit", "name": "Kit", "capacity": None, "needs_training": 0, "items": "Uno;USB cable"}
        self.assertEqual(resource_from_row(row).items, ["Uno", "USB cable"])
        with self.assertRaises(ValueError):
            resource_from_row({"id": "X", "kind": "boat", "name": "?"})

    def test_bad_id(self):
        with self.assertRaises(ValueError):
            Equipment("bad id!", "x")


if __name__ == "__main__":
    unittest.main()
