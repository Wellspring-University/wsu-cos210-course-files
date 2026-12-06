# WSU-COS 210 LabBook | Practical 12: many people book the same slot at the same moment
# Run from the project folder:  python -m tools.race [--threads 20] [--think 0.02] [--memory]
import argparse
import os
import tempfile
import threading
import time

from labbook.errors import ConflictError
from labbook.models import TimeSlot
from labbook.repository import SqliteStore, connect, init_db
from labbook.resources import KINDS
from labbook.service import BookingService, MemoryStore


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--threads", type=int, default=20)
    ap.add_argument("--think", type=float, default=0.02, help="seconds between the check and the insert")
    ap.add_argument("--memory", action="store_true", help="use one shared MemoryStore instead of SQLite")
    args = ap.parse_args()

    path = os.path.join(tempfile.mkdtemp(), "race.db")
    shared = MemoryStore()
    shared.add_resource(KINDS["room"]("LAB-A", "Lab A", 40))
    if not args.memory:
        conn = connect(path)
        init_db(conn)
        SqliteStore(conn).add_resource(KINDS["room"]("LAB-A", "Lab A", 40))
        conn.close()

    results, barrier = [], threading.Barrier(args.threads)

    def worker(i):
        service = BookingService(shared if args.memory else SqliteStore(connect(path)))
        service.think_time = args.think
        barrier.wait()                                  # everyone starts together
        try:
            service.book(f"user{i:02d}", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12))
            results.append("ok")
        except ConflictError:
            results.append("conflict")

    t0 = time.perf_counter()
    threads = [threading.Thread(target=worker, args=(i,)) for i in range(args.threads)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    ms = (time.perf_counter() - t0) * 1000
    if args.memory:
        stored = len(shared.bookings_for("LAB-A"))
    else:
        c = connect(path)
        stored = c.execute("SELECT COUNT(*) FROM booking").fetchone()[0]
        c.close()
    print(f"store: {'MemoryStore' if args.memory else 'SQLite'}   threads: {args.threads}   think time: {args.think * 1000:.0f} ms")
    print(f"booked: {results.count('ok')}   refused (conflict): {results.count('conflict')}   rows stored for 10:00-12:00: {stored}")
    print(f"time: {ms:.0f} ms   " + ("CORRECT: exactly one booking" if stored == 1 else f"WRONG: {stored} bookings for one slot (double booking)"))


if __name__ == "__main__":
    main()
