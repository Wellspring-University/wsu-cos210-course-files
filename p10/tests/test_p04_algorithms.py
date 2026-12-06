# WSU-COS 210 LabBook | tests for Practical 4: sorting, searching, a generator and a queue
import random
import unittest

from labbook.algorithms import Counter, Waitlist, free_slots, linear_search, lower_bound, merge_sort
from labbook.errors import ConflictError
from labbook.models import TimeSlot
from tests.test_p03_service import make_service, slot


class SortSearchTest(unittest.TestCase):
    def test_merge_sort_matches_sorted(self):
        rng = random.Random(4)
        for n in (0, 1, 2, 7, 100):
            data = [rng.randint(0, 50) for _ in range(n)]
            with self.subTest(n=n):
                self.assertEqual(merge_sort(data), sorted(data))

    def test_merge_sort_is_stable_and_uses_key(self):
        items = [("b", 2), ("a", 1), ("c", 2), ("d", 1)]
        self.assertEqual(merge_sort(items, key=lambda x: x[1]), [("a", 1), ("d", 1), ("b", 2), ("c", 2)])

    def test_merge_sort_comparisons(self):
        c = Counter()
        merge_sort(list(range(1024, 0, -1)), counter=c)
        self.assertLessEqual(c.n, 1024 * 10)       # n log2 n

    def test_lower_bound(self):
        data = [1, 3, 3, 5, 9]
        self.assertEqual([lower_bound(data, t) for t in (0, 1, 3, 4, 9, 10)], [0, 0, 1, 3, 4, 5])
        self.assertEqual([lower_bound(data, t) for t in (0, 3, 10)], [linear_search(data, t) for t in (0, 3, 10)])

    def test_binary_search_is_logarithmic(self):
        data = list(range(100000))
        c = Counter()
        self.assertEqual(lower_bound(data, 76543, counter=c), 76543)
        self.assertLessEqual(c.n, 17)


class GeneratorQueueTest(unittest.TestCase):
    def test_free_slots(self):
        s = make_service()
        s.book("ada", "student", "LAB-A", slot(10, 12))
        free = list(free_slots(s.schedule("LAB-A", "2027-03-01"), TimeSlot("2027-03-01", 8, 9).day))
        self.assertEqual([f.start for f in free], [8, 9, 12, 13, 14, 15, 16, 17])
        two = free_slots([], TimeSlot("2027-03-01", 8, 9).day, length=2)
        self.assertEqual(next(two), TimeSlot("2027-03-01", 8, 10))

    def test_waitlist_is_fifo(self):
        w = Waitlist()
        self.assertEqual([w.join("k", x) for x in "abc"], [1, 2, 3])
        w.remove("k", "a")
        self.assertEqual(w.waiting("k"), ["b", "c"])

    def test_cancel_promotes_waiting_requests_in_order(self):
        s = make_service()
        b = s.book("ada", "student", "LAB-A", slot(10, 12))
        for user, start, end in [("bo", 11, 13), ("cy", 11, 12), ("di", 10, 11)]:
            with self.assertRaises(ConflictError):
                s.book(user, "student", "LAB-A", slot(start, end))
            s.join_waitlist(user, "student", "LAB-A", slot(start, end))
        promoted = s.cancel(b.id, "ada", "student")
        self.assertEqual([p.user for p in promoted], ["bo", "di"])    # cy still clashes with bo
        self.assertEqual(len(s.waitlist), 1)

if __name__ == "__main__":
    unittest.main()
