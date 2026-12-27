# WSU-COS 210: Full-Stack Web Development Laboratory (course files)

Faculty of Computing, Wellspring University · Version 1.0 (December 2026)

These are the files you need for the WSU-COS 210 practicals. Use them with the Practical Manual. Across the
semester you build **LabBook**, a booking system for the faculty's laboratories, in Python with Flask and SQLite.

## Getting the files

Download them as a ZIP (green **Code** button, then **Download ZIP**) or, once you have Git installed:

```bash
git clone https://github.com/Wellspring-University/wsu-cos210-course-files cos210
```

## What is here

| Folder | Contents |
|---|---|
| `week1/` | Week 1 orientation: `check_setup.py`, `hello.py` and its tests. |
| `p01/` to `p12/` | The LabBook project as it should be at the **start** of each practical: everything from earlier practicals finished, and this practical's work marked `TODO`. Each folder has a README listing its TODOs. |

Start your own project from `p01/` in Week 2 and keep working in it. Each week, copy only the new files from the next
folder. If you fall behind, copy the whole next folder and carry on from there: no one is blocked by last week.

## Before Practical 1

Follow the manual's Preliminary section, then from `week1/`:

```bash
python check_setup.py         # must end with ALL CHECKS PASSED
python -m unittest -v
```

From Practical 6 each project folder has a pinned `requirements.txt` (`pip install -r requirements.txt` in your virtual environment).

## Rules

- All data in these files is synthetic. Never load real personal data into a practice database.
- Never commit a password, `SECRET_KEY`, `instance/` or a `.db` file (the `.gitignore` already excludes them).

## Copyright

Copyright © 2026 A. S. Olayinka. All rights reserved. Registered WSU-COS 210 students may use these files for their course work. See `NOTICE.txt`.
