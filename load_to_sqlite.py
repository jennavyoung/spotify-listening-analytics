"""
spotify_etl.py
--------------
Loads Spotify extended streaming history JSON files into a local SQLite database.
Creates a clean `streams` table with derived time columns for analysis.
"""

import json
import sqlite3
import os
from pathlib import Path
from datetime import datetime

# ── Config ────────────────────────────────────────────────────────────────────
DATA_DIR = Path(__file__).parent / "data"
DB_PATH  = Path(__file__).parent / "spotify.db"

MUSIC_FILES = [
    "StreamingHistory_music_0.json",
    "StreamingHistory_music_1.json",
    "StreamingHistory_music_2.json",
]
# ──────────────────────────────────────────────────────────────────────────────


def load_json(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def create_schema(conn: sqlite3.Connection) -> None:
    conn.execute("DROP TABLE IF EXISTS streams")
    conn.execute("""
        CREATE TABLE streams (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            end_time    TEXT    NOT NULL,          -- raw ISO string
            artist      TEXT    NOT NULL,
            track       TEXT    NOT NULL,
            ms_played   INTEGER NOT NULL,

            -- derived columns (populated at insert time)
            date        TEXT,   -- YYYY-MM-DD
            year        INTEGER,
            month       INTEGER,
            week        INTEGER, -- ISO week number
            weekday     INTEGER, -- 0=Monday … 6=Sunday
            hour        INTEGER,
            minutes_played REAL,
            skipped     INTEGER  -- 1 if played < 30s, else 0
        )
    """)
    conn.commit()


def parse_record(raw: dict) -> tuple:
    dt = datetime.strptime(raw["endTime"], "%Y-%m-%d %H:%M")
    ms = int(raw["msPlayed"])
    return (
        raw["endTime"],
        raw["artistName"],
        raw["trackName"],
        ms,
        dt.strftime("%Y-%m-%d"),   # date
        dt.year,                   # year
        dt.month,                  # month
        int(dt.strftime("%W")),    # week (0-based Monday week)
        dt.weekday(),              # weekday
        dt.hour,                   # hour
        round(ms / 60_000, 4),     # minutes_played
        1 if ms < 30_000 else 0,   # skipped
    )


def ingest(conn: sqlite3.Connection, records: list[dict]) -> int:
    rows = [parse_record(r) for r in records]
    conn.executemany("""
        INSERT INTO streams
            (end_time, artist, track, ms_played,
             date, year, month, week, weekday, hour,
             minutes_played, skipped)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
    """, rows)
    conn.commit()
    return len(rows)


def add_indexes(conn: sqlite3.Connection) -> None:
    for col in ("date", "artist", "hour", "weekday", "month", "skipped"):
        conn.execute(f"CREATE INDEX IF NOT EXISTS idx_{col} ON streams({col})")
    conn.commit()


def main():
    print(f"Database → {DB_PATH}\n")
    conn = sqlite3.connect(DB_PATH)
    create_schema(conn)

    total = 0
    for fname in MUSIC_FILES:
        fpath = DATA_DIR / fname
        if not fpath.exists():
            print(f"  [SKIP] {fname} not found")
            continue
        records = load_json(fpath)
        n = ingest(conn, records)
        total += n
        print(f"  Loaded {n:>6,} rows  ← {fname}")

    add_indexes(conn)
    print(f"\n✓ Total rows inserted : {total:,}")

    # Quick sanity check
    cur = conn.execute("SELECT MIN(date), MAX(date), COUNT(*) FROM streams")
    mn, mx, cnt = cur.fetchone()
    print(f"  Date range          : {mn}  →  {mx}")
    print(f"  Confirmed row count : {cnt:,}")
    conn.close()


if __name__ == "__main__":
    main()
