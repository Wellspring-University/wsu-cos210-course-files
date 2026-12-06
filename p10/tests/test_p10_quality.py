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
        # TODO (P10 track B): post the form with end = 18 (allowed), 19 and 8 (not allowed) and check the status codes.
        self.skipTest("TODO")

    def test_long_purpose_is_a_validation_error_not_a_crash(self):
        # TODO (P10 track B): 201 characters must give 422 with a message; exactly 200 must be accepted.
        self.skipTest("TODO")

    def test_every_error_page_is_html_with_a_message(self):
        # TODO (P10 track B): an unknown resource (404) and a bad day (400) give an HTML page that says "Error <code>".
        self.skipTest("TODO")

    def test_server_error_does_not_leak_details(self):
        # TODO (P10 track B): add a route that raises an exception (one under /api/ too); check each reply is 500
        # and does not show the exception's message.
        self.skipTest("TODO")


class ApiQualityTest(AppMixin, unittest.TestCase):
    def test_create_status_and_location(self):
        # TODO (P10 track B): a successful POST /api/bookings must answer 201 Created with a Location header.
        self.skipTest("TODO")

    def test_malformed_requests(self):
        # TODO (P10 track B): bodies that are not a JSON object, or lack fields, must give 422 with error "validation".
        self.skipTest("TODO")


if __name__ == "__main__":
    unittest.main()
