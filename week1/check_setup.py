# WSU-COS 210 Full-Stack Web Development Laboratory
# Week 1  |  check_setup.py: is this computer ready for the practicals?
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
# Run inside your activated virtual environment:  python week1/check_setup.py
import shutil
import sqlite3
import subprocess
import sys

ok = True


def report(name, good, hint=""):
    global ok
    ok &= bool(good)
    print(f"[{'OK' if good else '!!'}] {name}" + ("" if good else f"  ->  {hint}"))


report(f"Python {sys.version.split()[0]} (3.10 or newer)", sys.version_info >= (3, 10), "install Python 3.10+ from python.org")
report("running inside a virtual environment", sys.prefix != sys.base_prefix, "python -m venv .venv, then activate it")
try:
    import flask
    from importlib.metadata import version
    report(f"Flask {version('flask')}", int(version("flask").split(".")[0]) >= 3, "pip install -r requirements.txt")
except ImportError:
    report("Flask", False, "pip install flask")
report(f"SQLite {sqlite3.sqlite_version} (3.35 or newer)", tuple(map(int, sqlite3.sqlite_version.split("."))) >= (3, 35), "update Python")
git = shutil.which("git")
report("Git installed", git, "install Git from git-scm.com")
if git:
    name = subprocess.run([git, "config", "user.name"], capture_output=True, text=True).stdout.strip()
    report(f"Git user.name set ({name or 'missing'})", name, 'git config --global user.name "Your Name"')
browser = any(shutil.which(b) for b in ("firefox", "firefox.exe")) or sys.platform.startswith("win") or sys.platform == "darwin"
print(f"[--] Firefox: {'found' if browser else 'not found on PATH (fine if installed elsewhere)'}")
print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED: fix the lines marked !! and run again")
