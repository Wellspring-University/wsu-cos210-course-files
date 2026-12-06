# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/api.py: a JSON API for other programs, and error handling (Practical 8)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""Every reply is JSON, including errors: {"error": "<kind>", "message": "<text>"} with the right status code."""
from datetime import date

from flask import Blueprint, abort, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from ..errors import LabBookError, ValidationError
from ..models import TimeSlot
from . import get_service
from .pages import current_user

bp = Blueprint("api", __name__, url_prefix="/api")


def _user():
    user = current_user()
    if user is None:
        abort(401, description="Log in first.")
    return user


def resource_json(r):
    return {"id": r.id, "kind": r.kind, "name": r.name, "description": r.describe()}


@bp.get("/resources")
def list_resources():
    return jsonify([resource_json(r) for r in get_service().store.list_resources()])


@bp.get("/resources/<rid>/bookings")
def resource_bookings(rid):
    day = request.args.get("day")
    if day is not None:
        try:
            day = date.fromisoformat(day)
        except ValueError:
            raise ValidationError("day must be YYYY-MM-DD", field="day")
    bookings = get_service().schedule(rid, day) if day else _all_for(rid)
    return jsonify([b.to_dict() for b in bookings])


def _all_for(rid):
    service = get_service()
    service.schedule(rid, date(2000, 1, 1))          # raises NotFoundError for an unknown resource
    return service.store.bookings_for(rid)


@bp.post("/bookings")
def create_booking():
    """Body: {"resource_id": "LAB-A", "day": "2027-03-01", "start": 10, "end": 12, "purpose": "..."}"""
    user = _user()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValidationError("the body must be a JSON object")
    missing = [k for k in ("resource_id", "day", "start", "end") if k not in data]
    if missing:
        raise ValidationError("missing field(s): " + ", ".join(missing), field=missing[0])
    if not (isinstance(data["start"], int) and isinstance(data["end"], int)):
        raise ValidationError("start and end must be whole numbers", field="start")
    try:
        slot = TimeSlot(data["day"], data["start"], data["end"])
    except (ValueError, TypeError) as e:
        raise ValidationError(str(e), field="day")
    booking = get_service().book(user["username"], user["role"], data["resource_id"], slot,
                                 str(data.get("purpose", ""))[:200], user["trained"])
    return jsonify(booking.to_dict()), 201, {"Location": f"/api/bookings/{booking.id}"}


@bp.get("/bookings/<int:booking_id>")
def get_booking(booking_id):
    from ..errors import NotFoundError
    b = get_service().store.get_booking(booking_id)
    if b is None:
        raise NotFoundError(f"no booking #{booking_id}")
    return jsonify(b.to_dict())


@bp.delete("/bookings/<int:booking_id>")
def delete_booking(booking_id):
    user = _user()
    get_service().cancel(booking_id, user["username"], user["role"])
    return "", 204


def register_error_handlers(app):
    """Turn exceptions into replies. Under /api the reply is JSON; elsewhere it is an HTML page."""

    def wants_json():
        return request.path.startswith("/api/")

    @app.errorhandler(LabBookError)
    def labbook_error(e):
        kind = type(e).__name__.replace("Error", "").lower() or "error"
        body = {"error": kind, "message": str(e)}
        if getattr(e, "field", None):
            body["field"] = e.field
        if getattr(e, "existing", None) is not None:
            body["existing"] = e.existing.to_dict()
        if wants_json():
            return jsonify(body), e.status
        return render_template("error.html", code=e.status, message=str(e)), e.status

    @app.errorhandler(HTTPException)
    def http_error(e):
        if wants_json():
            return jsonify({"error": e.name.lower().replace(" ", "_"), "message": e.description}), e.code
        return render_template("error.html", code=e.code, message=e.description), e.code

    @app.errorhandler(Exception)
    def server_error(e):
        app.logger.exception("unhandled error")              # the details go to the server log only
        message = f"Something went wrong on the server: {e!r}"
        if wants_json():
            return jsonify({"error": "internal_server_error", "message": message}), 500
        return render_template("error.html", code=500, message=message), 500
