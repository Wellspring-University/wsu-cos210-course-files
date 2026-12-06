# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  service.py: the booking rules, independent of storage and of the web (Practicals 3 and 4)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""BookingService applies the rules. It talks to a *store*: MemoryStore here, SqliteStore from Practical 5.
Both have the same methods, so the service does not know or care which one it has."""
import threading
import time
from contextlib import contextmanager

from .errors import ConflictError, NotFoundError, PermissionDenied, ValidationError
from .models import Booking, TimeSlot
from .algorithms import Waitlist


class MemoryStore:
    """Keeps everything in dictionaries. Fast and simple, but lost when the program stops."""

    def __init__(self):
        self.resources = {}
        self.bookings = {}
        self._lock = threading.Lock()

    def add_resource(self, resource):
        self.resources[resource.id] = resource

    def get_resource(self, resource_id):
        return self.resources.get(resource_id)

    def list_resources(self):
        return sorted(self.resources.values(), key=lambda r: r.id)

    def add_booking(self, booking):
        self.bookings[booking.id] = booking
        return booking

    def get_booking(self, booking_id):
        return self.bookings.get(booking_id)

    def remove_booking(self, booking_id):
        self.bookings.pop(booking_id, None)

    def bookings_for(self, resource_id, day=None):
        return sorted((b for b in self.bookings.values()
                       if b.resource_id == resource_id and (day is None or b.slot.day == day)), key=lambda b: b.slot)

    def all_bookings(self):
        return sorted(self.bookings.values(), key=lambda b: (b.slot, b.resource_id))

    @contextmanager
    def transaction(self):
        """Only one thread at a time may be inside this block (a lock works inside one process only)."""
        with self._lock:
            yield


class BookingService:
    def __init__(self, store=None):
        self.store = store if store is not None else MemoryStore()
        self.log = []                      # (user, resource_id, slot, outcome) for every attempt
        self.think_time = 0                # seconds to pause between the check and the insert (Practical 12)
        self.waitlist = Waitlist()

    def book(self, user, role, resource_id, slot, purpose="", trained=False):
        """Book `slot` of `resource_id` for `user`. Returns the Booking or raises a LabBookError."""
        outcome = "error"
        try:
            resource = self.store.get_resource(resource_id)
            if resource is None:
                raise NotFoundError(f"no resource {resource_id!r}")
            allowed = resource.can_book(role, trained) if resource.kind == "equipment" else resource.can_book(role)
            if not allowed:
                raise PermissionDenied(f"a {role} may not book {resource.name}")
            limit = resource.max_hours(role)
            if slot.hours > limit:
                raise ValidationError(f"{resource.name}: at most {limit} hours for a {role}", field="end")
            # TODO (P12 Part B): make the check and the insert one transaction: put these three lines inside
            # `with self.store.transaction():` (and write SqliteStore.transaction in repository.py).
            self._check_free(resource, slot)
            time.sleep(self.think_time)                    # a slow server: makes the race easy to see
            booking = self.store.add_booking(Booking(resource_id, user, slot, purpose))
            outcome = "ok"
            return booking
        except Exception as e:
            outcome = type(e).__name__
            raise
        finally:
            self.log.append((user, resource_id, str(slot), outcome))

    def _check_free(self, resource, slot):
        for other in self.store.bookings_for(resource.id, slot.day):
            if other.slot.overlaps(slot):
                raise ConflictError(f"{resource.name} is already booked {other.slot}", existing=other)

    def book_many(self, user, role, requests):
        """Book several (resource_id, slot) pairs: all of them or none (if one fails, undo the others)."""
        done = []
        try:
            for resource_id, slot in requests:
                done.append(self.book(user, role, resource_id, slot))
        except Exception:
            for b in done:
                self.store.remove_booking(b.id)
            raise
        return done

    def cancel(self, booking_id, user, role):
        booking = self.store.get_booking(booking_id)
        if booking is None:
            raise NotFoundError(f"no booking #{booking_id}")
        if booking.user != user and role != "staff":
            raise PermissionDenied("only the person who booked, or staff, may cancel")
        self.store.remove_booking(booking_id)
        return self._promote(booking.resource_id, booking.slot.day)

    def schedule(self, resource_id, day):
        if self.store.get_resource(resource_id) is None:
            raise NotFoundError(f"no resource {resource_id!r}")
        if isinstance(day, str):
            day = TimeSlot(day, 8, 9).day
        return self.store.bookings_for(resource_id, day)

    def join_waitlist(self, user, role, resource_id, slot):
        """Queue a request for a slot that is taken. Returns the position in the queue (1 = next)."""
        if self.store.get_resource(resource_id) is None:
            raise NotFoundError(f"no resource {resource_id!r}")
        return self.waitlist.join((resource_id, slot.day), (user, role, slot))

    def _promote(self, resource_id, day):
        """After a cancellation, book every waiting request that now fits, oldest first. Returns the new bookings."""
        key = (resource_id, day)
        made = []
        for request in self.waitlist.waiting(key):
            user, role, slot = request
            try:
                made.append(self.book(user, role, resource_id, slot))
            except ConflictError:
                continue                       # still taken: it keeps its place in the queue
            self.waitlist.remove(key, request)
        return made
