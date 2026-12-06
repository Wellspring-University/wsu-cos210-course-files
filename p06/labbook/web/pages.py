# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/pages.py: the HTML pages (Practical 6; the booking form from Practical 7)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
from datetime import date

from flask import Blueprint, abort, current_app, render_template, request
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
    return {"current_user": current_user()}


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
    # TODO (P6 Part B): read ?day= (default today()), get the day's bookings with get_service().schedule(rid, day)
    # (abort(404) if it raises NotFoundError), work out the free slots with free_slots(bookings, day), and
    # render resource.html with resource, day, bookings and free.
    abort(501)
