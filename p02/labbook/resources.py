# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  resources.py: the things that can be booked (Practical 2)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""An abstract Resource and three concrete kinds. Code that books a resource only calls the methods of
Resource, so a new kind can be added without changing it (polymorphism)."""
from abc import ABC, abstractmethod

ROLES = ("student", "staff")


class Resource(ABC):
    """Anything in the faculty that can be booked by the hour."""

    kind = "resource"

    def __init__(self, resource_id, name):
        if not resource_id or not resource_id.replace("-", "").isalnum():
            raise ValueError(f"bad resource id {resource_id!r}")
        self.id = resource_id
        self.name = name

    @abstractmethod
    def max_hours(self, role):
        """The longest booking (in hours) that a user with this role may make."""

    def can_book(self, role):
        """By default any student or member of staff may book."""
        return role in ROLES

    def describe(self):
        return f"{self.name} ({self.kind})"

    def to_row(self):
        """The fields stored in the database; subclasses add their own."""
        return {"id": self.id, "kind": self.kind, "name": self.name, "capacity": None, "needs_training": 0, "items": None}

    def __repr__(self):
        return f"{type(self).__name__}({self.id!r}, {self.name!r})"


class Equipment(Resource):
    """A single instrument, such as an oscilloscope. Students need a training record to book it."""

    kind = "equipment"

    def __init__(self, resource_id, name, needs_training=False):
        super().__init__(resource_id, name)
        self.needs_training = bool(needs_training)

    def max_hours(self, role):
        return 3 if role == "student" else 8

    def can_book(self, role, trained=False):
        if self.needs_training and role == "student":
            return trained
        return super().can_book(role)

    def to_row(self):
        row = super().to_row()
        row["needs_training"] = int(self.needs_training)
        return row


# TODO (P2 Part B): write class Room(Resource) with a capacity (at least 1): max_hours 2 for students and
# 10 for staff; describe() adds ", <n> seats"; to_row() stores the capacity.
# TODO (P2 Part B): write class Kit(Resource) with a list of items: max_hours 4 for everyone;
# describe() adds ", <n> items"; to_row() stores the items joined with ';'.


KINDS = {"equipment": Equipment}
# TODO (P2 Part B): add your two classes to KINDS


def resource_from_row(row):
    """Factory: build the right subclass from a database row or a dictionary."""
    kind = row["kind"]
    if kind not in KINDS:
        raise ValueError(f"unknown resource kind {kind!r}")
    if kind == "equipment":
        return Equipment(row["id"], row["name"], bool(row.get("needs_training", 0)))
    if kind == "room":
        return KINDS["room"](row["id"], row["name"], int(row["capacity"]))
    return KINDS["kit"](row["id"], row["name"], (row.get("items") or "").split(";") if row.get("items") else [])
