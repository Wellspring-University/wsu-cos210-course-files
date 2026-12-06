# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/forms.py: server-side validation of the booking form (Practical 7)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""Never trust the browser: the HTML form limits what a user can type, but anyone can send any request.
validate_booking() checks every field again on the server and says what is wrong with each one."""
import secrets
from datetime import date

from flask import abort, session

from ..models import CLOSE_HOUR, OPEN_HOUR


def _int(text):
    try:
        return int(str(text).strip())
    except ValueError:
        return None


def validate_booking(form, resource_ids, today):
    """Return (clean, errors). `clean` holds converted values; `errors` maps a field name to a message."""
    errors = {}
    clean = {}
    rid = (form.get("resource_id") or "").strip()
    if rid not in resource_ids:
        errors["resource_id"] = "Choose a resource from the list."
    clean["resource_id"] = rid

    try:
        day = date.fromisoformat((form.get("day") or "").strip())
    except ValueError:
        day = None
        errors["day"] = "Enter the date as YYYY-MM-DD."
    if day is not None and day < today:
        errors["day"] = "The date is in the past."
    clean["day"] = day

    start, end = _int(form.get("start", "")), _int(form.get("end", ""))
    if start is None or not OPEN_HOUR <= start < CLOSE_HOUR:
        errors["start"] = f"Start must be a whole hour from {OPEN_HOUR} to {CLOSE_HOUR - 1}."
    if end is None or not OPEN_HOUR < end <= CLOSE_HOUR:
        errors["end"] = f"End must be a whole hour from {OPEN_HOUR + 1} to {CLOSE_HOUR}."
    elif start is not None and end <= start:
        errors["end"] = "End must be after start."
    clean["start"], clean["end"] = start, end

    purpose = (form.get("purpose") or "").strip()
    if len(purpose) > 200:
        errors["purpose"] = "Keep the purpose to 200 characters or fewer."
    clean["purpose"] = purpose
    return clean, errors


def csrf_token():
    """A random token stored in the session and sent with every form; available in templates as csrf_token()."""
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


def check_csrf(form):
    """Reject a POST whose token does not match the session's: it did not come from our own form."""
    sent = form.get("csrf_token", "")
    if not sent or not secrets.compare_digest(sent, session.get("csrf_token", "")):
        abort(400, description="The form has expired or did not come from this site. Reload the page and try again.")
