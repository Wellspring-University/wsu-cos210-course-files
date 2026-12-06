# WSU-COS 210 LabBook | Practical 8: talk to the API from another program (standard library only)
# Start the server first (flask --app labbook.web run), then:  python -m tools.api_client
import json
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:5000/api"


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            text = r.read().decode()
            return r.status, json.loads(text) if text else None
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode() or "null")


def main():
    for method, path, body in [
        ("GET", "/resources", None),
        ("POST", "/bookings", {"resource_id": "UNO-01", "day": "2027-03-02", "start": 10, "end": 12, "purpose": "API client"}),
        ("POST", "/bookings", {"resource_id": "UNO-01", "day": "2027-03-02", "start": 11, "end": 12}),
        ("POST", "/bookings", {"resource_id": "UNO-01", "start": 11}),
        ("GET", "/resources/UNO-01/bookings?day=2027-03-02", None),
    ]:
        status, data = call(method, path, body)
        shown = json.dumps(data)
        print(f"{method:6} {path:45} -> {status} {shown[:90]}{'...' if len(shown) > 90 else ''}")


if __name__ == "__main__":
    main()
