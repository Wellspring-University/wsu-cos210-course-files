# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/campaign.py: the Open Lab Week landing page and its ethical metrics (Practical 11, CS track)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""Measure the campaign without tracking people: count page views per day and per source (from ?utm_source=),
store sign-ups only with consent, report only totals, hide any count below MIN_CELL, and delete the
sign-ups when they are no longer needed."""
import re
import sqlite3
from datetime import timedelta

import click
from flask import Blueprint, redirect, render_template, request, url_for

from . import get_db
from .auth import staff_required
from .forms import check_csrf
from .pages import today

bp = Blueprint("campaign", __name__, url_prefix="/open-lab-week")
SOURCES = ("poster", "whatsapp", "email", "instagram", "direct")
PROGRAMMES = ("Computer Science", "Software Engineering", "Cybersecurity", "Information Technology", "Data Science", "Other")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
MIN_CELL = 5          # never show a count smaller than this: small numbers can identify people
RETENTION_DAYS = 30   # sign-ups are deleted this many days after the event


def clean_source(text):
    text = (text or "").strip().lower()
    return text if text in SOURCES else ("direct" if not text else "other")


def suppress(n):
    """Small-cell suppression: show the count only if it is 0 or at least MIN_CELL."""
    return n   # TODO (P11 track A): return f"<{MIN_CELL}" for counts from 1 to MIN_CELL - 1


def metrics(db):
    """Rows of (source, views, sign-ups, conversion %) and the totals, already suppressed."""
    views = dict(db.execute("SELECT source, COUNT(*) FROM campaign_view GROUP BY source").fetchall())
    signs = dict(db.execute("SELECT source, COUNT(*) FROM campaign_signup GROUP BY source").fetchall())
    rows = []
    for s in SOURCES + ("other",):
        v, n = views.get(s, 0), signs.get(s, 0)
        rate = "-"   # TODO (P11 track A): sign-ups / views as a percentage, but only if both counts are at least MIN_CELL
        rows.append((s, suppress(v), suppress(n), rate))
    tv, tn = sum(views.values()), sum(signs.values())
    total = ("all sources", suppress(tv), suppress(tn), f"{100 * tn / tv:.1f}%" if tv >= MIN_CELL and tn >= MIN_CELL else "-")
    return rows, total


@bp.route("/", methods=["GET", "POST"])
def landing():
    db = get_db()
    errors, form = {}, {}
    if request.method == "GET":
        source = clean_source(request.args.get("utm_source"))
        with db:
            db.execute("INSERT INTO campaign_view (day, source) VALUES (?, ?)", (today().isoformat(), source))
        return render_template("campaign.html", source=source, form={}, errors={}, programmes=PROGRAMMES)

    check_csrf(request.form)
    form = request.form
    name, email = form.get("name", "").strip(), form.get("email", "").strip().lower()
    if not 2 <= len(name) <= 80:
        errors["name"] = "Enter your name (2 to 80 characters)."
    if not EMAIL.match(email):
        errors["email"] = "Enter a valid e-mail address."
    if form.get("programme") not in PROGRAMMES:
        errors["programme"] = "Choose your programme."
    # TODO (P11 track A): the consent box must be ticked (its value is "yes"): otherwise errors["consent"].
    if not errors:
        try:
            with db:
                db.execute("INSERT INTO campaign_signup (name, email, programme, source, consent, day) VALUES (?, ?, ?, ?, 1, ?)",
                           (name, email, form["programme"], clean_source(form.get("source")), today().isoformat()))
        except sqlite3.IntegrityError:
            errors["email"] = "This e-mail address is already signed up."
    if errors:
        return render_template("campaign.html", source=form.get("source", "direct"), form=form, errors=errors, programmes=PROGRAMMES), 422
    return redirect(url_for("campaign.thanks"))


@bp.route("/thanks")
def thanks():
    return render_template("campaign_thanks.html")


@bp.route("/metrics")
@staff_required
def metrics_page():
    rows, total = metrics(get_db())
    return render_template("campaign_metrics.html", rows=rows, total=total, min_cell=MIN_CELL, retention=RETENTION_DAYS)


@click.command("purge-signups")
@click.argument("event_end")
def purge_command(event_end):
    """Delete sign-ups once RETENTION_DAYS have passed since EVENT_END (YYYY-MM-DD)."""
    from datetime import date
    cutoff = date.fromisoformat(event_end) + timedelta(days=RETENTION_DAYS)
    if today() < cutoff:
        click.echo(f"Nothing deleted: sign-ups are kept until {cutoff}.")
        return
    db = get_db()
    with db:
        n = db.execute("DELETE FROM campaign_signup").rowcount
    click.echo(f"Deleted {n} sign-ups (event ended {event_end}, kept {RETENTION_DAYS} days).")
