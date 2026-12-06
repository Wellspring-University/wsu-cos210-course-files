# WSU-COS 210 LabBook | tests for Practical 9: accounts, sessions and permissions
import unittest

from labbook.web import get_db
from tests.helpers import AppMixin


class AuthTest(AppMixin, unittest.TestCase):
    def test_passwords_are_hashed(self):
        with self.app.app_context():
            stored = get_db().execute("SELECT password_hash FROM user WHERE username = 'ada'").fetchone()[0]
        self.assertNotIn("correct-horse", stored)
        self.assertTrue(stored.startswith(("scrypt:", "pbkdf2:")))

    def test_login_and_logout(self):
        r = self.login("ada")
        self.assertEqual(r.status_code, 302)
        self.assertIn("ada (student)", self.client.get("/").get_data(as_text=True))
        self.client.post("/auth/logout", data={"csrf_token": self.csrf()})
        self.assertIn("Log in", self.client.get("/").get_data(as_text=True))

    def test_wrong_password_and_unknown_user_look_the_same(self):
        a = self.login("ada", password="wrong-password")
        b = self.login("nobody", password="wrong-password")
        self.assertEqual((a.status_code, b.status_code), (401, 401))
        self.assertIn("Wrong username or password.", a.get_data(as_text=True))
        self.assertEqual(a.get_data(as_text=True), b.get_data(as_text=True))

    def test_register(self):
        r = self.client.post("/auth/register", data={"username": "cy", "password": "x", "csrf_token": self.csrf()})
        self.assertEqual(r.status_code, 422)
        r = self.client.post("/auth/register", data={"username": "cy.new", "password": "long-enough-pw", "csrf_token": self.csrf()})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.login("cy.new", "long-enough-pw").status_code, 302)
        r = self.client.post("/auth/register", data={"username": "ada", "password": "long-enough-pw", "csrf_token": self.csrf()})
        self.assertIn("taken", r.get_data(as_text=True))

    def test_booking_needs_login(self):
        r = self.client.get("/book")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].startswith("/auth/login?next="))
        self.assertEqual(self.client.post("/api/bookings", json={}).status_code, 401)

    def test_back_to_the_page_after_login(self):
        r = self.client.post("/auth/login?next=/book", data={"username": "ada", "password": "correct-horse", "csrf_token": self.csrf()})
        self.assertEqual(r.headers["Location"], "/book")
        r = self.client.post("/auth/login?next=https://evil.example", data={"username": "ada", "password": "correct-horse", "csrf_token": self.csrf()})
        self.assertEqual(r.headers["Location"], "/")

    def test_only_owner_or_staff_can_cancel(self):
        self.login("ada")
        bid = self.client.post("/api/bookings", json={"resource_id": "LAB-A", "day": "2027-03-02", "start": 10, "end": 11}).get_json()["id"]
        other = self.app.test_client()
        self.login("bob", client=other)
        self.assertEqual(other.post(f"/auth/bookings/{bid}/cancel", data={"csrf_token": self.csrf(other)}).status_code, 403)
        staff = self.app.test_client()
        self.login("tutor", client=staff)
        self.assertEqual(staff.post(f"/auth/bookings/{bid}/cancel", data={"csrf_token": self.csrf(staff)}).status_code, 302)

    def test_session_changes_at_login(self):
        self.csrf()
        self.login("ada")
        with self.client.session_transaction() as s:
            self.assertEqual(s.get("username"), "ada")
            self.assertNotIn("csrf_token", s, "the old session was cleared")

    def test_trained_staff_can_book_equipment(self):
        self.login("tutor")
        r = self.client.post("/api/bookings", json={"resource_id": "SCOPE-1", "day": "2027-03-02", "start": 9, "end": 15})
        self.assertEqual(r.status_code, 201)


if __name__ == "__main__":
    unittest.main()
