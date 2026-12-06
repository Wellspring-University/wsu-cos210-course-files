# WSU-COS 210 LabBook | tests for Practical 10, Computer Science track: the aggregate dashboard
import unittest
from datetime import date

from labbook.synthetic import generate
from labbook.web import get_db, get_service
from labbook.web.dashboard import bars, usage_by_hour, usage_by_resource
from tests.helpers import AppMixin


class DashboardTest(AppMixin, unittest.TestCase):
    def fill(self):
        with self.app.app_context():
            return generate(get_service(), date(2027, 1, 18), weeks=6, per_day=14, seed=210)

    def test_synthetic_data_is_repeatable(self):
        made, refused = self.fill()
        self.assertEqual(made + refused, 30 * 14)
        with self.app.app_context():
            n = get_db().execute("SELECT COUNT(*) FROM booking").fetchone()[0]
        self.assertEqual(n, made)

    def test_usage_by_resource_includes_unused_resources(self):
        with self.app.app_context():
            from labbook.models import TimeSlot
            get_service().book("ada", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12))
            rows = usage_by_resource(get_db())
        self.assertEqual(len(rows), 10)
        self.assertEqual(rows[0][:4], ("LAB-A", "Computing Lab A", 1, 2))
        self.assertEqual(rows[0][4], 20.0)               # 2 of 10 open hours on the one day
        self.assertEqual(rows[-1][2:4], (0, 0))

    def test_usage_by_hour_counts_bookings_in_progress(self):
        with self.app.app_context():
            from labbook.models import TimeSlot
            get_service().book("ada", "student", "LAB-A", TimeSlot("2027-03-01", 10, 12))
            get_service().book("ada", "student", "UNO-01", TimeSlot("2027-03-01", 11, 12))
            counts = usage_by_hour(get_db())
        self.assertEqual([counts[h] for h in (9, 10, 11, 12)], [0, 1, 2, 0])

    def test_totals_agree(self):
        self.fill()
        with self.app.app_context():
            db = get_db()
            hours = db.execute('SELECT SUM("end" - start) FROM booking').fetchone()[0]
            self.assertEqual(sum(r[3] for r in usage_by_resource(db)), hours)
            self.assertEqual(sum(usage_by_hour(db).values()), hours)

    def test_bars(self):
        c = bars({"a": 1, "b": 4}, width=200, height=100)
        self.assertEqual([b["h"] for b in c["bars"]], [15.0, 60.0])

    def test_staff_only(self):
        self.assertEqual(self.client.get("/dashboard/").status_code, 302)
        self.login("ada")
        self.assertEqual(self.client.get("/dashboard/").status_code, 403)

    def test_page(self):
        self.fill()
        self.login("tutor")
        html = self.client.get("/dashboard/").get_data(as_text=True)
        self.assertIn("<svg", html)
        self.assertIn("Busiest resources", html)
        self.assertNotIn("student0", html, "the dashboard must not show who booked")


if __name__ == "__main__":
    unittest.main()
