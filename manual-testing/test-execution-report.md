# ParkEase — Test Execution Report

Generated: 2026-11-28T12:53:01
Environment: http://127.0.0.1:5000 · Chrome for UI tests

**Summary:** 45 cases recorded · 45 passed · 0 failed · 0 pending

| TC ID | Layer | Actual Result | Status | Evidence |
| --- | --- | --- | --- | --- |
| TC-001 | UI | HTTP 200, dashboard markup present | Pass | GET / |
| TC-002 | API | stats={'Available': 5, 'Maintenance': 1, 'Occupied': 1, 'Reserved': 1, 'total_slots': 8} | Pass | GET /api/stats |
| TC-003 | API | Car slots=['A01', 'A02', 'A03', 'A04'] | Pass |  |
| TC-004 | API | Bike+Available=['B02', 'B03', 'B04'] | Pass |  |
| TC-005 | API | slot_id=A0 -> ['A01', 'A02', 'A03', 'A04'] | Pass |  |
| TC-006 | API | count=0 | Pass |  |
| TC-007 | API | 201; booking_id=PE-1001 | Pass |  |
| TC-008 | API | 201; booking_id=PE-1002; amount=60 | Pass |  |
| TC-009 | API | second booking_id=PE-1003 | Pass |  |
| TC-010 | API | PE-1001 amount=100 | Pass |  |
| TC-011 | API | PE-1002 amount=60 | Pass |  |
| TC-012 | API | Missing vehicle_no -> 400 INVALID_VEHICLE_NO | Pass | UI-level empty-field validation is covered by Selenium |
| TC-013 | API | 400 INVALID_VEHICLE_NO | Pass |  |
| TC-014 | API | 409 VEHICLE_TYPE_MISMATCH | Pass |  |
| TC-015 | API | 409 SLOT_CONFLICT | Pass |  |
| TC-016 | API | 409 SLOT_MAINTENANCE | Pass |  |
| TC-017 | API | 409 SLOT_OCCUPIED | Pass |  |
| TC-018 | API | 400 INVALID_DURATION | Pass |  |
| TC-019 | API | 400 INVALID_DURATION | Pass |  |
| TC-020 | API | 400 INVALID_DURATION | Pass |  |
| TC-021 | API | 409 SLOT_CONFLICT | Pass |  |
| TC-022 | API | 404 SLOT_NOT_FOUND | Pass |  |
| TC-023 | API | duration=1 -> 201, amount=50 | Pass |  |
| TC-024 | API | duration=12 -> 201, amount=240 | Pass |  |
| TC-025 | API | 400 INVALID_DURATION | Pass |  |
| TC-026 | API | 6 records; PE-1000=True, PE-1001=True | Pass |  |
| TC-027 | API | matched 1 records, all KA03AB1234 | Pass |  |
| TC-028 | API | 200; status=Cancelled; A02=Available | Pass |  |
| TC-029 | API | 409 ALREADY_CANCELLED | Pass |  |
| TC-030 | API | 404 BOOKING_NOT_FOUND | Pass |  |
| TC-031 | DB | API status=Cancelled; DB row exists=True; cancelled_at set=True | Pass |  |
| TC-032 | API | PATCH=200; booking=409 SLOT_MAINTENANCE | Pass |  |
| TC-033 | API | PUT=200; booked amount=50 | Pass |  |
| TC-034 | API | status=400 INVALID_STATUS; rate=400 INVALID_RATE | Pass |  |
| TC-035 | API | 409 SLOT_BUSY | Pass |  |
| TC-036 | DB | slot=A03, vehicle=KA03AB1234, duration=2, amount=100, status=Confirmed | Pass |  |
| TC-037 | DB | DB status=Cancelled; A02 effective status=Available | Pass |  |
| TC-038 | API | parallel status codes=[201, 409]; winner=PE-1007 | Pass | One request succeeded, one was rejected |
| TC-039 | Integration | stats before=5 available; booked PE-1001; DB status=Confirmed; cancelled->200; A03=Available | Pass | E2E: dashboard -> book -> API/SQL verify -> cancel -> release |
| TC-040 | Regression | booking=201, cancel=200, stats={'Available': 5, 'Maintenance': 1, 'Occupied': 1, 'Reserved': 1, 'total_slots': 8}, records=3 | Pass |  |
| TC-041 | UI | Selenium Java: 5 tests, 0 failures, 0 errors in headless Chrome; Cucumber: 2 scenarios passed. Covered dashboard stats, Bike+Available filter, empty vehicle validation, booking confirmation and cancellation, and admin maintenance update. | Pass | selenium-java/automated-tests/target/surefire-reports; screenshots/ |
| TC-012-UI | UI | Empty vehicle number shows 'Enter a valid registration number' and keeps the booking modal open. | Pass | ParkEaseSeleniumTest.emptyVehicleNumberShowsValidationError |
| TC-042 | API | REST Assured: 4 tests, 0 failures, 0 errors. | Pass | rest-assured/api-tests/target/surefire-reports |
| TC-043 | BDD | Cucumber: 2 scenarios, 0 failures, 0 errors. | Pass | cucumber-bdd/features/parking_reservation.feature |
| TC-044 | UI | Playwright: 3 passed, 0 failed, 0 skipped in Chrome. | Pass | playwright/playwright-results.json |
