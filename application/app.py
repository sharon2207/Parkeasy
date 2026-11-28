import os
import re
import sqlite3
import threading
from datetime import datetime, timedelta, timezone

from flask import Flask, jsonify, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "park_ease.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")

app = Flask(__name__)
write_lock = threading.Lock()
TEST_MODE = os.environ.get("PARK_EASE_TEST_MODE", "0") == "1"

VEHICLE_RATES = {"Car": 50, "Bike": 20}
VEHICLE_TYPES = ("Car", "Bike")
SLOT_STATUSES = ("Available", "Reserved", "Occupied", "Maintenance")
BOOKING_STATUSES = ("Confirmed", "Cancelled", "Completed", "Expired")
VEHICLE_NO_PATTERN = re.compile(r"^[A-Z]{2}\d{2}[A-Z]{2}\d{4}$")


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def error(message, code, status):
    return jsonify({"error": message, "code": code}), status


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    with open(SCHEMA_PATH, "r", encoding="utf-8") as handle:
        conn.executescript(handle.read())
    count = conn.execute("SELECT COUNT(*) AS n FROM parking_slots").fetchone()["n"]
    if count == 0:
        slots = [
            ("A01", "Car", "Available", 50, "Ground"),
            ("A02", "Car", "Available", 50, "Ground"),
            ("A03", "Car", "Available", 50, "Ground"),
            ("A04", "Car", "Maintenance", 50, "Ground"),
            ("B01", "Bike", "Occupied", 20, "Ground"),
            ("B02", "Bike", "Available", 20, "Ground"),
            ("B03", "Bike", "Available", 20, "Ground"),
            ("B04", "Bike", "Available", 20, "Ground"),
        ]
        conn.executemany(
            "INSERT INTO parking_slots (slot_id, slot_type, status, hourly_rate, floor) VALUES (?, ?, ?, ?, ?)",
            slots,
        )
        start = datetime.now(timezone.utc) - timedelta(minutes=30)
        end = start + timedelta(hours=2)
        conn.execute(
            """INSERT INTO bookings
               (booking_id, slot_id, vehicle_no, vehicle_type, start_time, end_time,
                duration_hours, amount, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                "PE-1000",
                "A02",
                "KA01BB1234",
                "Car",
                start.isoformat(timespec="seconds"),
                end.isoformat(timespec="seconds"),
                2,
                100,
                "Confirmed",
                now_iso(),
            ),
        )
    conn.close()


def active_booking(conn, slot_id, at_time):
    return conn.execute(
        """SELECT * FROM bookings
           WHERE slot_id = ? AND status = 'Confirmed' AND start_time <= ? AND end_time > ?
           ORDER BY end_time DESC LIMIT 1""",
        (slot_id, at_time, at_time),
    ).fetchone()


def effective_status(conn, slot, at_time=None):
    at_time = at_time or now_iso()
    if slot["status"] in ("Reserved", "Occupied", "Maintenance"):
        return slot["status"]
    return "Reserved" if active_booking(conn, slot["slot_id"], at_time) else "Available"


def slot_payload(conn, slot):
    current = active_booking(conn, slot["slot_id"], now_iso())
    return {
        "slot_id": slot["slot_id"],
        "slot_type": slot["slot_type"],
        "status": effective_status(conn, slot),
        "base_status": slot["status"],
        "hourly_rate": slot["hourly_rate"],
        "floor": slot["floor"],
        "active_booking_id": current["booking_id"] if current else None,
        "available_from": current["end_time"] if current else None,
    }


def booking_payload(row):
    return {
        "booking_id": row["booking_id"],
        "slot_id": row["slot_id"],
        "vehicle_no": row["vehicle_no"],
        "vehicle_type": row["vehicle_type"],
        "start_time": row["start_time"],
        "end_time": row["end_time"],
        "duration_hours": row["duration_hours"],
        "amount": row["amount"],
        "status": row["status"],
        "created_at": row["created_at"],
        "cancelled_at": row["cancelled_at"],
    }


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, PUT, DELETE, OPTIONS"
    return response


@app.route("/")
def dashboard_page():
    return render_template("dashboard.html", active_page="dashboard")


@app.route("/bookings")
def bookings_page():
    return render_template("bookings.html", active_page="bookings")


@app.route("/admin")
def admin_page():
    return render_template("admin.html", active_page="admin")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "ParkEase", "time": now_iso()})


@app.route("/api/test/reset", methods=["POST"])
def reset_test_data():
    if not TEST_MODE:
        return error("Test reset is only available when PARK_EASE_TEST_MODE=1", "TEST_MODE_DISABLED", 403)
    with write_lock:
        conn = get_db()
        conn.execute("DELETE FROM bookings")
        conn.execute("DELETE FROM parking_slots")
        conn.close()
        init_db()
    return jsonify({"message": "Test data reset to seeded state"})


@app.route("/api/stats")
def stats():
    conn = get_db()
    slots = conn.execute("SELECT * FROM parking_slots ORDER BY slot_id").fetchall()
    result = {"total": len(slots), "Available": 0, "Reserved": 0, "Occupied": 0, "Maintenance": 0}
    for slot in slots:
        result[effective_status(conn, slot)] += 1
    conn.close()
    result["total_slots"] = result.pop("total")
    return jsonify(result)


@app.route("/api/slots", methods=["GET"])
def list_slots():
    conn = get_db()
    rows = conn.execute("SELECT * FROM parking_slots ORDER BY slot_id").fetchall()
    vehicle_type = request.args.get("vehicle_type")
    status = request.args.get("status")
    slot_id = request.args.get("slot_id")
    result = []
    for row in rows:
        item = slot_payload(conn, row)
        if vehicle_type and item["slot_type"].lower() != vehicle_type.lower():
            continue
        if status and item["status"].lower() != status.lower():
            continue
        if slot_id and slot_id.lower() not in item["slot_id"].lower():
            continue
        result.append(item)
    conn.close()
    return jsonify({"count": len(result), "slots": result})


@app.route("/api/slots/<slot_id>", methods=["GET"])
def get_slot(slot_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM parking_slots WHERE slot_id = ?", (slot_id.upper(),)).fetchone()
    if row is None:
        conn.close()
        return error("Parking slot not found", "SLOT_NOT_FOUND", 404)
    payload = slot_payload(conn, row)
    conn.close()
    return jsonify(payload)


@app.route("/api/slots/<slot_id>/status", methods=["PATCH"])
def update_slot_status(slot_id):
    body = request.get_json(silent=True) or {}
    new_status = body.get("status")
    if new_status not in SLOT_STATUSES:
        return error("status must be one of Available, Reserved, Occupied, Maintenance", "INVALID_STATUS", 400)
    with write_lock:
        conn = get_db()
        try:
            conn.execute("BEGIN IMMEDIATE")
            slot = conn.execute(
                "SELECT * FROM parking_slots WHERE slot_id = ?", (slot_id.upper(),)
            ).fetchone()
            if slot is None:
                conn.rollback()
                return error("Parking slot not found", "SLOT_NOT_FOUND", 404)
            if new_status == "Available" and active_booking(conn, slot["slot_id"], now_iso()):
                conn.rollback()
                return error("Slot has an active reservation and cannot be set to Available", "SLOT_BUSY", 409)
            conn.execute(
                "UPDATE parking_slots SET status = ? WHERE slot_id = ?", (new_status, slot["slot_id"])
            )
            updated = conn.execute(
                "SELECT * FROM parking_slots WHERE slot_id = ?", (slot["slot_id"],)
            ).fetchone()
            payload = slot_payload(conn, updated)
            conn.commit()
            return jsonify({"message": "Slot status updated", "slot": payload})
        finally:
            conn.close()


@app.route("/api/slots/<slot_id>/rate", methods=["PUT"])
def update_slot_rate(slot_id):
    body = request.get_json(silent=True) or {}
    rate = body.get("hourly_rate")
    if not isinstance(rate, int) or isinstance(rate, bool) or not (1 <= rate <= 500):
        return error("hourly_rate must be an integer between 1 and 500", "INVALID_RATE", 400)
    with write_lock:
        conn = get_db()
        try:
            conn.execute("BEGIN IMMEDIATE")
            slot = conn.execute(
                "SELECT * FROM parking_slots WHERE slot_id = ?", (slot_id.upper(),)
            ).fetchone()
            if slot is None:
                conn.rollback()
                return error("Parking slot not found", "SLOT_NOT_FOUND", 404)
            conn.execute(
                "UPDATE parking_slots SET hourly_rate = ? WHERE slot_id = ?", (rate, slot["slot_id"])
            )
            updated = conn.execute(
                "SELECT * FROM parking_slots WHERE slot_id = ?", (slot["slot_id"],)
            ).fetchone()
            payload = slot_payload(conn, updated)
            conn.commit()
            return jsonify({"message": "Parking rate updated", "slot": payload})
        finally:
            conn.close()


@app.route("/api/bookings", methods=["POST"])
def create_booking():
    body = request.get_json(silent=True)
    if not body:
        return error("Request body must be a JSON object", "INVALID_REQUEST", 400)

    slot_id = str(body.get("slot_id", "")).strip().upper()
    vehicle_type = str(body.get("vehicle_type", "")).strip()
    vehicle_no = str(body.get("vehicle_no", "")).strip().upper().replace(" ", "")
    duration = body.get("duration_hours")

    if not slot_id:
        return error("slot_id is required", "MISSING_SLOT_ID", 400)
    if vehicle_type not in VEHICLE_TYPES:
        return error("vehicle_type must be Car or Bike", "INVALID_VEHICLE_TYPE", 400)
    if not VEHICLE_NO_PATTERN.fullmatch(vehicle_no):
        return error(
            "vehicle_no must be in Indian format, e.g. KA03AB1234", "INVALID_VEHICLE_NO", 400
        )
    if not isinstance(duration, int) or isinstance(duration, bool) or not (1 <= duration <= 12):
        return error("duration_hours must be an integer from 1 to 12", "INVALID_DURATION", 400)

    with write_lock:
        conn = get_db()
        try:
            conn.execute("BEGIN IMMEDIATE")
            slot = conn.execute(
                "SELECT * FROM parking_slots WHERE slot_id = ?", (slot_id,)
            ).fetchone()
            if slot is None:
                conn.rollback()
                return error("Parking slot not found", "SLOT_NOT_FOUND", 404)
            if slot["slot_type"] != vehicle_type:
                conn.rollback()
                return error(
                    f"Slot {slot_id} is for {slot['slot_type']} vehicles only", "VEHICLE_TYPE_MISMATCH", 409
                )
            if slot["status"] == "Maintenance":
                conn.rollback()
                return error("Slot is under maintenance and cannot be booked", "SLOT_MAINTENANCE", 409)
            if slot["status"] == "Occupied":
                conn.rollback()
                return error("Slot is occupied and cannot be booked", "SLOT_OCCUPIED", 409)

            current_time = now_iso()
            if active_booking(conn, slot_id, current_time):
                conn.rollback()
                return error("Slot is already reserved for this period", "SLOT_CONFLICT", 409)

            duplicate = conn.execute(
                """SELECT booking_id FROM bookings
                   WHERE slot_id = ? AND vehicle_no = ? AND status = 'Confirmed' AND end_time > ?
                   LIMIT 1""",
                (slot_id, vehicle_no, current_time),
            ).fetchone()
            if duplicate:
                conn.rollback()
                return error("This vehicle already has an active booking for the slot", "DUPLICATE_BOOKING", 409)

            last_id = conn.execute("SELECT MAX(booking_id) AS max_id FROM bookings").fetchone()["max_id"]
            next_number = int(last_id.split("-")[1]) + 1 if last_id else 1001
            booking_id = f"PE-{next_number}"
            start = datetime.now(timezone.utc).replace(microsecond=0)
            end = start + timedelta(hours=duration)
            rate = slot["hourly_rate"]
            amount = rate * duration
            conn.execute(
                """INSERT INTO bookings
                   (booking_id, slot_id, vehicle_no, vehicle_type, start_time, end_time,
                    duration_hours, amount, status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Confirmed', ?)""",
                (
                    booking_id,
                    slot_id,
                    vehicle_no,
                    vehicle_type,
                    start.isoformat(),
                    end.isoformat(),
                    duration,
                    amount,
                    start.isoformat(),
                ),
            )
            row = conn.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)).fetchone()
            payload = booking_payload(row)
            conn.commit()
            return jsonify({"message": "Booking confirmed", "booking": payload}), 201
        finally:
            conn.close()


