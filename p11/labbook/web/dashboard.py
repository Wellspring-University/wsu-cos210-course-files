# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/dashboard.py: an aggregate dashboard for staff (Practical 10, Computer Science track)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""The database does the counting (GROUP BY); Python only shapes the numbers for the page. The dashboard shows
totals, never who booked what: aggregate data answers the question without exposing anyone."""
from datetime import date

import click
from flask import Blueprint, render_template, request

from ..models import CLOSE_HOUR, OPEN_HOUR
from ..synthetic import generate, term_start
from . import get_db, get_service
from .auth import staff_required
from .pages import today

bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


def date_range(db):
    row = db.execute("SELECT MIN(day), MAX(day), COUNT(DISTINCT day) FROM booking").fetchone()
    return row[0], row[1], row[2] or 0


def usage_by_resource(db):
    """[(resource_id, name, bookings, hours, utilisation %)], busiest first. Utilisation = booked hours out of
    the open hours on the days that have any bookings."""
    days = date_range(db)[2]
    open_hours = max(days, 1) * (CLOSE_HOUR - OPEN_HOUR)
    rows = db.execute("""
        SELECT r.id, r.name, COUNT(b.id) AS n, COALESCE(SUM(b."end" - b.start), 0) AS hours
        FROM resource r LEFT JOIN booking b ON b.resource_id = r.id
        GROUP BY r.id
        ORDER BY hours DESC, r.id""").fetchall()
    return [(r["id"], r["name"], r["n"], r["hours"], round(100 * r["hours"] / open_hours, 1)) for r in rows]


def usage_by_hour(db):
    """{hour: number of bookings that cover that hour}, for every opening hour."""
    counts = {h: 0 for h in range(OPEN_HOUR, CLOSE_HOUR)}
    for h in counts:
        counts[h] = db.execute('SELECT COUNT(*) FROM booking WHERE start <= ? AND "end" > ?', (h, h)).fetchone()[0]
    return counts


def usage_by_weekday(db):
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    out = {n: 0 for n in names[:5]}
    for row in db.execute("SELECT day, COUNT(*) AS n FROM booking GROUP BY day"):
        name = names[date.fromisoformat(row["day"]).weekday()]
        out[name] = out.get(name, 0) + row["n"]
    return out


def bars(values, width=520, height=180, color="#2E74B5"):
    """Turn {label: number} into rectangles for an inline SVG bar chart (no JavaScript, no CDN)."""
    labels = list(values)
    top = max(values.values()) or 1
    gap, bw = 6, (width - 40) / max(len(labels), 1) - 6
    out = []
    for i, k in enumerate(labels):
        h = (height - 40) * values[k] / top
        x = 30 + i * (bw + gap)
        out.append({"x": round(x, 1), "y": round(height - 20 - h, 1), "w": round(bw, 1), "h": round(h, 1),
                    "label": str(k), "value": values[k], "cx": round(x + bw / 2, 1), "color": color})
    return {"width": width, "height": height, "bars": out, "base": height - 20}


@bp.route("/")
@staff_required
def overview():
    db = get_db()
    first, last, days = date_range(db)
    total = db.execute('SELECT COUNT(*), COALESCE(SUM("end" - start), 0) FROM booking').fetchone()
    by_res = usage_by_resource(db)
    by_hour = usage_by_hour(db)
    by_day = usage_by_weekday(db)
    return render_template("dashboard.html", first=first, last=last, days=days, total=total[0], hours=total[1],
                           by_res=by_res, hour_chart=bars({f"{h}:00": n for h, n in by_hour.items()}),
                           day_chart=bars(by_day, width=300, color="#C55A11"), top=request.args.get("top", 5, type=int))


@click.command("synthetic")
@click.option("--weeks", default=6)
@click.option("--per-day", default=14)
@click.option("--seed", default=210)
def synthetic_command(weeks, per_day, seed):
    """Fill the database with made-up bookings for the six weeks before today."""
    made, refused = generate(get_service(), term_start(today()), weeks, per_day, seed)
    click.echo(f"Synthetic bookings: {made} made, {refused} refused by the booking rules.")
