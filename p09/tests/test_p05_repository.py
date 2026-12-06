# WSU-COS 210 LabBook | tests for Practical 5: SQLite persistence and parameterised queries
import os
import sqlite3
import tempfile
import unittest

from labbook.errors import ConflictError
from labbook.models import TimeSlot
from labbook.repository import SqliteStore, connect, init_db
from labbook.seed import load_resources
from labbook.service import BookingService

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "resources.csv")


def make_store(path=":memory:"):
    conn = connect(path)
    init_db(conn)
    store = SqliteStore(conn)
    load_resources(store, DATA)
    return store


class RepositoryTest(unittest.TestCase):
    def setUp(self):
        self.store = make_store()
        self.s = BookingService(self.store)

    def test_resources_loaded_as_the_right_classes(self):
        kinds = {r.id: type(r).__name__ for r in self.store.list_resources()}
        self.assertEqual(len(kinds), 10)
        self.assertEqual((kinds["LAB-A"], kinds["SCOPE-1"], kinds["UNO-01"]), ("Room", "Equipment", "Kit"))

    def test_add_booking_gets_an_id_from_the_database(self):
        b = self.s.book("ada", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12), "project")
        self.assertIsInstance(b.id, int)
        self.assertEqual(self.store.get_booking(b.id).to_dict(), b.to_dict())

    def test_bookings_for_filters_and_orders(self):
        for start in (14, 9, 11):
            self.s.book("ada", "student", "LAB-A", TimeSlot("2027-03-01", start, start + 1))
        self.s.book("ada", "student", "LAB-A", TimeSlot("2027-03-02", 8, 9))
        self.s.book("ada", "student", "LAB-B", TimeSlot("2027-03-01", 8, 9))
        day = self.store.bookings_for("LAB-A", TimeSlot("2027-03-01", 8, 9).day)
        self.assertEqual([b.slot.start for b in day], [9, 11, 14])
        self.assertEqual(len(self.store.bookings_for("LAB-A")), 4)

    def test_service_rules_still_apply(self):
        self.s.book("ada", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12))
        with self.assertRaises(ConflictError):
            self.s.book("bo", "student", "LAB-A", TimeSlot("2027-03-01", 11, 12))

    def test_data_survives_a_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.db")
            store = make_store(path)
            BookingService(store).book("ada", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12))
            store.conn.close()
            again = SqliteStore(connect(path))
            self.assertEqual(len(again.bookings_for("LAB-A")), 1)
            again.conn.close()

    def test_constraints_protect_the_data(self):
        with self.assertRaises(sqlite3.IntegrityError):
            with self.store.conn:
                self.store.conn.execute("INSERT INTO booking (resource_id, user, day, start, \"end\") VALUES ('NOPE', 'x', '2027-03-01', 9, 10)")
        with self.assertRaises(sqlite3.IntegrityError):
            with self.store.conn:
                self.store.conn.execute("INSERT INTO booking (resource_id, user, day, start, \"end\") VALUES ('LAB-A', 'x', '2027-03-01', 12, 10)")

    def test_search_is_safe_from_injection(self):
        attack = "' OR 1=1 --"
        self.assertEqual(self.store.search(attack), [])
        self.assertEqual(len(self.store.search_unsafe(attack)), 10)     # the unsafe version leaks every row
        self.assertEqual(self.store.search("scope"), [("SCOPE-1", "Oscilloscope 1 (2-channel)"), ("SCOPE-2", "Oscilloscope 2 (4-channel)")])


if __name__ == "__main__":
    unittest.main()
