# WSU-COS 210 LabBook | tests for Practical 3: BookingService and its exceptions
import unittest

from labbook.errors import ConflictError, LabBookError, NotFoundError, PermissionDenied, ValidationError
from labbook.models import TimeSlot
from labbook.resources import KINDS, Equipment
from labbook.service import BookingService


def make_service():
    s = BookingService()
    s.store.add_resource(KINDS["room"]("LAB-A", "Computing Lab A", 40))
    s.store.add_resource(Equipment("SCOPE-1", "Oscilloscope 1", needs_training=True))
    s.store.add_resource(KINDS["kit"]("UNO-01", "Arduino Kit 01", ["Uno"]))
    return s


def slot(start, end, day="2027-03-01"):
    return TimeSlot(day, start, end)


class BookTest(unittest.TestCase):
    def setUp(self):
        self.s = make_service()

    def test_book_and_schedule(self):
        b = self.s.book("ada", "student", "LAB-A", slot(10, 12), "project")
        self.assertEqual(self.s.schedule("LAB-A", "2027-03-01"), [b])

    def test_errors_share_a_base_class(self):
        for cls in (ConflictError, NotFoundError, PermissionDenied, ValidationError):
            self.assertTrue(issubclass(cls, LabBookError))

    def test_unknown_resource(self):
        with self.assertRaises(NotFoundError):
            self.s.book("ada", "student", "NOPE", slot(10, 11))

    def test_training_needed(self):
        with self.assertRaises(PermissionDenied):
            self.s.book("ada", "student", "SCOPE-1", slot(10, 11))
        self.s.book("ada", "student", "SCOPE-1", slot(10, 11), trained=True)

    def test_too_long(self):
        with self.assertRaises(ValidationError) as cm:
            self.s.book("ada", "student", "LAB-A", slot(9, 12))
        self.assertEqual(cm.exception.field, "end")
        self.s.book("tutor", "staff", "LAB-A", slot(9, 12))

    def test_conflict_names_the_booking_in_the_way(self):
        first = self.s.book("ada", "student", "LAB-A", slot(10, 12))
        with self.assertRaises(ConflictError) as cm:
            self.s.book("bo", "student", "LAB-A", slot(11, 13))
        self.assertIs(cm.exception.existing, first)
        self.assertEqual(cm.exception.status, 409)

    def test_touching_slots_and_other_resources_are_fine(self):
        self.s.book("ada", "student", "LAB-A", slot(10, 12))
        self.s.book("bo", "student", "LAB-A", slot(12, 14))
        self.s.book("cy", "student", "UNO-01", slot(10, 12))
        self.assertEqual(len(self.s.store.all_bookings()), 3)

    def test_log_records_every_attempt(self):
        self.s.book("ada", "student", "LAB-A", slot(10, 12))
        with self.assertRaises(ConflictError):
            self.s.book("bo", "student", "LAB-A", slot(10, 11))
        self.assertEqual([entry[3] for entry in self.s.log], ["ok", "ConflictError"])


class CancelTest(unittest.TestCase):
    def setUp(self):
        self.s = make_service()
        self.b = self.s.book("ada", "student", "LAB-A", slot(10, 12))

    def test_owner_can_cancel(self):
        self.s.cancel(self.b.id, "ada", "student")
        self.assertEqual(self.s.schedule("LAB-A", "2027-03-01"), [])

    def test_other_student_cannot_cancel(self):
        with self.assertRaises(PermissionDenied):
            self.s.cancel(self.b.id, "bo", "student")
        self.assertEqual(len(self.s.schedule("LAB-A", "2027-03-01")), 1)

    def test_staff_can_cancel(self):
        self.s.cancel(self.b.id, "tutor", "staff")
        self.assertEqual(self.s.schedule("LAB-A", "2027-03-01"), [])

    def test_unknown_booking(self):
        with self.assertRaises(NotFoundError):
            self.s.cancel(999, "ada", "student")


class AllOrNothingTest(unittest.TestCase):
    def test_book_many_rolls_back(self):
        s = make_service()
        s.book("bo", "student", "UNO-01", slot(14, 15))
        with self.assertRaises(ConflictError):
            s.book_many("ada", "student", [("LAB-A", slot(10, 12)), ("UNO-01", slot(13, 15))])
        self.assertEqual(s.schedule("LAB-A", "2027-03-01"), [], "the first booking must be undone")

    def test_book_many_success(self):
        s = make_service()
        done = s.book_many("ada", "student", [("LAB-A", slot(10, 12)), ("UNO-01", slot(10, 12))])
        self.assertEqual(len(done), 2)


if __name__ == "__main__":
    unittest.main()
