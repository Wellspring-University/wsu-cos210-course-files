# WSU-COS 210 LabBook | Practical 10, SE/CYB/IT/DS track: tests of forms, validation and server error responses
# The Practical 10 starting point has three seeded bugs. Write the tests below so that each bug makes at least
# one test fail, then fix the code until they all pass.
import unittest

from tests.helpers import AppMixin

GOOD = {"resource_id": "LAB-A", "day": "2027-03-02", "start": "10", "end": "12", "purpose": "ok"}


class FormQualityTest(AppMixin, unittest.TestCase):
    def post_form(self, **changes):
        client = self.as_student()
        return client.post("/book", data={**GOOD, **changes, "csrf_token": self.csrf(client)})

    def test_hour_boundaries(self):
        for end, status in [("18", 302), ("19", 422), ("8", 422)]:
            with self.subTest(end=end):
                self.assertEqual(self.post_form(start="16" if end != "8" else "10", end=end).status_code, status)

    def test_long_purpose_is_a_validation_error_not_a_crash(self):
        r = self.post_form(purpose="x" * 201)
        self.assertEqual(r.status_code, 422)
        self.assertIn("200 characters", r.get_data(as_text=True))
        self.assertEqual(self.post_form(purpose="x" * 200).status_code, 302)

    def test_every_error_page_is_html_with_a_message(self):
        for url, code in [("/resources/NOPE", 404), ("/resources/LAB-A?day=x", 400)]:
            r = self.client.get(url)
            self.assertEqual((r.status_code, r.mimetype), (code, "text/html"))
            self.assertIn(f"Error {code}", r.get_data(as_text=True))

    def test_server_error_does_not_leak_details(self):
        @self.app.route("/boom")
        @self.app.route("/api/boom")
        def boom():
            raise RuntimeError("secret detail")
        for url in ("/boom", "/api/boom"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 500)
            self.assertNotIn("secret detail", r.get_data(as_text=True))


class ApiQualityTest(AppMixin, unittest.TestCase):
    def test_create_status_and_location(self):
        r = self.as_student().post("/api/bookings", json={**GOOD, "start": 10, "end": 12})
        self.assertEqual(r.status_code, 201)
        self.assertIn("Location", r.headers)

    def test_malformed_requests(self):
        client = self.as_student()
        for body in ("not json", "[1, 2]", "null", '{"resource_id": "LAB-A"}'):
            with self.subTest(body=body):
                r = client.post("/api/bookings", data=body, content_type="application/json")
                self.assertEqual(r.status_code, 422)
                self.assertEqual(r.get_json()["error"], "validation")


if __name__ == "__main__":
    unittest.main()
