# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  service.py: the booking rules, independent of storage and of the web (Practicals 3 and 4)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""BookingService applies the rules. It talks to a *store*: MemoryStore here, SqliteStore from Practical 5.
Both have the same methods, so the service does not know or care which one it has."""
from .errors import ConflictError, NotFoundError, PermissionDenied, ValidationError
from .models import Booking, TimeSlot


class MemoryStore:
    """Keeps everything in dictionaries. Fast and simple, but lost when the program stops."""

    def __init__(self):
        self.resources = {}
        self.bookings = {}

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


class BookingService:
    def __init__(self, store=None):
        self.store = store if store is not None else MemoryStore()
        self.log = []                      # (user, resource_id, slot, outcome) for every attempt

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
            self._check_free(resource, slot)
            booking = self.store.add_booking(Booking(resource_id, user, slot, purpose))
            outcome = "ok"
            return booking
        except Exception as e:
            outcome = type(e).__name__
            raise
        finally:
            self.log.append((user, resource_id, str(slot), outcome))

    def _check_free(self, resource, slot):
        # TODO (P3 Part A): raise ConflictError (with existing=the booking in the way) if any booking of
        # this resource on this day overlaps the slot.
        pass

    def book_many(self, user, role, requests):
        """Book several (resource_id, slot) pairs: all of them or none (if one fails, undo the others)."""
        done = []
        try:
            for resource_id, slot in requests:
                done.append(self.book(user, role, resource_id, slot))
        except Exception:
            # TODO (P3 Part B): undo the bookings already made before passing the error on
            raise
        return done

    def cancel(self, booking_id, user, role):
        booking = self.store.get_booking(booking_id)
        if booking is None:
            raise NotFoundError(f"no booking #{booking_id}")
        # TODO (P3 Part A): only the owner of the booking, or staff, may cancel: raise PermissionDenied otherwise.
        self.store.remove_booking(booking_id)

    def schedule(self, resource_id, day):
        if self.store.get_resource(resource_id) is None:
            raise NotFoundError(f"no resource {resource_id!r}")
        if isinstance(day, str):
            day = TimeSlot(day, 8, 9).day
        return self.store.bookings_for(resource_id, day)

