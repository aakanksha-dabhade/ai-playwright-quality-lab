"""Smart Home Hub - a small demo web app used as the system under test.

It has a login page, a device dashboard and a REST API, so it can be tested
end to end through the UI, through the API and for basic security behaviour.
"""
import os
import secrets
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

USERS = {"tester@demo.local": "Test#2026"}
API_TOKEN = "demo-token-123"


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("APP_SECRET", secrets.token_hex(16))

    # In-memory device store, reset on every app start.
    app.config["DEVICES"] = {
        1: {"id": 1, "name": "Living Room Light", "type": "light", "room": "Living Room", "on": False},
        2: {"id": 2, "name": "Kitchen Plug", "type": "plug", "room": "Kitchen", "on": True},
        3: {"id": 3, "name": "Bedroom Thermostat", "type": "thermostat", "room": "Bedroom", "on": True, "target_c": 21},
    }

    @app.after_request
    def security_headers(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Content-Security-Policy"] = "default-src 'self'"
        resp.headers["Referrer-Policy"] = "no-referrer"
        return resp

    def login_required(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not session.get("user"):
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapper

    def token_required(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if request.headers.get("Authorization") != f"Bearer {API_TOKEN}":
                return jsonify(error="unauthorized"), 401
            return view(*args, **kwargs)
        return wrapper

    @app.route("/", methods=["GET"])
    def index():
        return redirect(url_for("devices") if session.get("user") else url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            email = request.form.get("email", "").strip()
            password = request.form.get("password", "")
            if USERS.get(email) == password:
                session["user"] = email
                return redirect(url_for("devices"))
            error = "Invalid email or password"
        return render_template("login.html", error=error), (401 if error else 200)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/devices")
    @login_required
    def devices():
        return render_template("devices.html", devices=app.config["DEVICES"].values(), user=session["user"])

    @app.route("/devices/<int:device_id>/toggle", methods=["POST"])
    @login_required
    def toggle(device_id):
        device = app.config["DEVICES"].get(device_id)
        if device:
            device["on"] = not device["on"]
        return redirect(url_for("devices"))

    # ---- REST API ----
    @app.route("/api/devices", methods=["GET"])
    @token_required
    def api_devices():
        return jsonify(list(app.config["DEVICES"].values()))

    @app.route("/api/devices/<int:device_id>", methods=["GET", "PATCH"])
    @token_required
    def api_device(device_id):
        device = app.config["DEVICES"].get(device_id)
        if not device:
            return jsonify(error="not found"), 404
        if request.method == "PATCH":
            body = request.get_json(silent=True) or {}
            if "on" in body:
                if not isinstance(body["on"], bool):
                    return jsonify(error="'on' must be boolean"), 400
                device["on"] = body["on"]
            if "target_c" in body:
                value = body["target_c"]
                if device["type"] != "thermostat":
                    return jsonify(error="target_c only allowed for thermostats"), 400
                if not isinstance(value, (int, float)) or not 5 <= value <= 30:
                    return jsonify(error="target_c must be between 5 and 30"), 400
                device["target_c"] = value
        return jsonify(device)

    return app


if __name__ == "__main__":
    create_app().run(port=int(os.environ.get("PORT", 5000)))
