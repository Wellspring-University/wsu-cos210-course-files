# WSU-COS 210 LabBook | tests for Practical 12: many bookings at once
import os
import shutil
import tempfile
import threading
import unittest

from labbook.errors import ConflictError
from labbook.models import TimeSlot
from labbook.repository import SqliteStore, connect, init_db
from labbook.resources import KINDS
from labbook.service import BookingService, MemoryStore


def race(make_service, n=12, think=0.02):
    """n threads try to book the same slot at the same moment. Returns (successes, conflicts)."""
    results = []
    barrier = threading.Barrier(n)

    def worker(i):
        service = make_service()
        service.think_time = think
        barrier.wait()
        try:
            service.book(f"user{i:02d}", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12))
            results.append("ok")
        except ConflictError:
            results.append("conflict")

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results.count("ok"), results.count("conflict")


class ConcurrencyTest(unittest.TestCase):
    def test_memory_store_allows_exactly_one(self):
        store = MemoryStore()
        store.add_resource(KINDS["room"]("LAB-A", "Lab A", 40))
        self.assertEqual(race(lambda: BookingService(store)), (1, 11))

    def test_sqlite_store_allows_exactly_one(self):
        d = tempfile.mkdtemp()
        try:
            path = os.path.join(d, "race.db")
            conn = connect(path)
            init_db(conn)
            SqliteStore(conn).add_resource(KINDS["room"]("LAB-A", "Lab A", 40))
            conn.close()
            conns = []

            def make():
                c = connect(path)
                conns.append(c)
                return BookingService(SqliteStore(c))
            self.assertEqual(race(make), (1, 11))
            check = connect(path)
            self.assertEqual(check.execute("SELECT COUNT(*) FROM booking").fetchone()[0], 1)
            check.close()
            for c in conns:
                c.close()
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_failed_transaction_is_rolled_back(self):
        conn = connect(":memory:")
        init_db(conn)
        store = SqliteStore(conn)
        store.add_resource(KINDS["room"]("LAB-A", "Lab A", 40))
        with self.assertRaises(RuntimeError):
            with store.transaction():
                conn.execute("INSERT INTO booking (resource_id, user, day, start, \"end\") VALUES ('LAB-A', 'x', '2027-03-01', 9, 10)")
                raise RuntimeError("something failed half-way")
        self.assertEqual(conn.execute("SELECT COUNT(*) FROM booking").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
