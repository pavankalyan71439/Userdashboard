import sqlite3

from flask import current_app, g


def get_db() -> sqlite3.Connection:
    """One SQLite connection per request, reused until the request ends."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row  # rows behave like dicts
    return g.db


def close_db(error=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Create the tables from schema.sql (safe to run repeatedly)."""
    db = get_db()
    with current_app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    db.commit()


# ---------- queries ----------

def insert_profile(data: dict) -> int:
    db = get_db()
    cur = db.execute(
        """
        INSERT INTO profiles
            (name, bio, image_url, date_of_birth, gender,
             education_level, education_details, address)
        VALUES
            (:name, :bio, :image_url, :date_of_birth, :gender,
             :education_level, :education_details, :address)
        """,
        data,
    )
    db.commit()
    return cur.lastrowid


def get_profile(profile_id: int):
    return get_db().execute(
        "SELECT * FROM profiles WHERE id = ?", (profile_id,)
    ).fetchone()


def list_profiles():
    return get_db().execute(
        "SELECT * FROM profiles ORDER BY created_at DESC, id DESC"
    ).fetchall()


def delete_profile(profile_id: int) -> None:
    db = get_db()
    db.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
    db.commit()
