# ParkEase — Defect / Bug Reports

| Bug ID | Severity | Title | Steps to reproduce | Expected | Actual | Impact | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BUG-001 | Medium | Admin console does not render slots or statistics | 1) Start the app and reset test data. 2) Open `http://127.0.0.1:5000/admin`. 3) Wait for the slots table to load. | Statistics and both tables populate with slots and bookings. | Static page shell appeared, but no `/api/stats` or `/api/slots` request was sent and both tables stayed empty. `node --check application/static/js/admin.js` reported `SyntaxError: Invalid or unexpected token` at line 26: a string was opened with a single quote and closed with a double quote. | Administrator cannot view or change slot status/pricing through the UI; dashboard counts cannot be verified from the admin page. | Fixed & Retested — Pass |

## BUG-001 details
- **Found by:** Selenium Java automation (`adminCanMarkSlotAsMaintenance`) during first test execution.
- **Root cause:** Mismatched quote in the generated table-row string in `application/static/js/admin.js`.
- **Fix:** Changed the closing delimiter on line 26 from `";` to `';` so the JavaScript parses correctly.
- **Retest:** Re-ran `node --check` on all four JS files (all OK) and re-ran the full Selenium suite: 5 tests, 0 failures, 0 errors. The admin test now selects Maintenance for B02, saves successfully, and the dashboard shows B02 as Maintenance with a disabled Book button. Screenshot evidence: `screenshots/dashboard.png`, `screenshots/booking-confirmation.png`, `screenshots/bookings-after-cancel.png`.

## Report template for future defects
- Title, severity, environment, preconditions, numbered steps, expected result, actual result, impact, screenshot/log evidence, assigned owner, status (Open / Fixed / Retest Pass / Closed).
