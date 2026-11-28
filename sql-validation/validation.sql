SELECT slot_id, slot_type, status, hourly_rate, floor FROM parking_slots ORDER BY slot_id;

SELECT status, COUNT(*) AS slot_count FROM parking_slots GROUP BY status ORDER BY status;

SELECT slot_id, COUNT(*) AS active_bookings
FROM bookings
WHERE status = 'Confirmed' AND end_time > strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now')
GROUP BY slot_id
ORDER BY slot_id;

SELECT b.booking_id, b.slot_id, b.vehicle_no, b.vehicle_type, b.start_time, b.end_time,
       b.duration_hours, b.amount, b.status, b.cancelled_at
FROM bookings b
ORDER BY b.created_at DESC, b.booking_id DESC;

SELECT booking_id, slot_id, vehicle_no, vehicle_type, duration_hours, amount, status
FROM bookings
WHERE booking_id = 'PE-1001';

SELECT booking_id, status, cancelled_at FROM bookings WHERE status = 'Cancelled' ORDER BY booking_id;

SELECT b.slot_id, b.status, s.status AS base_slot_status
FROM bookings b JOIN parking_slots s ON s.slot_id = b.slot_id
WHERE b.booking_id = 'PE-1000';

SELECT a.slot_id, a.booking_id AS first_booking, b.booking_id AS overlapping_booking
FROM bookings a
JOIN bookings b ON a.slot_id = b.slot_id AND a.booking_id < b.booking_id
WHERE a.status = 'Confirmed' AND b.status = 'Confirmed'
  AND a.start_time < b.end_time AND b.start_time < a.end_time;

SELECT booking_id, vehicle_type, duration_hours, amount,
       CASE WHEN (vehicle_type = 'Car' AND amount = duration_hours * 50)
              OR (vehicle_type = 'Bike' AND amount = duration_hours * 20)
            THEN 'OK' ELSE 'MISMATCH' END AS fee_check
FROM bookings
ORDER BY booking_id;

SELECT booking_id, COUNT(*) AS copies FROM bookings GROUP BY booking_id HAVING COUNT(*) > 1;

SELECT booking_id, status FROM bookings
WHERE status NOT IN ('Confirmed', 'Cancelled', 'Completed', 'Expired')
   OR vehicle_no IS NULL OR slot_id IS NULL OR amount < 0 OR duration_hours < 1;

SELECT COUNT(*) AS active_booking_count
FROM bookings
WHERE slot_id = 'A02' AND status = 'Confirmed'
  AND end_time > strftime('%Y-%m-%dT%H:%M:%S+00:00', 'now');

SELECT slot_id, COUNT(*) AS bookings_for_slot FROM bookings GROUP BY slot_id ORDER BY slot_id;