@app.route("/api/bookings", methods=["GET"])
def list_bookings():
    conn = get_db()
    query = "SELECT * FROM bookings WHERE 1=1"
    params = []
    vehicle_no = request.args.get("vehicle_no")
    status = request.args.get("status")
    if vehicle_no:
        query += " AND vehicle_no = ?"
        params.append(vehicle_no.upper().replace(" ", ""))
    if status:
        query += " AND status = ?"
        params.append(status.title())
    query += " ORDER BY created_at DESC, booking_id DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    bookings = [booking_payload(row) for row in rows]
    return jsonify({"count": len(bookings), "bookings": bookings})


@app.route("/api/bookings/<booking_id>", methods=["GET"])
def get_booking(booking_id):
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM bookings WHERE booking_id = ?", (booking_id.upper(),)
    ).fetchone()
    conn.close()
    if row is None:
        return error("Booking not found", "BOOKING_NOT_FOUND", 404)
    return jsonify(booking_payload(row))


@app.route("/api/bookings/<booking_id>", methods=["DELETE"])
def cancel_booking(booking_id):
    with write_lock:
        conn = get_db()
        try:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                "SELECT * FROM bookings WHERE booking_id = ?", (booking_id.upper(),)
            ).fetchone()
            if row is None:
                conn.rollback()
                return error("Booking not found", "BOOKING_NOT_FOUND", 404)
            if row["status"] == "Cancelled":
                conn.rollback()
                return error("Booking is already cancelled", "ALREADY_CANCELLED", 409)
            if row["status"] in ("Completed", "Expired"):
                conn.rollback()
                return error(f"Cannot cancel a {row['status'].lower()} booking", "INVALID_STATE", 409)
            cancelled_at = now_iso()
            conn.execute(
                "UPDATE bookings SET status = 'Cancelled', cancelled_at = ? WHERE booking_id = ?",
                (cancelled_at, booking_id.upper()),
            )
            updated = conn.execute(
                "SELECT * FROM bookings WHERE booking_id = ?", (booking_id.upper(),)
            ).fetchone()
            slot = conn.execute(
                "SELECT * FROM parking_slots WHERE slot_id = ?", (row["slot_id"],)
            ).fetchone()
            payload = {
                "booking": booking_payload(updated),
                "slot_status_after_cancel": effective_status(conn, slot),
            }
            conn.commit()
            return jsonify({"message": "Booking cancelled", **payload})
        finally:
            conn.close()


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)
