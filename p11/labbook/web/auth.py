# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/auth.py: accounts, logging in and out, and who may do what (Practical 9)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""Passwords are stored only as salted hashes. The session cookie holds the username, signed with SECRET_KEY
so that the browser cannot change it."""
import functools
import re
import sqlite3

import click
from flask import (Blueprint, abort, flash, g, redirect, render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from . import get_db
from .forms import check_csrf

bp = Blueprint("auth", __name__, url_prefix="/auth")
USERNAME = re.compile(r"^[a-z0-9_.]{3,30}$")


def create_user(db, username, password, role="student", trained=False):
    if not USERNAME.match(username):
        raise ValueError("Username: 3 to 30 characters, lower-case letters, digits, '.' or '_'.")
    if len(password) < 10:
        raise ValueError("Password: at least 10 characters.")
    with db:
        db.execute("INSERT INTO user (username, password_hash, role, trained) VALUES (?, ?, ?, ?)",
                   (username, generate_password_hash(password), role, int(trained)))


def logged_in_user():
    """The logged-in user as a dictionary, or None. Looked up once per request."""
    if "user" not in g:
        g.user = None
        name = session.get("username")
        if name:
            row = get_db().execute("SELECT username, role, trained FROM user WHERE username = ?", (name,)).fetchone()
            if row:
                g.user = {"username": row["username"], "role": row["role"], "trained": bool(row["trained"])}
    return g.user


def login_required(view):
    """Decorator: send anyone who is not logged in to the login page, then back again afterwards."""
    @functools.wraps(view)
    def wrapped(*args, **kwargs):
        if logged_in_user() is None:
            return redirect(url_for("auth.login", next=request.full_path))
        return view(*args, **kwargs)
    return wrapped


def staff_required(view):
    @functools.wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if logged_in_user()["role"] != "staff":
            abort(403, description="This page is for staff only.")
        return view(*args, **kwargs)
    return wrapped


@bp.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        check_csrf(request.form)
        try:
            create_user(get_db(), request.form.get("username", "").strip(), request.form.get("password", ""))
        except ValueError as e:
            error = str(e)
        except sqlite3.IntegrityError:
            error = "That username is taken."
        else:
            flash("Account created. Please log in.")
            return redirect(url_for("auth.login"))
    return render_template("register.html", error=error), (422 if error else 200)


@bp.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        check_csrf(request.form)
        username = request.form.get("username", "").strip()
        row = get_db().execute("SELECT * FROM user WHERE username = ?", (username,)).fetchone()
        ok = row is not None and check_password_hash(row["password_hash"], request.form.get("password", ""))
        if not ok:
            error = "Wrong username or password."     # the same message for both mistakes: why?
        else:
            session.clear()                     # a new session after logging in (stops session fixation)
            session["username"] = row["username"]
            flash(f"Welcome, {row['username']}.")
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else url_for("pages.index"))
    return render_template("login.html", error=error), (401 if error else 200)


@bp.route("/logout", methods=["POST"])
def logout():
    check_csrf(request.form)
    session.clear()
    flash("You have logged out.")
    return redirect(url_for("pages.index"))


@bp.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
@login_required
def cancel(booking_id):
    from . import get_service
    from ..errors import LabBookError
    check_csrf(request.form)
    user = logged_in_user()
    try:
        b = get_service().store.get_booking(booking_id)
        get_service().cancel(booking_id, user["username"], user["role"])
    except LabBookError as e:
        abort(e.status, description=str(e))
    flash(f"Booking {booking_id} cancelled.")
    return redirect(url_for("pages.resource", rid=b.resource_id, day=b.slot.day.isoformat()))


@click.command("create-user")
@click.argument("username")
@click.option("--role", type=click.Choice(["student", "staff"]), default="student")
@click.option("--trained", is_flag=True, help="Has completed equipment training.")
@click.password_option()
def create_user_command(username, role, trained, password):
    """Create an account (staff accounts can only be made this way)."""
    create_user(get_db(), username, password, role, trained)
    click.echo(f"Created {role} {username}.")
