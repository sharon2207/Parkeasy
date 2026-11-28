# ParkEase — Test Plan

## 1. Project
ParkEase is a Smart Parking Management System with a Flask/SQLite backend and an HTML/CSS/JavaScript frontend. The core flow is: view slots → filter → reserve → verify booking → cancel → verify slot release.

## 2. Scope
**In scope**
- Parking dashboard: statistics, slot cards, live status after booking/cancellation.
- Search and filter: vehicle type, status, slot ID, combined filters, empty results.
- Booking/reservation: valid bookings, validation, conflicts, duplicate bookings, fee calculation, boundaries (1–12 hours).
- Booking management: view records, filter records, cancel, double-cancel, non-existent cancel, audit retention.
- Admin management: slot status change, maintenance, hourly rate change, invalid updates.
- REST API: status codes, JSON schema, error codes, business rules.
- SQLite database: stored booking records, statuses, amounts and cancellation history.
- UI automation: critical user journey in Chrome using Selenium WebDriver + Java.

**Out of scope**
- Authentication/authorisation and real payment integration.
- Load/performance, security penetration testing and cross-browser matrix (beyond Chrome in this iteration).
- Mobile native applications.

## 3. Test objectives
- Confirm every functional requirement behaves as documented.
- Prevent invalid or conflicting reservations, especially when two users target the same slot.
- Verify that the UI, API and database agree on the state of every booking.
- Produce reusable evidence: test cases, execution report, defect reports, Postman collection, SQL validation and automation scripts.

## 4. Test environment
| Item | Value |
| --- | --- |
| Application URL | http://127.0.0.1:5000 |
| Backend | Python 3.14, Flask 3.1.3 |
| Database | SQLite (`application/database/park_ease.db`) |
| Browser | Google Chrome (latest installed) |
| API tool | Postman collection / Python requests runner |
| UI automation | Selenium WebDriver 4.x + Java 17 |
| OS | Windows 11 |

## 5. Test levels and techniques
| Level | Technique | Evidence |
| --- | --- | --- |
| Manual functional | Positive and negative scenarios | `test-cases.md`, `test-execution-report.md` |
| Boundary value | Duration 0, 1, 12, 13, -1 | TC-018, TC-023, TC-024, TC-025 |
| API | Requests/responses, status codes, error codes | `postman/ParkEase_API_Collection.json` |
| Database | SQL queries against bookings and slots | `sql-validation/validation.sql` |
| Integration | UI → API → DB state consistency | End-to-end scenario E2E-01 |
| UI automation | Selenium Java critical journey | `selenium-java/automated-tests` |
| Regression | Re-run booking, cancellation, stats after changes | REG-01 set |

## 6. Test data
- Slots seeded: A01–A04 (Car), B01–B04 (Bike). A04 = Maintenance, B01 = Occupied, A02 has seeded active booking PE-1000.
- Valid vehicle numbers: `KA03AB1234`, `MH12CD5678`, `DL01XY9876`.
- Invalid vehicle numbers: empty, `123`, `KA03AB`, `KA-03-AB-1234`.
- Durations: 0, 1, 2, 12, 13, -1, non-integer.
- Rates: Car ₹50/hour, Bike ₹20/hour (editable in admin).

## 7. Entry and exit criteria
**Entry:** application starts, `/api/health` returns 200, database seeded.
**Exit:** all high-priority test cases executed, no open high-severity defect, execution report updated, automation scripts passing.

## 8. Deliverables
Test plan, test scenarios, test cases, test data, defect report(s), test execution report, Postman collection, SQL validation script, Selenium Java tests, screenshots, README.

## 9. Defect severity
| Severity | Definition |
| --- | --- |
| High | Core booking/cancellation broken or duplicate slot assignment possible |
| Medium | Incorrect count, wrong message, filter inconsistency |
| Low | Cosmetic or wording issue |
