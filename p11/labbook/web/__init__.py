# WSU-COS 210 Full-Stack Web Development Laboratory
# LabBook  |  web/__init__.py: the application factory (Practical 6, extended every week)
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
"""create_app() builds a new Flask application. Tests call it with their own settings (a temporary database),
so every test starts from a known state."""
import os

import click
from flask import Flask, current_app, g

from ..repository import SqliteStore, connect, init_db
from ..seed import load_resources
from ..service import BookingService

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="dev-only-change-me",          # replaced from instance/config.py in a release (Practical 11)
        DATABASE=os.path.join(app.instance_path, "labbook.db"),
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    if test_config is None:
        app.config.from_pyfile("config.py", silent=True)
    else:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)

    from . import pages
    app.register_blueprint(pages.bp)
    from . import api
    app.register_blueprint(api.bp)
    api.register_error_handlers(app)
    from . import auth
    app.register_blueprint(auth.bp)
    app.cli.add_command(auth.create_user_command)
    from . import dashboard
    app.register_blueprint(dashboard.bp)
    app.cli.add_command(dashboard.synthetic_command)
    from . import campaign
    app.register_blueprint(campaign.bp)
    app.cli.add_command(campaign.purge_command)
    return app


def get_db():
    """One connection per request, opened on first use and closed by close_db."""
    if "db" not in g:
        g.db = connect(current_app.config["DATABASE"])
    return g.db


def get_service():
    if "service" not in g:
        g.service = BookingService(SqliteStore(get_db()))
    return g.service


def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@click.command("init-db")
@click.option("--seed/--no-seed", default=True, help="Also load data/resources.csv.")
def init_db_command(seed):
    """Create the tables (and load the resources)."""
    db = get_db()
    init_db(db)
    if seed and not db.execute("SELECT 1 FROM resource LIMIT 1").fetchone():
        n = load_resources(SqliteStore(db), os.path.join(DATA, "resources.csv"))
        click.echo(f"Loaded {n} resources.")
    click.echo("Database ready: " + current_app.config["DATABASE"])
