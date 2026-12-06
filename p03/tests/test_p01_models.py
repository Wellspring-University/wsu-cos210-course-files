# WSU-COS 210 LabBook | tests for Practical 1: TimeSlot and Booking
# Run from the project folder:  python -m unittest -v tests.test_p01_models
import unittest
from datetime import date

from labbook.models import Booking, TimeSlot


class TimeSlotTest(unittest.TestCase):
    def test_valid_slot(self):
        s = TimeSlot("2027-03-01", 10, 12)
        self.assertEqual((s.day, s.start, s.end, s.hours), (date(2027, 3, 1), 10, 12, 2))

    def test_rejects_bad_hours(self):
        for start, end in [(7, 9), (10, 10), (12, 10), (17, 19)]:
            with self.subTest(start=start, end=end):
                with self.assertRaises(ValueError):
                    TimeSlot("2027-03-01", start, end)

    def test_rejects_bad_types(self):
        with self.assertRaises(TypeError):
            TimeSlot("2027-03-01", "10", 12)
        with self.assertRaises(ValueError):
            TimeSlot("01/03/2027", 10, 12)

    def test_read_only(self):
        s = TimeSlot("2027-03-01", 10, 12)
        with self.assertRaises(AttributeError):
            s.start = 9

    def test_overlaps(self):
        a = TimeSlot("2027-03-01", 10, 12)
        self.assertTrue(a.overlaps(TimeSlot("2027-03-01", 11, 13)))
        self.assertTrue(a.overlaps(TimeSlot("2027-03-01", 9, 17)))
        self.assertTrue(a.overlaps(a))

    def test_touching_and_other_days_do_not_overlap(self):
        a = TimeSlot("2027-03-01", 10, 12)
        self.assertFalse(a.overlaps(TimeSlot("2027-03-01", 12, 14)))
        self.assertFalse(a.overlaps(TimeSlot("2027-03-01", 8, 10)))
        self.assertFalse(a.overlaps(TimeSlot("2027-03-02", 10, 12)))

    def test_equality_and_hash(self):
        self.assertEqual(TimeSlot("2027-03-01", 10, 12), TimeSlot("2027-03-01", 10, 12))
        self.assertNotEqual(TimeSlot("2027-03-01", 10, 12), TimeSlot("2027-03-01", 10, 13))
        self.assertEqual(len({TimeSlot("2027-03-01", 10, 12), TimeSlot("2027-03-01", 10, 12)}), 1)

    def test_sorting(self):
        slots = [TimeSlot("2027-03-02", 8, 9), TimeSlot("2027-03-01", 14, 15), TimeSlot("2027-03-01", 9, 11)]
        self.assertEqual([str(s) for s in sorted(slots)],
                         ["2027-03-01 09:00-11:00", "2027-03-01 14:00-15:00", "2027-03-02 08:00-09:00"])


class BookingTest(unittest.TestCase):
    def test_round_trip_through_dict(self):
        b = Booking("LAB-A", "ada", TimeSlot("2027-03-01", 10, 12), "project", booking_id=7)
        again = Booking.from_dict(b.to_dict())
        self.assertEqual(again.to_dict(), b.to_dict())

    def test_validation(self):
        slot = TimeSlot("2027-03-01", 10, 12)
        with self.assertRaises(ValueError):
            Booking("LAB-A", "   ", slot)
        with self.assertRaises(ValueError):
            Booking("LAB-A", "ada", slot, "x" * 201)
        with self.assertRaises(TypeError):
            Booking("LAB-A", "ada", (10, 12))

    def test_clash_needs_same_resource(self):
        s = TimeSlot("2027-03-01", 10, 12)
        self.assertTrue(Booking("LAB-A", "ada", s).clashes_with(Booking("LAB-A", "bo", TimeSlot("2027-03-01", 11, 12))))
        self.assertFalse(Booking("LAB-A", "ada", s).clashes_with(Booking("LAB-B", "bo", s)))


if __name__ == "__main__":
    unittest.main()
