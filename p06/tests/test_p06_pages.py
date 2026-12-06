# WSU-COS 210 LabBook | tests for Practical 6: Flask routes and templates
import unittest

from tests.helpers import AppMixin


class PagesTest(AppMixin, unittest.TestCase):
    def test_index_lists_every_resource(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.mimetype, "text/html")
        html = r.get_data(as_text=True)
        for name in ("Computing Lab A", "Oscilloscope 1 (2-channel)", "Arduino Uno Kit 01"):
            self.assertIn(name, html)

    def test_search(self):
        html = self.client.get("/?q=kit").get_data(as_text=True)
        self.assertIn("3 result(s)", html)
        self.assertNotIn("Computing Lab A", html)

    def test_resource_page_shows_bookings_and_free_hours(self):
        with self.app.app_context():
            from labbook.models import TimeSlot
            from labbook.web import get_service
            get_service().book("ada", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12), "robotics club")
        html = self.client.get("/resources/LAB-A").get_data(as_text=True)
        self.assertIn("Monday 01 March 2027", html)
        self.assertIn("10:00-12:00", html)
        self.assertIn("robotics club", html)
        self.assertIn("09:00", html)          # a free hour
        self.assertNotIn(">11:00<", html)     # not free

    def test_other_day(self):
        html = self.client.get("/resources/LAB-A?day=2027-03-05").get_data(as_text=True)
        self.assertIn("Friday 05 March 2027", html)
        self.assertIn("No bookings yet.", html)

    def test_unknown_resource_is_404(self):
        self.assertEqual(self.client.get("/resources/NOPE").status_code, 404)

    def test_bad_day_is_400(self):
        self.assertEqual(self.client.get("/resources/LAB-A?day=tomorrow").status_code, 400)

    def test_output_is_escaped(self):
        with self.app.app_context():
            from labbook.models import TimeSlot
            from labbook.web import get_service
            get_service().book("ada", "student", "LAB-A", TimeSlot("2027-03-01", 10, 11), "<script>alert('x')</script>")
        html = self.client.get("/resources/LAB-A").get_data(as_text=True)
        self.assertNotIn("<script>alert", html)
        self.assertIn("&lt;script&gt;", html)

    def test_static_css(self):
        r = self.client.get("/static/style.css")
        self.assertEqual(r.status_code, 200)
        r.close()


if __name__ == "__main__":
    unittest.main()
