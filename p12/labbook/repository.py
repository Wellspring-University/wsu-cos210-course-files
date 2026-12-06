# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  repository.py: SqliteStore keeps resources and bookings in SQLite (Practical 5)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""SqliteStore has exactly the same methods as MemoryStore, so BookingService works with either.
Every value goes into SQL through a ? placeholder, never by building the SQL string."""
import os
import sqlite3
from datetime import date
from contextlib import contextmanager

from .models import Booking, TimeSlot
from .resources import resource_from_row

SCHEMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")


def connect(path):
    """Open the database with foreign keys on and rows that can be read by column name. If another connection
    is writing, wait up to 10 seconds instead of failing at once."""
    conn = sqlite3.connect(path, timeout=10, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    with open(SCHEMA, encoding="utf-8") as f:
        conn.executescript(f.read())


def _booking(row):
    return Booking(row["resource_id"], row["user"], TimeSlot(row["day"], row["start"], row["end"]), row["purpose"], row["id"])


class SqliteStore:
    def __init__(self, conn):
        self.conn = conn

    def add_resource(self, resource):
        row = resource.to_row()
        with self.conn:
            self.conn.execute("INSERT INTO resource (id, kind, name, capacity, needs_training, items) "
                              "VALUES (:id, :kind, :name, :capacity, :needs_training, :items)", row)

    def get_resource(self, resource_id):
        row = self.conn.execute("SELECT * FROM resource WHERE id = ?", (resource_id,)).fetchone()
        return resource_from_row(dict(row)) if row else None

    def list_resources(self):
        return [resource_from_row(dict(r)) for r in self.conn.execute("SELECT * FROM resource ORDER BY id")]

    def add_booking(self, booking):
        s = booking.slot
        with self.conn:
            cur = self.conn.execute('INSERT INTO booking (resource_id, user, day, start, "end", purpose) VALUES (?, ?, ?, ?, ?, ?)',
                                    (booking.resource_id, booking.user, s.day.isoformat(), s.start, s.end, booking.purpose))
        booking.id = cur.lastrowid
        return booking

    def get_booking(self, booking_id):
        row = self.conn.execute("SELECT * FROM booking WHERE id = ?", (booking_id,)).fetchone()
        return _booking(row) if row else None

    def remove_booking(self, booking_id):
        with self.conn:
            self.conn.execute("DELETE FROM booking WHERE id = ?", (booking_id,))

    def bookings_for(self, resource_id, day=None):
        if day is None:
            rows = self.conn.execute("SELECT * FROM booking WHERE resource_id = ? ORDER BY day, start", (resource_id,))
        else:
            if isinstance(day, date):
                day = day.isoformat()
            rows = self.conn.execute("SELECT * FROM booking WHERE resource_id = ? AND day = ? ORDER BY start", (resource_id, day))
        return [_booking(r) for r in rows]

    def all_bookings(self):
        return [_booking(r) for r in self.conn.execute("SELECT * FROM booking ORDER BY day, start, resource_id")]

    @contextmanager
    def transaction(self):
        # TODO (P12 Part B): execute "BEGIN IMMEDIATE", then yield; roll back if the block raised an exception
        # (and raise it again), otherwise commit. Look at MemoryStore.transaction for the shape.
        yield

    # Two ways to search by name. Only one of them is safe.
    def search_unsafe(self, text):
        sql = f"SELECT id, name FROM resource WHERE name LIKE '%{text}%' ORDER BY id"   # DO NOT DO THIS
        return [tuple(r) for r in self.conn.execute(sql)]

    def search(self, text):
        return [tuple(r) for r in self.conn.execute("SELECT id, name FROM resource WHERE name LIKE ? ORDER BY id", (f"%{text}%",))]
