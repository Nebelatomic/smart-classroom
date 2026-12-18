"""SQLite-Speicher für die Langzeitdaten und die Einstellungen (Grenzwerte)."""

from __future__ import annotations

import json
import sqlite3
import threading
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from .analysis import Thresholds
from .models import Reading

SCHEMA = """
CREATE TABLE IF NOT EXISTS measurements (
    ts     INTEGER NOT NULL,   -- Unix-Zeit in Sekunden (UTC)
    sensor TEXT    NOT NULL,
    metric TEXT    NOT NULL,
    value  REAL    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_measurements_metric_ts ON measurements (metric, ts);
CREATE TABLE IF NOT EXISTS settings (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


class Storage:
    """Thread-sicherer Zugriff: der Messthread schreibt, der Webserver liest."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    def insert(self, readings: Iterable[Reading]) -> None:
        rows = [(r.ts, r.sensor, r.metric, r.value) for r in readings]
        if not rows:
            return
        with self._lock:
            self._conn.executemany(
                "INSERT INTO measurements (ts, sensor, metric, value) VALUES (?, ?, ?, ?)", rows
            )
            self._conn.commit()

    def series(
        self, metric: str, since: int, until: int | None = None
    ) -> list[tuple[int, str, float]]:
        """Liefert (ts, sensor, value) aller Messwerte einer Größe, zeitlich sortiert."""
        sql = "SELECT ts, sensor, value FROM measurements WHERE metric = ? AND ts >= ?"
        params: list[object] = [metric, since]
        if until is not None:
            sql += " AND ts <= ?"
            params.append(until)
        sql += " ORDER BY ts"
        with self._lock:
            rows = self._conn.execute(sql, params).fetchall()
        return [(int(ts), str(sensor), float(value)) for ts, sensor, value in rows]

    def purge_older_than(self, ts: int) -> int:
        with self._lock:
            cursor = self._conn.execute("DELETE FROM measurements WHERE ts < ?", (ts,))
            self._conn.commit()
            return cursor.rowcount

    def get_setting(self, key: str) -> str | None:
        with self._lock:
            row = self._conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row[0] if row else None

    def set_setting(self, key: str, value: str) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )
            self._conn.commit()

    def thresholds(self) -> Thresholds:
        raw = self.get_setting("thresholds")
        if not raw:
            return Thresholds()
        try:
            return Thresholds(**json.loads(raw))
        except (ValueError, TypeError):
            return Thresholds()

    def save_thresholds(self, th: Thresholds) -> None:
        self.set_setting("thresholds", json.dumps(asdict(th)))

    def close(self) -> None:
        with self._lock:
            self._conn.close()
