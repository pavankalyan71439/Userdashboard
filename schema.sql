CREATE TABLE IF NOT EXISTS profiles (
    id                INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT NOT NULL,
    bio               TEXT NOT NULL,
    image_url         TEXT,
    date_of_birth     TEXT NOT NULL,              -- stored as YYYY-MM-DD
    gender            TEXT NOT NULL,
    education_level   TEXT NOT NULL,
    education_details TEXT,
    address           TEXT NOT NULL,
    created_at        TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
