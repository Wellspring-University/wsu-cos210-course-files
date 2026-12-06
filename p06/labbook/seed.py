# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  seed.py: load the faculty's resources from a CSV file (Practical 5)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
import csv

from .resources import resource_from_row


def load_resources(store, path):
    """Add every row of the CSV file to the store. Returns the number added."""
    n = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row = {k: (v if v != "" else None) for k, v in row.items()}
            row["needs_training"] = int(row["needs_training"] or 0)
            store.add_resource(resource_from_row(row))
            n += 1
    return n
