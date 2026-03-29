"""SQLite persistence for workouts and session results."""

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


DB_DIR = Path.home() / ".fencing-target"
DB_PATH = DB_DIR / "data.db"

_conn = None


def get_db():
    global _conn
    if _conn is None:
        DB_DIR.mkdir(parents=True, exist_ok=True)
        _conn = sqlite3.connect(str(DB_PATH))
        _conn.row_factory = sqlite3.Row
        _conn.execute("PRAGMA foreign_keys = ON")
        _create_tables(_conn)
    return _conn


def _create_tables(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS workouts (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            mode TEXT NOT NULL,
            duration REAL,
            touches INTEGER,
            rounds INTEGER,
            time_limit REAL,
            reset_time_min REAL NOT NULL,
            reset_time_max REAL NOT NULL,
            start_delay INTEGER,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            workout_id INTEGER REFERENCES workouts(id) ON DELETE SET NULL,
            timestamp TEXT NOT NULL,
            mode TEXT NOT NULL,
            duration REAL NOT NULL,
            left_count INTEGER,
            right_count INTEGER,
            attempts INTEGER,
            hits INTEGER,
            accuracy REAL,
            avg_time REAL,
            config_json TEXT NOT NULL
        );
    """)


def save_workout(name, config):
    """Save a workout config. Returns the new workout id."""
    db = get_db()
    cur = db.execute(
        """INSERT INTO workouts
           (name, mode, duration, touches, rounds, time_limit,
            reset_time_min, reset_time_max, start_delay, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, config.mode, config.duration, config.touches, config.rounds,
         config.time_limit, config.reset_time_min, config.reset_time_max,
         config.start_delay, _now()),
    )
    db.commit()
    return cur.lastrowid


def load_workouts():
    """Return all saved workouts as list of dicts with id, name, and config."""
    from fencing.config import SessionConfig

    db = get_db()
    rows = db.execute("SELECT * FROM workouts ORDER BY created_at").fetchall()
    result = []
    for row in rows:
        cfg = SessionConfig(
            mode=row["mode"],
            duration=row["duration"],
            touches=row["touches"],
            rounds=row["rounds"],
            time_limit=row["time_limit"],
            reset_time_min=row["reset_time_min"],
            reset_time_max=row["reset_time_max"],
            start_delay=row["start_delay"],
        )
        result.append({"id": row["id"], "name": row["name"], "config": cfg})
    return result


def delete_workout(workout_id):
    db = get_db()
    db.execute("DELETE FROM workouts WHERE id = ?", (workout_id,))
    db.commit()


def update_workout(workout_id, name, config):
    db = get_db()
    db.execute(
        """UPDATE workouts
           SET name=?, mode=?, duration=?, touches=?, rounds=?, time_limit=?,
               reset_time_min=?, reset_time_max=?, start_delay=?
           WHERE id=?""",
        (name, config.mode, config.duration, config.touches, config.rounds,
         config.time_limit, config.reset_time_min, config.reset_time_max,
         config.start_delay, workout_id),
    )
    db.commit()


def save_session(workout_id, config, results):
    """Save a completed session. Returns the new session id."""
    db = get_db()
    config_json = json.dumps(config.to_dict())
    cur = db.execute(
        """INSERT INTO sessions
           (workout_id, timestamp, mode, duration,
            left_count, right_count, attempts, hits, accuracy, avg_time,
            config_json)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (workout_id, _now(), results["mode"], results["duration"],
         results.get("left_count"), results.get("right_count"),
         results.get("attempts"), results.get("hits"),
         results.get("accuracy"), results.get("avg_time"),
         config_json),
    )
    db.commit()
    return cur.lastrowid


def _now():
    return datetime.now(timezone.utc).isoformat()
