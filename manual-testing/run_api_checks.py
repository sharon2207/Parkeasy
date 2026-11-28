import json
import os
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import requests

BASE = "http://127.0.0.1:5000"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "application", "database", "park_ease.db")
RESULTS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "execution_results.json")

session = requests.Session()
results = []


def record(tc_id, actual, passed, layer="API", evidence=""):
    results.append({
        "tc_id": tc_id,
        "actual": actual,
        "status": "Pass" if passed else "Fail",
        "layer": layer,
        "evidence": evidence,
        "executed_at": datetime.now().isoformat(timespec="seconds"),
    })
    print(f"{tc_id}: {'PASS' if passed else 'FAIL'} - {actual}")


def pending(tc_id, reason):
    results.append({
        "tc_id": tc_id,
        "actual": reason,
        "status": "Pending",
        "layer": "UI",
        "evidence": "",
        "executed_at": datetime.now().isoformat(timespec="seconds"),
    })
    print(f"{tc_id}: PENDING - {reason}")


def booking(payload):
    return session.post(BASE + "/api/bookings", json=payload)


def cancel(booking_id):
    return session.delete(BASE + "/api/bookings/" + booking_id)


def db_row(booking_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)).fetchone()
    data = dict(row) if row else None
    conn.close()
    return data


def main():
    reset = session.post(BASE + "/api/test/reset")
    if reset.status_code != 200:
        raise SystemExit("Test reset failed. Start the server with PARK_EASE_TEST_MODE=1")

    home = session.get(BASE + "/")
    record("TC-001", f"HTTP {home.status_code}, dashboard markup present",
           home.status_code == 200 and "Parking Dashboard" in home.text and "slot-grid" in home.text,
           "UI", "GET /")

    stats = session.get(BASE + "/api/stats").json()
    expected = {"total_slots": 8, "Available": 5, "Reserved": 1, "Occupied": 1, "Maintenance": 1}
    record("TC-002", f"stats={stats}", stats == expected, "API", "GET /api/stats")

    slots = session.get(BASE + "/api/slots?vehicle_type=Car").json()["slots"]
    ids = [s["slot_id"] for s in slots]
    record("TC-003", f"Car slots={ids}", ids == ["A01", "A02", "A03", "A04"])

    slots = session.get(BASE + "/api/slots?vehicle_type=Bike&status=Available").json()["slots"]
    ids = [s["slot_id"] for s in slots]
    record("TC-004", f"Bike+Available={ids}", ids == ["B02", "B03", "B04"])

    slots = session.get(BASE + "/api/slots?slot_id=A0").json()["slots"]
    ids = [s["slot_id"] for s in slots]
    record("TC-005", f"slot_id=A0 -> {ids}", ids == ["A01", "A02", "A03", "A04"])

    slots = session.get(BASE + "/api/slots?vehicle_type=Car&status=Occupied").json()
    record("TC-006", f"count={slots['count']}", slots["count"] == 0)

    car = booking({"slot_id": "A03", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 2})
    car_id = car.json().get("booking", {}).get("booking_id")
    record("TC-007", f"{car.status_code}; booking_id={car_id}", car.status_code == 201 and car_id == "PE-1001")

    bike = booking({"slot_id": "B02", "vehicle_type": "Bike", "vehicle_no": "MH12CD5678", "duration_hours": 3})
    bike_id = bike.json().get("booking", {}).get("booking_id")
    bike_amount = bike.json().get("booking", {}).get("amount")
    record("TC-008", f"{bike.status_code}; booking_id={bike_id}; amount={bike_amount}",
           bike.status_code == 201 and bike_amount == 60)

    unique = booking({"slot_id": "A01", "vehicle_type": "Car", "vehicle_no": "DL01XY9876", "duration_hours": 1})
    unique_id = unique.json().get("booking", {}).get("booking_id")
    record("TC-009", f"second booking_id={unique_id}", unique.status_code == 201 and unique_id == "PE-1003" and unique_id != car_id)

    record("TC-010", f"PE-1001 amount={session.get(BASE + '/api/bookings/PE-1001').json().get('amount')}",
           session.get(BASE + "/api/bookings/PE-1001").json().get("amount") == 100)

    record("TC-011", f"PE-1002 amount={bike_amount}", bike_amount == 60)

    missing = booking({"slot_id": "A01", "vehicle_type": "Car", "duration_hours": 1})
    record("TC-012", f"Missing vehicle_no -> {missing.status_code} {missing.json().get('code')}",
           missing.status_code == 400 and missing.json().get("code") == "INVALID_VEHICLE_NO",
           "API", "UI-level empty-field validation is covered by Selenium")

    invalid_no = booking({"slot_id": "A01", "vehicle_type": "Car", "vehicle_no": "123", "duration_hours": 1})
    record("TC-013", f"{invalid_no.status_code} {invalid_no.json().get('code')}",
           invalid_no.status_code == 400 and invalid_no.json().get("code") == "INVALID_VEHICLE_NO")

    mismatch = booking({"slot_id": "A03", "vehicle_type": "Bike", "vehicle_no": "MH12CD5678", "duration_hours": 1})
    record("TC-014", f"{mismatch.status_code} {mismatch.json().get('code')}",
           mismatch.status_code == 409 and mismatch.json().get("code") == "VEHICLE_TYPE_MISMATCH")

    conflict = booking({"slot_id": "A02", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 1})
    record("TC-015", f"{conflict.status_code} {conflict.json().get('code')}",
           conflict.status_code == 409 and conflict.json().get("code") == "SLOT_CONFLICT")

    maintenance = booking({"slot_id": "A04", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 1})
    record("TC-016", f"{maintenance.status_code} {maintenance.json().get('code')}",
           maintenance.status_code == 409 and maintenance.json().get("code") == "SLOT_MAINTENANCE")

    occupied = booking({"slot_id": "B01", "vehicle_type": "Bike", "vehicle_no": "MH12CD5678", "duration_hours": 1})
    record("TC-017", f"{occupied.status_code} {occupied.json().get('code')}",
           occupied.status_code == 409 and occupied.json().get("code") == "SLOT_OCCUPIED")

    zero = booking({"slot_id": "A01", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 0})
    record("TC-018", f"{zero.status_code} {zero.json().get('code')}",
           zero.status_code == 400 and zero.json().get("code") == "INVALID_DURATION")

    over = booking({"slot_id": "A01", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 13})
    record("TC-019", f"{over.status_code} {over.json().get('code')}",
           over.status_code == 400 and over.json().get("code") == "INVALID_DURATION")

    negative = booking({"slot_id": "A01", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": -1})
    record("TC-020", f"{negative.status_code} {negative.json().get('code')}",
           negative.status_code == 400 and negative.json().get("code") == "INVALID_DURATION")

    duplicate = booking({"slot_id": "A03", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 1})
    record("TC-021", f"{duplicate.status_code} {duplicate.json().get('code')}",
           duplicate.status_code == 409 and duplicate.json().get("code") in ("SLOT_CONFLICT", "DUPLICATE_BOOKING"))

    unknown = booking({"slot_id": "Z99", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 1})
    record("TC-022", f"{unknown.status_code} {unknown.json().get('code')}",
           unknown.status_code == 404 and unknown.json().get("code") == "SLOT_NOT_FOUND")

    cancel(unique_id)
    minimum = booking({"slot_id": "A01", "vehicle_type": "Car", "vehicle_no": "DL01XY9876", "duration_hours": 1})
    min_data = minimum.json().get("booking", {})
    record("TC-023", f"duration=1 -> {minimum.status_code}, amount={min_data.get('amount')}",
           minimum.status_code == 201 and min_data.get("amount") == 50)

    maximum = booking({"slot_id": "B04", "vehicle_type": "Bike", "vehicle_no": "DL01XY9876", "duration_hours": 12})
    max_data = maximum.json().get("booking", {})
    record("TC-024", f"duration=12 -> {maximum.status_code}, amount={max_data.get('amount')}",
           maximum.status_code == 201 and max_data.get("amount") == 240)

    decimal = booking({"slot_id": "B03", "vehicle_type": "Bike", "vehicle_no": "MH12CD5678", "duration_hours": 2.5})
    record("TC-025", f"{decimal.status_code} {decimal.json().get('code')}",
           decimal.status_code == 400 and decimal.json().get("code") == "INVALID_DURATION")

    all_bookings = session.get(BASE + "/api/bookings").json()["bookings"]
    ids = [b["booking_id"] for b in all_bookings]
    record("TC-026", f"{len(ids)} records; PE-1000={'PE-1000' in ids}, PE-1001={'PE-1001' in ids}",
           "PE-1000" in ids and "PE-1001" in ids)

    filtered = session.get(BASE + "/api/bookings?vehicle_no=KA03AB1234").json()["bookings"]
    record("TC-027", f"matched {len(filtered)} records, all KA03AB1234",
           len(filtered) > 0 and all(b["vehicle_no"] == "KA03AB1234" for b in filtered))

    cancelled = cancel("PE-1000")
    a02 = session.get(BASE + "/api/slots/A02").json()
    record("TC-028", f"{cancelled.status_code}; status={cancelled.json().get('booking', {}).get('status')}; A02={a02.get('status')}",
           cancelled.status_code == 200 and cancelled.json()["booking"]["status"] == "Cancelled" and a02["status"] == "Available")

    twice = cancel("PE-1000")
    record("TC-029", f"{twice.status_code} {twice.json().get('code')}",
           twice.status_code == 409 and twice.json().get("code") == "ALREADY_CANCELLED")

    canceled_unknown = cancel("PE-9999")
    record("TC-030", f"{canceled_unknown.status_code} {canceled_unknown.json().get('code')}",
           canceled_unknown.status_code == 404 and canceled_unknown.json().get("code") == "BOOKING_NOT_FOUND")

    retained = session.get(BASE + "/api/bookings/PE-1000").json()
    row = db_row("PE-1000")
    record("TC-031", f"API status={retained.get('status')}; DB row exists={row is not None}; cancelled_at set={bool(row and row['cancelled_at'])}",
           retained.get("status") == "Cancelled" and row is not None and bool(row["cancelled_at"]), "DB")

    cancel(unique_id)
    cancel("PE-1004")
    maintenance_change = session.patch(BASE + "/api/slots/A01/status", json={"status": "Maintenance"})
    blocked = booking({"slot_id": "A01", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 1})
    record("TC-032", f"PATCH={maintenance_change.status_code}; booking={blocked.status_code} {blocked.json().get('code')}",
           maintenance_change.status_code == 200 and blocked.status_code == 409 and blocked.json().get("code") == "SLOT_MAINTENANCE")

    cancel(max_data["booking_id"])
    rate_change = session.put(BASE + "/api/slots/B04/rate", json={"hourly_rate": 25})
    priced = booking({"slot_id": "B04", "vehicle_type": "Bike", "vehicle_no": "MH12CD5678", "duration_hours": 2})
    record("TC-033", f"PUT={rate_change.status_code}; booked amount={priced.json().get('booking', {}).get('amount')}",
           rate_change.status_code == 200 and priced.json().get("booking", {}).get("amount") == 50)

    bad_status = session.patch(BASE + "/api/slots/A03/status", json={"status": "Broken"})
    bad_rate = session.put(BASE + "/api/slots/A03/rate", json={"hourly_rate": 0})
    record("TC-034", f"status={bad_status.status_code} {bad_status.json().get('code')}; rate={bad_rate.status_code} {bad_rate.json().get('code')}",
           bad_status.status_code == 400 and bad_status.json().get("code") == "INVALID_STATUS"
           and bad_rate.status_code == 400 and bad_rate.json().get("code") == "INVALID_RATE")

    busy = session.patch(BASE + "/api/slots/A03/status", json={"status": "Available"})
    record("TC-035", f"{busy.status_code} {busy.json().get('code')}",
           busy.status_code == 409 and busy.json().get("code") == "SLOT_BUSY")

    row = db_row("PE-1001")
    record("TC-036", f"slot={row['slot_id']}, vehicle={row['vehicle_no']}, duration={row['duration_hours']}, amount={row['amount']}, status={row['status']}",
           row["slot_id"] == "A03" and row["vehicle_no"] == "KA03AB1234" and row["duration_hours"] == 2
           and row["amount"] == 100 and row["status"] == "Confirmed", "DB")

    row = db_row("PE-1000")
    a02_after = session.get(BASE + "/api/slots/A02").json()["status"]
    record("TC-037", f"DB status={row['status']}; A02 effective status={a02_after}",
           row["status"] == "Cancelled" and a02_after == "Available", "DB")

    def parallel_book(vehicle_no):
        return booking({"slot_id": "A02", "vehicle_type": "Car", "vehicle_no": vehicle_no, "duration_hours": 1})

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(pool.map(parallel_book, ["KA03AB1234", "MH12CD5678"]))
    codes = sorted(r.status_code for r in responses)
    winner = next((r.json()["booking"]["booking_id"] for r in responses if r.status_code == 201), None)
    record("TC-038", f"parallel status codes={codes}; winner={winner}",
           codes == [201, 409], "API", "One request succeeded, one was rejected")
    if winner:
        cancel(winner)

    session.post(BASE + "/api/test/reset")
    e2e_stats = session.get(BASE + "/api/stats").json()
    e2e_booking = booking({"slot_id": "A03", "vehicle_type": "Car", "vehicle_no": "KA03AB1234", "duration_hours": 2})
    e2e_id = e2e_booking.json()["booking"]["booking_id"]
    e2e_db = db_row(e2e_id)
    e2e_cancel = cancel(e2e_id)
    final_a03 = session.get(BASE + "/api/slots/A03").json()["status"]
    record("TC-039", f"stats before={e2e_stats['Available']} available; booked {e2e_id}; DB status={e2e_db['status']}; cancelled->{e2e_cancel.status_code}; A03={final_a03}",
           e2e_stats["Available"] == 5 and e2e_booking.status_code == 201 and e2e_db["status"] == "Confirmed"
           and e2e_cancel.status_code == 200 and final_a03 == "Available", "Integration", "E2E: dashboard -> book -> API/SQL verify -> cancel -> release")

    reg_booking = booking({"slot_id": "A03", "vehicle_type": "Car", "vehicle_no": "DL01XY9876", "duration_hours": 1})
    reg_id = reg_booking.json().get("booking", {}).get("booking_id")
    reg_cancel = cancel(reg_id)
    reg_stats = session.get(BASE + "/api/stats").json()
    reg_bookings = session.get(BASE + "/api/bookings").json()["bookings"]
    record("TC-040", f"booking={reg_booking.status_code}, cancel={reg_cancel.status_code}, stats={reg_stats}, records={len(reg_bookings)}",
           reg_booking.status_code == 201 and reg_cancel.status_code == 200
           and reg_stats["total_slots"] == 8 and reg_stats["Available"] == 5 and len(reg_bookings) >= 2, "Regression")

    pending("TC-041", "Selenium Java browser test executes in the next phase")
    pending("TC-012-UI", "Empty vehicle number is asserted in the Selenium UI test")

    with open(RESULTS_PATH, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)

    passed = sum(1 for r in results if r["status"] == "Pass")
    failed = sum(1 for r in results if r["status"] == "Fail")
    print(f"\nSummary: {passed} passed, {failed} failed, {len(results) - passed - failed} pending")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
