# WSU-COS 210 LabBook | tests for Practical 8: the JSON API, status codes and error handling
import unittest

from tests.helpers import AppMixin

GOOD = {"resource_id": "LAB-A", "day": "2027-03-02", "start": 10, "end": 12, "purpose": "API test"}


class ApiTest(AppMixin, unittest.TestCase):
    def post(self, body, **kw):
        return self.as_student().post("/api/bookings", json=body, **kw)

    def test_list_resources(self):
        r = self.client.get("/api/resources")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.mimetype, "application/json")
        data = r.get_json()
        self.assertEqual(len(data), 10)
        self.assertEqual(data[0], {"id": "ESP-01", "kind": "kit", "name": "ESP32 Kit 01", "description": "ESP32 Kit 01 (kit), 4 items"})

    def test_create_returns_201_and_location(self):
        r = self.post(GOOD)
        self.assertEqual(r.status_code, 201)
        body = r.get_json()
        self.assertEqual(r.headers["Location"], f"/api/bookings/{body['id']}")
        self.assertEqual((body["user"], body["start"], body["end"]), (self.me, 10, 12))
        self.assertEqual(self.client.get(r.headers["Location"]).get_json(), body)

    def test_missing_fields_422(self):
        r = self.post({"resource_id": "LAB-A", "start": 10})
        self.assertEqual(r.status_code, 422)
        self.assertEqual(r.get_json()["error"], "validation")
        self.assertIn("day, end", r.get_json()["message"])

    def test_wrong_types_and_values_422(self):
        for change in ({"start": "10"}, {"day": "next week"}, {"start": 12, "end": 11}):
            with self.subTest(**change):
                self.assertEqual(self.post({**GOOD, **change}).status_code, 422)

    def test_not_json_422(self):
        r = self.as_student().post("/api/bookings", data="resource_id=LAB-A", content_type="text/plain")
        self.assertEqual(r.status_code, 422)

    def test_conflict_409_names_the_existing_booking(self):
        first = self.post(GOOD).get_json()
        r = self.post({**GOOD, "start": 11, "end": 12})
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.get_json()["error"], "conflict")
        self.assertEqual(r.get_json()["existing"]["id"], first["id"])

    def test_unknown_resource_404(self):
        r = self.post({**GOOD, "resource_id": "NOPE"})
        self.assertEqual((r.status_code, r.get_json()["error"]), (404, "notfound"))
        self.assertEqual(self.client.get("/api/resources/NOPE/bookings").status_code, 404)

    def test_permission_403(self):
        r = self.post({**GOOD, "resource_id": "SCOPE-1", "start": 10, "end": 11})
        self.assertEqual((r.status_code, r.get_json()["error"]), (403, "permissiondenied"))

    def test_delete_then_gone(self):
        body = self.post(GOOD).get_json()
        self.assertEqual(self.client.delete(f"/api/bookings/{body['id']}").status_code, 204)
        self.assertEqual(self.client.get(f"/api/bookings/{body['id']}").status_code, 404)

    def test_bookings_of_a_resource(self):
        self.post(GOOD)
        self.post({**GOOD, "day": "2027-03-03"})
        self.assertEqual(len(self.client.get("/api/resources/LAB-A/bookings").get_json()), 2)
        self.assertEqual(len(self.client.get("/api/resources/LAB-A/bookings?day=2027-03-03").get_json()), 1)

    def test_http_errors_are_json_under_api(self):
        r = self.client.get("/api/nothing-here")
        self.assertEqual((r.status_code, r.mimetype), (404, "application/json"))
        r = self.client.put("/api/resources")
        self.assertEqual((r.status_code, r.get_json()["error"]), (405, "method_not_allowed"))

    def test_html_errors_elsewhere(self):
        r = self.client.get("/resources/NOPE")
        self.assertEqual((r.status_code, r.mimetype), (404, "text/html"))
        self.assertIn("There is no resource called NOPE.", r.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
