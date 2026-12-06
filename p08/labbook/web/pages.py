# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/pages.py: the HTML pages (Practical 6; the booking form from Practical 7)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
from datetime import date

from flask import Blueprint, abort, current_app, render_template, request
from flask import flash, redirect, url_for

from ..errors import LabBookError
from ..models import TimeSlot
from .forms import check_csrf, csrf_token, validate_booking
from ..algorithms import free_slots
from ..errors import NotFoundError
from . import get_service

bp = Blueprint("pages", __name__)


def today():
    """The current date; tests fix it with the TODAY setting so that their results never change."""
    fixed = current_app.config.get("TODAY")
    return date.fromisoformat(fixed) if fixed else date.today()


def current_user():
    """The person using the site, as a dictionary with username, role and trained."""
    return {"username": "guest", "role": "student", "trained": False}   # until Practical 9 adds logging in


@bp.app_context_processor
def template_helpers():
    return {"current_user": current_user(), "csrf_token": csrf_token}


@bp.route("/")
def index():
    q = request.args.get("q", "").strip()
    service = get_service()
    resources = service.store.list_resources()
    if q:
        wanted = {rid for rid, _ in service.store.search(q)}
        resources = [r for r in resources if r.id in wanted]
    return render_template("index.html", resources=resources, q=q)


@bp.route("/resources/<rid>")
def resource(rid):
    day_text = request.args.get("day") or today().isoformat()
    try:
        day = date.fromisoformat(day_text)
    except ValueError:
        abort(400, description="The day must be YYYY-MM-DD.")
    service = get_service()
    try:
        bookings = service.schedule(rid, day)
    except NotFoundError:
        abort(404, description=f"There is no resource called {rid}.")
    res = service.store.get_resource(rid)
    return render_template("resource.html", resource=res, day=day, bookings=bookings, free=list(free_slots(bookings, day)))


@bp.route("/book", methods=["GET", "POST"])
def book():
    service = get_service()
    resources = service.store.list_resources()
    if request.method == "GET":
        form = {"resource_id": request.args.get("resource", ""), "day": request.args.get("day", today().isoformat()),
                "start": request.args.get("start", ""), "end": request.args.get("end", ""), "purpose": ""}
        return render_template("book.html", resources=resources, form=form, errors={})

    check_csrf(request.form)
    clean, errors = validate_booking(request.form, {r.id for r in resources}, today())
    if errors:
        return render_template("book.html", resources=resources, form=request.form, errors=errors), 422
    user = current_user()
    try:
        slot = TimeSlot(clean["day"], clean["start"], clean["end"])
        booking = service.book(user["username"], user["role"], clean["resource_id"], slot, clean["purpose"], user["trained"])
    except LabBookError as e:
        return render_template("book.html", resources=resources, form=request.form, errors={"form": str(e)}), e.status
    flash(f"Booked {booking.resource_id} on {booking.slot}. Your booking number is {booking.id}.")
    return redirect(url_for("pages.resource", rid=booking.resource_id, day=clean["day"].isoformat()))
