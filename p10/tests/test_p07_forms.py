# WSU-COS 210 LabBook | tests for Practical 7: the booking form and server-side validation
import unittest

from labbook.web.forms import validate_booking
from datetime import date
from tests.helpers import AppMixin

IDS = {"LAB-A", "UNO-01"}
TODAY = date(2027, 3, 1)


def form(**changes):
    f = {"resource_id": "LAB-A", "day": "2027-03-02", "start": "10", "end": "12", "purpose": "revision"}
    f.update(changes)
    return f


class ValidateTest(unittest.TestCase):
    def test_good_form(self):
        clean, errors = validate_booking(form(), IDS, TODAY)
        self.assertEqual(errors, {})
        self.assertEqual((clean["day"], clean["start"], clean["end"]), (date(2027, 3, 2), 10, 12))

    def test_each_rule(self):
        cases = [(dict(resource_id="NOPE"), "resource_id"), (dict(day="2/3/2027"), "day"), (dict(day="2027-02-28"), "day"),
                 (dict(start="7"), "start"), (dict(start="ten"), "start"), (dict(end="8"), "end"),
                 (dict(start="12", end="12"), "end"), (dict(end=""), "end")]
        for changes, field in cases:
            with self.subTest(**changes):
                _, errors = validate_booking(form(**changes), IDS, TODAY)
                self.assertIn(field, errors)

    def test_messages(self):
        _, errors = validate_booking(form(day="2027-02-28", start="12", end="11"), IDS, TODAY)
        self.assertEqual(errors["day"], "The date is in the past.")
        self.assertEqual(errors["end"], "End must be after start.")

    def test_boundaries_accepted(self):
        for s, e in [("8", "9"), ("17", "18")]:
            with self.subTest(start=s, end=e):
                self.assertEqual(validate_booking(form(start=s, end=e, resource_id="UNO-01"), IDS, TODAY)[1], {})


class FormPageTest(AppMixin, unittest.TestCase):
    def post(self, **changes):
        client = self.as_student()
        data = form(**changes)
        data["csrf_token"] = self.csrf(client)
        return client.post("/book", data=data)

    def test_get_prefills_from_query(self):
        html = self.as_student().get("/book?resource=LAB-A&day=2027-03-02&start=10&end=12").get_data(as_text=True)
        self.assertIn('value="LAB-A" selected', html)
        self.assertIn('value="2027-03-02"', html)

    def test_post_redirect_get(self):
        r = self.post()
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r.headers["Location"], "/resources/LAB-A?day=2027-03-02")
        html = self.client.get(r.headers["Location"]).get_data(as_text=True)
        self.assertIn("Your booking number is 1.", html)
        self.assertIn("10:00-12:00", html)

    def test_errors_shown_with_422(self):
        r = self.post(start="12", end="11")
        self.assertEqual(r.status_code, 422)
        self.assertIn("End must be after start.", r.get_data(as_text=True))
        self.assertIn('value="12"', r.get_data(as_text=True), "the user's input is kept")

    def test_conflict_shown_with_409(self):
        self.assertEqual(self.post().status_code, 302)
        r = self.post(start="11", end="12")
        self.assertEqual(r.status_code, 409)
        self.assertIn("already booked", r.get_data(as_text=True))

    def test_rule_from_the_service(self):
        r = self.post(start="9", end="12")              # 3 hours of a room: too long for a student
        self.assertEqual(r.status_code, 422)
        self.assertIn("at most 2 hours", r.get_data(as_text=True))

    def test_missing_csrf_token_is_400(self):
        client = self.as_student()
        self.assertEqual(client.post("/book", data=form()).status_code, 400)


if __name__ == "__main__":
    unittest.main()
