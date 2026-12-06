# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  models.py: the value objects of the booking domain (Practical 1)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""TimeSlot and Booking: small, immutable-by-convention classes that check their own data."""
from datetime import date

OPEN_HOUR = 8      # the laboratories open at 08:00
CLOSE_HOUR = 18    # and close at 18:00


class TimeSlot:
    """A block of whole hours on one day, for example 2027-03-01 from 10:00 to 12:00."""

    def __init__(self, day, start, end):
        if isinstance(day, str):
            day = date.fromisoformat(day)          # raises ValueError for a bad date
        if not isinstance(day, date):
            raise TypeError("day must be a date or an ISO string")
        if not (isinstance(start, int) and isinstance(end, int)):
            raise TypeError("start and end must be whole hours (int)")
        if not (OPEN_HOUR <= start < end <= CLOSE_HOUR):
            raise ValueError(f"slot must satisfy {OPEN_HOUR} <= start < end <= {CLOSE_HOUR}, got {start}-{end}")
        self._day, self._start, self._end = day, start, end

    # read-only properties: a slot cannot be changed after it is made
    @property
    def day(self):
        return self._day

    @property
    def start(self):
        return self._start

    @property
    def end(self):
        return self._end

    @property
    def hours(self):
        return self._end - self._start

    def overlaps(self, other):
        """True if the two slots share at least one hour. Slots that only touch (10-12 and 12-14) do not overlap."""
        return self.day == other.day and self.start < other.end and other.start < self.end

    def __eq__(self, other):
        if not isinstance(other, TimeSlot):
            return NotImplemented
        return (self.day, self.start, self.end) == (other.day, other.start, other.end)

    def __hash__(self):
        return hash((self.day, self.start, self.end))

    def __lt__(self, other):
        return (self.day, self.start, self.end) < (other.day, other.start, other.end)

    def __repr__(self):
        return f"TimeSlot('{self.day.isoformat()}', {self.start}, {self.end})"

    def __str__(self):
        return f"{self.day.isoformat()} {self.start:02d}:00-{self.end:02d}:00"


class Booking:
    """One user's booking of one resource for one time slot."""

    _next_id = 1

    def __init__(self, resource_id, user, slot, purpose="", booking_id=None):
        if not isinstance(slot, TimeSlot):
            raise TypeError("slot must be a TimeSlot")
        user = (user or "").strip()
        if not user:
            raise ValueError("user must not be empty")
        if len(purpose) > 200:
            raise ValueError("purpose must be at most 200 characters")
        if booking_id is None:
            booking_id = Booking._next_id
            Booking._next_id += 1
        self.id = booking_id
        self.resource_id = resource_id
        self.user = user
        self.slot = slot
        self.purpose = purpose

    def clashes_with(self, other):
        """Two bookings clash when they are for the same resource and their slots overlap."""
        return self.resource_id == other.resource_id and self.slot.overlaps(other.slot)

    def to_dict(self):
        return {"id": self.id, "resource_id": self.resource_id, "user": self.user, "day": self.slot.day.isoformat(),
                "start": self.slot.start, "end": self.slot.end, "purpose": self.purpose}

    @classmethod
    def from_dict(cls, d):
        return cls(d["resource_id"], d["user"], TimeSlot(d["day"], int(d["start"]), int(d["end"])), d.get("purpose", ""), d.get("id"))

    def __repr__(self):
        return f"Booking(#{self.id} {self.resource_id} by {self.user} at {self.slot})"
