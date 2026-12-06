# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  synthetic.py: made-up but realistic booking records for testing the dashboard (Practical 10)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""Synthetic data lets you build and test a dashboard without using anyone's real records. The same seed
always gives the same records, so results can be checked."""
import random
from datetime import date, timedelta

from .errors import LabBookError
from .models import TimeSlot

# Busier in the late morning and early afternoon, quiet at 8:00 and after 16:00.
HOUR_WEIGHTS = {8: 1, 9: 4, 10: 7, 11: 8, 12: 5, 13: 6, 14: 8, 15: 6, 16: 3, 17: 1}
# Rooms and kits are popular; the 3D printer and the 4-channel scope less so.
KIND_WEIGHTS = {"room": 5, "kit": 4, "equipment": 2}


def generate(service, first_day, weeks=6, per_day=14, seed=210, users=40):
    """Try `per_day` random bookings on each weekday. Returns (made, refused)."""
    rng = random.Random(seed)
    resources = service.store.list_resources()
    weights = [KIND_WEIGHTS[r.kind] for r in resources]
    hours, hweights = list(HOUR_WEIGHTS), list(HOUR_WEIGHTS.values())
    made = refused = 0
    for d in range(weeks * 7):
        day = first_day + timedelta(days=d)
        if day.weekday() >= 5:
            continue
        for _ in range(per_day):
            res = rng.choices(resources, weights)[0]
            start = rng.choices(hours, hweights)[0]
            length = rng.choice([1, 1, 2, 2, 3])
            end = min(start + length, 18)
            role = "staff" if rng.random() < 0.15 else "student"
            user = f"{role}{rng.randint(1, users):02d}"
            try:
                service.book(user, role, res.id, TimeSlot(day, start, end), "synthetic", trained=True)
                made += 1
            except LabBookError:
                refused += 1
    return made, refused


def term_start(today):
    """The Monday six weeks before `today`'s week."""
    monday = today - timedelta(days=today.weekday())
    return monday - timedelta(weeks=6)


__all__ = ["generate", "term_start", "date"]
