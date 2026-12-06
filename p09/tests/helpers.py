# WSU-COS 210 LabBook | helpers for the web tests: a fresh application and database for every test
import os
import shutil
import tempfile

from labbook.web import create_app, get_db
from labbook.repository import init_db, SqliteStore
from labbook.seed import load_resources

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "resources.csv")
TODAY = "2027-03-01"          # a Monday; tests always run "on" this day


class AppMixin:
    """Use as the first base class of a unittest.TestCase: gives self.app and self.client."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create_app({"TESTING": True, "DATABASE": os.path.join(self.tmp, "test.db"),
                               "SECRET_KEY": "test", "TODAY": TODAY})
        with self.app.app_context():
            db = get_db()
            init_db(db)
            load_resources(SqliteStore(db), DATA)
        self.client = self.app.test_client()
        self.make_user("ada", "student")
        self.make_user("bob", "student")
        self.make_user("tutor", "staff", trained=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def csrf(self, client=None):
        """Put a known CSRF token in the session and return it, as the real form would."""
        with (client or self.client).session_transaction() as s:
            s["csrf_token"] = "test-token"
        return "test-token"

    def make_user(self, name, role, trained=False, password="correct-horse"):
        from labbook.web.auth import create_user
        with self.app.app_context():
            create_user(get_db(), name, password, role, trained)

    def login(self, name, password="correct-horse", client=None):
        client = client or self.client
        return client.post("/auth/login", data={"username": name, "password": password, "csrf_token": self.csrf(client)})

    def as_student(self):
        """A client that books as a student: the guest before Practical 9, the user 'ada' after it."""
        self.me = "guest"
        self.login("ada")
        self.me = "ada"
        return self.client
