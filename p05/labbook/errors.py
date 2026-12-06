# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  errors.py: one family of exceptions for the whole application (Practical 3)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""Every error the application expects is a LabBookError. Callers (the web layer in Practical 8) can catch
the base class and turn each subclass into the right HTTP status code."""


class LabBookError(Exception):
    """Base class. `status` is the HTTP status code the web layer will use."""
    status = 400


class ValidationError(LabBookError):
    """The request is badly formed (bad date, empty user, too many hours)."""
    status = 422

    def __init__(self, message, field=None):
        super().__init__(message)
        self.field = field


class NotFoundError(LabBookError):
    status = 404


class PermissionDenied(LabBookError):
    status = 403


class ConflictError(LabBookError):
    """The slot is already taken. `existing` is the booking that is in the way."""
    status = 409

    def __init__(self, message, existing=None):
        super().__init__(message)
        self.existing = existing
