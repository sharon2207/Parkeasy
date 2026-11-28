# ParkEase — Test Scenarios

| Scenario ID | Module | Scenario | Type |
| --- | --- | --- | --- |
| SC-01 | Dashboard | Load dashboard and verify statistics and all slot cards | Positive |
| SC-02 | Dashboard | Verify dashboard refresh after booking and cancellation | Integration |
| SC-03 | Search & Filter | Filter slots by vehicle type Car | Positive |
| SC-04 | Search & Filter | Filter slots by Bike + Available | Positive |
| SC-05 | Search & Filter | Search slot by partial ID | Positive |
| SC-06 | Search & Filter | Combined filter with no matching slot | Negative |
| SC-07 | Booking | Book an available Car slot with valid details | Positive |
| SC-08 | Booking | Book an available Bike slot and verify fee | Positive |
| SC-09 | Booking | Verify unique booking ID generation | Positive |
| SC-10 | Booking | Submit booking without vehicle number | Negative |
| SC-11 | Booking | Submit malformed vehicle registration number | Negative |
| SC-12 | Booking | Use a vehicle type that does not match the slot | Negative |
| SC-13 | Booking | Reserve an already reserved slot | Negative |
| SC-14 | Booking | Reserve a maintenance slot | Negative |
| SC-15 | Booking | Reserve an occupied slot | Negative |
| SC-16 | Booking | Use duration outside 1–12 hours | Boundary |
| SC-17 | Booking | Use minimum and maximum allowed duration | Boundary |
| SC-18 | Booking | Duplicate booking by same vehicle on same slot | Negative |
| SC-19 | Booking | Two parallel requests for the same available slot | Concurrency |
| SC-20 | Booking | Request a non-existent slot | Negative |
| SC-21 | Booking | Verify fee calculation for multiple durations | Calculation |
| SC-22 | Booking Management | View and filter all booking records | Positive |
| SC-23 | Booking Management | Cancel a confirmed booking and release the slot | Positive |
| SC-24 | Booking Management | Cancel the same booking twice | Negative |
| SC-25 | Booking Management | Cancel a non-existent booking | Negative |
| SC-26 | Booking Management | Verify cancelled records stay in database/API | Audit |
| SC-27 | Admin | Mark a slot as Maintenance and block booking | Positive |
| SC-28 | Admin | Update hourly rate and verify new fee | Positive |
| SC-29 | Admin | Send invalid status and invalid rate values | Negative |
| SC-30 | Admin | Set Available on a slot with an active booking | Negative |
| SC-31 | Database | Verify stored booking fields and cancellation status | DB validation |
| SC-32 | End-to-end | Full journey: dashboard → book → verify UI/API/SQL → cancel → verify release | E2E |
| SC-33 | Regression | Re-run core booking/cancellation after admin/status change | Regression |
