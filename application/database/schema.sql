PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS parking_slots (
    slot_id TEXT PRIMARY KEY,
    slot_type TEXT NOT NULL CHECK (slot_type IN ('Car', 'Bike')),
    status TEXT NOT NULL CHECK (status IN ('Available', 'Reserved', 'Occupied', 'Maintenance')),
    hourly_rate INTEGER NOT NULL CHECK (hourly_rate >= 0),
    floor TEXT NOT NULL DEFAULT 'Ground'
);

CREATE TABLE IF NOT EXISTS bookings (
    booking_id TEXT PRIMARY KEY,
    slot_id TEXT NOT NULL REFERENCES parking_slots(slot_id),
    vehicle_no TEXT NOT NULL,
    vehicle_type TEXT NOT NULL CHECK (vehicle_type IN ('Car', 'Bike')),
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    duration_hours INTEGER NOT NULL CHECK (duration_hours > 0),
    amount INTEGER NOT NULL CHECK (amount >= 0),
    status TEXT NOT NULL CHECK (status IN ('Confirmed', 'Cancelled', 'Completed', 'Expired')),
    created_at TEXT NOT NULL,
    cancelled_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_bookings_slot_status ON bookings(slot_id, status);
CREATE INDEX IF NOT EXISTS idx_bookings_vehicle_no ON bookings(vehicle_no);
