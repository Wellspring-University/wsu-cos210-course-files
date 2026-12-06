# WSU-COS 210 Full-Stack Web Development Laboratory
# Week 1  |  hello.py: the smallest useful Flask application
# (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
# Run:  flask --app hello run --debug    then open http://127.0.0.1:5000 and http://127.0.0.1:5000/greet/Ada
from datetime import datetime

from flask import Flask

app = Flask(__name__)


def greeting(name, hour):
    """Pure function: easy to test without a browser."""
    part = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
    return f"Good {part}, {name.strip().title() or 'stranger'}!"


@app.route("/")
def home():
    return "<h1>LabBook is coming soon</h1><p>Try <a href='/greet/ada'>/greet/ada</a>.</p>"


@app.route("/greet/<name>")
def greet(name):
    return {"message": greeting(name, datetime.now().hour), "length": len(name)}   # a dict becomes JSON
