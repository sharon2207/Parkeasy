# ParkEase — Detailed Test Cases

Actual results and pass/fail status are recorded in `test-execution-report.md` (and the matching Excel file).

| TC ID | Scenario | Precondition | Steps | Test Data | Expected Result |
| --- | --- | --- | --- | --- | --- |
| TC-001 | Dashboard loads | App running | Open `/`, wait for cards | – | 8 slot cards rendered; stat values shown |
| TC-002 | Statistics correct | Seed DB | Call `/api/stats`, compare with UI | – | total=8, Available=5, Reserved=1, Occupied=1, Maintenance=1 |
| TC-003 | Filter Car | Dashboard loaded | Select Car → Apply | vehicle_type=Car | Only A01–A04 shown |
| TC-004 | Filter Bike + Available | Dashboard loaded | Select Bike, Available → Apply | – | Only B02, B03, B04 shown |
| TC-005 | Search slot ID | Dashboard loaded | Type `A0` → Apply | slot_id=A0 | A01–A04 shown |
| TC-006 | No matching slots | Dashboard loaded | Car + Occupied → Apply | – | `No slots match the selected filters.` appears |
| TC-007 | Book available Car slot | A03 available | Click Book on A03, enter details, submit | KA03AB1234, Car, 2 h | 201 response, booking ID shown, modal closes |
| TC-008 | Book available Bike slot | B02 available | Book B02, enter details, submit | MH12CD5678, Bike, 3 h | Booking created, amount ₹60 |
| TC-009 | Unique booking ID | Booking created | Create second booking | DL01XY9876 | ID different from first, format `PE-<number>` |
| TC-010 | Car fee 2 hours | A01 available | Book 2 hours | Car | amount = 100 |
| TC-011 | Bike fee 3 hours | B03 available | Book 3 hours | Bike | amount = 60 |
| TC-012 | Missing vehicle number | Booking modal open | Leave vehicle number empty, submit | – | UI error shown, no POST/booking |
| TC-013 | Invalid registration | Booking modal open | Enter `123`, submit | vehicle_no=123 | 400, code INVALID_VEHICLE_NO |
| TC-014 | Vehicle type mismatch | A03 is Car | POST vehicle_type=Bike | KA03AB1234, Bike | 409, code VEHICLE_TYPE_MISMATCH |
| TC-015 | Reserved slot | PE-1000 active on A02 | POST booking for A02 | KA03AB1234 | 409, code SLOT_CONFLICT |
| TC-016 | Maintenance slot | A04 = Maintenance | POST booking for A04 | KA03AB1234 | 409, code SLOT_MAINTENANCE |
| TC-017 | Occupied slot | B01 = Occupied | POST booking for B01 | KA03AB5678 invalid → use MH12CD5678 Bike | 409, code SLOT_OCCUPIED |
| TC-018 | Zero duration | A01 available | POST duration 0 | – | 400, code INVALID_DURATION |
| TC-019 | Duration 13 | A01 available | POST duration 13 | – | 400, code INVALID_DURATION |
| TC-020 | Negative duration | A01 available | POST duration -1 | – | 400, code INVALID_DURATION |
| TC-021 | Duplicate booking | Active booking on A01 by KA03AB1234 | POST same slot + vehicle again | – | 409, code SLOT_CONFLICT / DUPLICATE_BOOKING |
| TC-022 | Non-existent slot | – | POST slot_id=Z99 | – | 404, code SLOT_NOT_FOUND |
| TC-023 | Minimum duration 1 | A01 available | POST duration 1 | Car | 201, amount 50 |
| TC-024 | Maximum duration 12 | B04 available | POST duration 12 | Bike | 201, amount 240 |
| TC-025 | Non-integer duration | A01 available | POST duration "2.5" | – | 400, code INVALID_DURATION |
| TC-026 | View all bookings | Bookings exist | Open `/bookings` | – | Seeded PE-1000 and new bookings listed |
| TC-027 | Filter bookings | Bookings exist | Enter vehicle no → Apply | KA03AB1234 | Only matching rows shown |
| TC-028 | Cancel confirmed booking | PE-1000 Confirmed | Click Cancel on PE-1000 | – | Status Cancelled, slot A02 becomes Available |
| TC-029 | Double cancellation | PE-1000 Cancelled | DELETE same ID again | – | 409, code ALREADY_CANCELLED |
| TC-030 | Cancel unknown booking | – | DELETE PE-9999 | – | 404, code BOOKING_NOT_FOUND |
| TC-031 | Cancelled record retained | PE-1000 Cancelled | Query API and DB for PE-1000 | – | Row exists with status Cancelled and cancelled_at |
| TC-032 | Admin maintenance | A01 Available | PATCH status=Maintenance, then POST booking | – | Status change 200, booking 409 |
| TC-033 | Admin rate change | B04 Available | PUT rate=25, book 2 h | Bike | 201, amount 50 |
| TC-034 | Invalid admin values | – | PATCH status="Broken"; PUT rate=0 | – | Both 400 with INVALID_STATUS / INVALID_RATE |
| TC-035 | Available with active booking | A02 Reserved by PE-1000 | PATCH status=Available | – | 409, code SLOT_BUSY |
| TC-036 | DB row validation | Booking created | SQL: select booking by ID | – | slot, vehicle, duration, amount, status match request |
| TC-037 | DB status after cancel | Booking cancelled | SQL: check booking + slot status | – | Cancelled in bookings, effective slot Available |
| TC-038 | Concurrent booking | A03 Available | Send 2 parallel POSTs for A03 | two vehicles | Exactly one 201, one 409 |
| TC-039 | End-to-end journey | Clean seeded DB | Dashboard → book → verify UI/API/SQL → cancel → verify | KA03AB1234 | All layers consistent |
| TC-040 | Regression set | After fixes/changes | Re-run TC-007, TC-028, TC-002, TC-026 | – | Previously working behaviour unchanged |
| TC-041 | UI automation journey | Chrome + Selenium | Run `ParkEaseSeleniumTest` | – | Dashboard, booking, confirmation and cancellation pass |
| TC-042 | REST Assured API automation | App running | Run `ParkEaseApiTest` via Maven | – | 4 API tests pass with 200/201/400/409 assertions |
| TC-043 | Cucumber BDD | App running | Run `CucumberTest` via Maven | – | 2 Gherkin scenarios pass |
| TC-044 | Playwright UI automation | Chrome installed | Run `npx playwright test` | – | 3 browser tests pass |
