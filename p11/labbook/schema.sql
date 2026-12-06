-- WSU-COS 210 Full-Stack Web Development Laboratory
-- LabBook  |  schema.sql: the database (Practical 5; the user table is used from Practical 9)
-- (c) 2026 Wellspring University, Faculty of Computing. For registered WSU-COS 210 students.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS resource (
    id             TEXT PRIMARY KEY,
    kind           TEXT NOT NULL CHECK (kind IN ('equipment', 'room', 'kit')),
    name           TEXT NOT NULL,
    capacity       INTEGER CHECK (capacity IS NULL OR capacity >= 1),
    needs_training INTEGER NOT NULL DEFAULT 0 CHECK (needs_training IN (0, 1)),
    items          TEXT
);

CREATE TABLE IF NOT EXISTS booking (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_id TEXT NOT NULL REFERENCES resource(id) ON DELETE RESTRICT,
    user        TEXT NOT NULL CHECK (length(trim(user)) > 0),
    day         TEXT NOT NULL CHECK (day GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'),
    start       INTEGER NOT NULL CHECK (start BETWEEN 8 AND 17),
    "end"       INTEGER NOT NULL CHECK ("end" BETWEEN 9 AND 18 AND "end" > start),
    purpose     TEXT NOT NULL DEFAULT '' CHECK (length(purpose) <= 200),
    created     TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS booking_by_resource_day ON booking(resource_id, day);

CREATE TABLE IF NOT EXISTS user (
    username      TEXT PRIMARY KEY CHECK (length(username) BETWEEN 3 AND 30),
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('student', 'staff')),
    trained       INTEGER NOT NULL DEFAULT 0 CHECK (trained IN (0, 1))
);

-- Practical 11 (Computer Science track): the Open Lab Week campaign. No IP addresses, no cookies, no user ids.
CREATE TABLE IF NOT EXISTS campaign_view (
    day    TEXT NOT NULL,
    source TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS campaign_signup (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL CHECK (length(name) BETWEEN 2 AND 80),
    email     TEXT NOT NULL UNIQUE,
    programme TEXT NOT NULL,
    source    TEXT NOT NULL,
    consent   INTEGER NOT NULL CHECK (consent = 1),
    day       TEXT NOT NULL
);
