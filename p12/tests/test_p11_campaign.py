# WSU-COS 210 LabBook | tests for Practical 11, Computer Science track: the campaign page and ethical metrics
import unittest

from labbook.web import get_db
from labbook.web.campaign import MIN_CELL, clean_source, metrics, suppress
from tests.helpers import AppMixin

PERSON = {"name": "Ada Obi", "email": "ada@example.edu", "programme": "Computer Science", "consent": "yes", "source": "poster"}


class CampaignTest(AppMixin, unittest.TestCase):
    def sign(self, **changes):
        return self.client.post("/open-lab-week/", data={**PERSON, **changes, "csrf_token": self.csrf()})

    def test_view_is_counted_by_source_only(self):
        self.client.get("/open-lab-week/?utm_source=WhatsApp")
        self.client.get("/open-lab-week/")
        with self.app.app_context():
            rows = get_db().execute("SELECT * FROM campaign_view").fetchall()
        self.assertEqual([tuple(r) for r in rows], [("2027-03-01", "whatsapp"), ("2027-03-01", "direct")])
        self.assertEqual(len(rows[0].keys()), 2, "no IP address, no cookie id, no user")

    def test_sources(self):
        self.assertEqual([clean_source(s) for s in ("Poster", "", None, "tiktok")], ["poster", "direct", "direct", "other"])

    def test_signup_needs_consent(self):
        r = self.sign(consent="")
        self.assertEqual(r.status_code, 422)
        self.assertIn("Tick the box", r.get_data(as_text=True))
        self.assertEqual(self.sign().status_code, 302)

    def test_validation_and_duplicates(self):
        self.assertEqual(self.sign(email="not-an-email").status_code, 422)
        self.assertEqual(self.sign(programme="Astrology").status_code, 422)
        self.sign()
        r = self.sign(name="Someone Else")
        self.assertIn("already signed up", r.get_data(as_text=True))

    def test_small_counts_are_hidden(self):
        self.assertEqual([suppress(n) for n in (0, 1, MIN_CELL - 1, MIN_CELL, 40)], [0, f"<{MIN_CELL}", f"<{MIN_CELL}", MIN_CELL, 40])

    def test_metrics(self):
        for _ in range(20):
            self.client.get("/open-lab-week/?utm_source=poster")
        for _ in range(3):
            self.client.get("/open-lab-week/?utm_source=email")
        for i in range(6):
            self.sign(email=f"p{i}@example.edu")
        self.sign(email="e1@example.edu", source="email")
        with self.app.app_context():
            rows, total = metrics(get_db())
        by = {r[0]: r for r in rows}
        self.assertEqual(by["poster"], ("poster", 20, 6, "30.0%"))
        self.assertEqual(by["email"], ("email", "<5", "<5", "-"))
        self.assertEqual(total, ("all sources", 23, 7, "30.4%"))

    def test_metrics_page_is_staff_only_and_has_no_names(self):
        self.sign()
        self.login("ada")
        self.assertEqual(self.client.get("/open-lab-week/metrics").status_code, 403)
        self.login("tutor")
        html = self.client.get("/open-lab-week/metrics").get_data(as_text=True)
        self.assertNotIn("Ada Obi", html)
        self.assertNotIn("ada@example.edu", html)

    def test_no_third_party_scripts(self):
        html = self.client.get("/open-lab-week/").get_data(as_text=True)
        self.assertNotIn("<script", html)
        self.assertNotIn("http://", html.replace("http://localhost", ""))


if __name__ == "__main__":
    unittest.main()
