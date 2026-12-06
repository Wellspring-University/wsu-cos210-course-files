# WSU-COS 210 LabBook | Practical 11, SE/CYB/IT/DS track: a smoke test of a release over real HTTP
# Run from the project folder of a fresh clone:  python -m tools.smoke_test
# It starts the real server on a free port with a new temporary database, makes real requests, and prints
# PASS or FAIL for each check. Exit code 0 only if every check passes.
import json
import logging
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.request

from werkzeug.serving import make_server

from labbook import __version__
from labbook.repository import SqliteStore, init_db
from labbook.seed import load_resources
from labbook.web import create_app, get_db

CHECKS = []


def check(name):
    def deco(fn):
        CHECKS.append((name, fn))
        return fn
    return deco


def get(base, path, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.headers.get_content_type(), r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get_content_type(), e.read().decode()


@check("home page lists the resources")
def home(base):
    status, ctype, text = get(base, "/")
    return status == 200 and ctype == "text/html" and "Computing Lab A" in text


@check("stylesheet is served")
def css(base):
    return get(base, "/static/style.css")[0] == 200


@check("API lists 10 resources as JSON")
def api(base):
    status, ctype, text = get(base, "/api/resources")
    return status == 200 and ctype == "application/json" and len(json.loads(text)) == 10


@check("booking through the API needs a login (401)")
def needs_login(base):
    status, ctype, _ = get(base, "/api/bookings", "POST", {"resource_id": "LAB-A", "day": "2030-01-07", "start": 9, "end": 10})
    return status == 401 and ctype == "application/json"


@check("unknown page is a 404 HTML page")
def missing(base):
    status, ctype, text = get(base, "/no-such-page")
    return status == 404 and ctype == "text/html" and "Error 404" in text


def main():
    tmp = tempfile.mkdtemp()
    app = create_app({"DATABASE": os.path.join(tmp, "smoke.db"), "SECRET_KEY": "smoke-test"})
    with app.app_context():
        init_db(get_db())
        load_resources(SqliteStore(get_db()), os.path.join("data", "resources.csv"))
    logging.getLogger("werkzeug").setLevel(logging.ERROR)     # do not print a log line for every request
    server = make_server("127.0.0.1", 0, app)
    base = f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"LabBook {__version__} smoke test on {base}  (Python {sys.version.split()[0]})")
    failed = 0
    for name, fn in CHECKS:
        try:
            ok = fn(base)
        except Exception as e:                 # a crash is a failure, not the end of the run
            ok, name = False, f"{name} ({type(e).__name__}: {e})"
        failed += not ok
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    server.shutdown()
    print(f"{len(CHECKS) - failed} of {len(CHECKS)} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
