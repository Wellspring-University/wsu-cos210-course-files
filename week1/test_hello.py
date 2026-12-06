# WSU-COS 210 | Week 1  |  test_hello.py: three unit tests. Run:  python -m unittest -v test_hello
import unittest

from hello import app, greeting


class GreetingTest(unittest.TestCase):
    def test_times_of_day(self):
        self.assertEqual(greeting("ada", 9), "Good morning, Ada!")
        self.assertEqual(greeting("ada", 14), "Good afternoon, Ada!")
        self.assertEqual(greeting("ada", 20), "Good evening, Ada!")

    def test_blank_name(self):
        self.assertEqual(greeting("   ", 9), "Good morning, stranger!")

    def test_route_returns_json(self):
        r = app.test_client().get("/greet/bola")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["length"], 4)


if __name__ == "__main__":
    unittest.main()
