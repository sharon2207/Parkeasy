# ParkEase — Smart Parking Management & QA Automation

ParkEase is a Flask + SQLite parking management application built as a complete QA practice project: manual testing, API testing, database validation, and four automation layers (Selenium Java, Cucumber, REST Assured, Playwright) all run against the same working software.

## What the application does
- Live parking dashboard with Total / Available / Reserved / Occupied / Maintenance counts.
- Slot cards with vehicle type, hourly rate and status; filters by vehicle type, status and slot ID.
- Reservation with Indian vehicle-number validation, 1–12 hour duration, conflict detection and automatic fee calculation (Car ₹50/hr, Bike ₹20/hr).
- Booking management: view records, filter, cancel, retain cancelled records for audit.
- Admin console: change slot status (including Maintenance) and hourly rate.
- REST API for every core operation; SQLite holds the source of truth.

## Tech stack
| Layer | Technology |
| --- | --- |
| Frontend | HTML, CSS, vanilla JavaScript |
| Backend | Python 3.14, Flask 3.1, REST APIs |
| Database | SQLite, SQL |
| Manual testing | Test plan, scenarios, cases, execution report, defect report (MD + XLSX) |
| API testing | Postman collection, REST Assured (Java) |
| DB testing | `sql-validation/validation.sql` |
| UI automation | Selenium WebDriver 4 + Java 17, Playwright + JavaScript |
| BDD | Cucumber Gherkin + Java step definitions |

## Folder structure
```
park ease/
├── application/            Flask app, SQLite schema/DB, templates, static assets
├── manual-testing/         Plan, scenarios, cases, bug report, execution report, runners
├── postman/                ParkEase_API_Collection.json
├── sql-validation/         validation.sql
├── selenium-java/          Maven project: Selenium + Cucumber tests, pom.xml
├── rest-assured/           Maven project: REST Assured API tests
├── playwright/             Node project: Playwright browser tests
├── screenshots/            Evidence captured by Selenium
└── README.md
```

## Run the application
```powershell
cd "E:\Park easy\application"
$env:PARK_EASE_TEST_MODE = '1'
py app.py
```
Open <http://127.0.0.1:5000>. `PARK_EASE_TEST_MODE=1` enables `POST /api/test/reset`, which restores the seeded data (8 slots, one active booking `PE-1000`) before a test run. The database is created automatically from `database/schema.sql`.

## Main API endpoints
| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Service check |
| GET | `/api/stats` | Dashboard counts |
| GET | `/api/slots` | Slots; supports `vehicle_type`, `status`, `slot_id` query filters |
| GET | `/api/slots/<id>` | One slot |
| POST | `/api/bookings` | Create reservation |
| GET | `/api/bookings` | Booking history; supports `vehicle_no`, `status` filters |
| GET | `/api/bookings/<id>` | One booking |
| DELETE | `/api/bookings/<id>` | Cancel booking and release slot |
| PATCH | `/api/slots/<id>/status` | Admin status change |
| PUT | `/api/slots/<id>/rate` | Admin hourly-rate change |
| POST | `/api/test/reset` | Reset test data (test mode only) |

## Run the tests
Start the app first with test mode enabled, then:

```powershell
cd "E:\Park easy"

# 1. API + SQLite checks (40 cases) and report generation
py manual-testing\run_api_checks.py
py manual-testing\generate_xlsx.py

# 2. Postman: import postman/ParkEase_API_Collection.json, set baseUrl, run the collection

# 3. SQL validation
sqlite3 application\database\park_ease.db < sql-validation\validation.sql

# 4. Selenium Java + Cucumber (Maven must be installed)
cd selenium-java\automated-tests
mvn test

# 5. REST Assured
cd ..\..\rest-assured\api-tests
mvn test

# 6. Playwright
cd ..\..\playwright
npm install
npx playwright test

# 7. Merge automation evidence into the execution report
cd ..
py manual-testing\merge_ui_results.py
py manual-testing\generate_xlsx.py
```

## Actual execution results
| Layer | Result |
| --- | --- |
| Manual/API/DB runner (`run_api_checks.py`) | 40 passed, 0 failed |
| Selenium Java | 5 passed, 0 failed |
| Cucumber | 2 scenarios passed |
| REST Assured | 4 passed, 0 failed |
| Playwright | 3 passed, 0 failed |
| **Total in `test-execution-report`** | **45 recorded cases, 45 pass, 0 fail** |

### Defect found and fixed
`BUG-001` (Medium): the admin console rendered no data because `application/static/js/admin.js` had a mismatched string quote. It was detected by the first Selenium run, confirmed with `node --check`, fixed, and retested — all Java tests passed afterwards. See `manual-testing/bug-reports.md`.

## Resume line
> ParkEase – Smart Parking Management & QA Testing: Built a Flask/SQLite parking app with live availability, reservations, cancellation and admin controls. Designed and executed 45 test cases across positive, negative, boundary, conflict and concurrency scenarios; validated REST responses with Postman and REST Assured and booking records with SQL. Automated critical browser workflows with Selenium WebDriver (Java) and Playwright, authored Cucumber BDD scenarios, and documented a reproducible defect with retest evidence.
