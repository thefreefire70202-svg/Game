"""SQLite persistence for local account labels and simulation history."""
from __future__ import annotations
import json
import sqlite3
from pathlib import Path
from typing import Any

DEFAULT_DB = Path.home() / ".guildbot" / "guildbot.sqlite3"

class Store:
    def __init__(self, path: str | Path = DEFAULT_DB):
        self.path = Path(path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS accounts (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              label TEXT NOT NULL UNIQUE,
              mode TEXT NOT NULL DEFAULT 'simulation',
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS runs (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              mode TEXT NOT NULL,
              players INTEGER NOT NULL,
              matches INTEGER NOT NULL,
              points INTEGER NOT NULL,
              details TEXT NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """)
    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db
    def add_account(self, label: str, mode: str = "simulation") -> int:
        label = label.strip()
        if not label or len(label) > 80:
            raise ValueError("Account label must contain 1–80 characters")
        if mode not in {"simulation", "real"}:
            raise ValueError("mode must be simulation or real")
        with self.connect() as db:
            cur = db.execute("INSERT INTO accounts(label, mode) VALUES (?, ?)", (label, mode))
            return int(cur.lastrowid)
    def accounts(self) -> list[dict[str, Any]]:
        with self.connect() as db:
            return [dict(r) for r in db.execute("SELECT id,label,mode,created_at FROM accounts ORDER BY id")]
    def save_run(self, mode: str, players: int, matches: int, points: int, details: dict[str, Any]) -> int:
        with self.connect() as db:
            cur = db.execute("INSERT INTO runs(mode,players,matches,points,details) VALUES (?,?,?,?,?)",
                             (mode, players, matches, points, json.dumps(details, sort_keys=True)))
            return int(cur.lastrowid)
    def recent_runs(self, limit: int = 10) -> list[dict[str, Any]]:
        with self.connect() as db:
            rows = db.execute("SELECT * FROM runs ORDER BY id DESC LIMIT ?", (limit,))
            return [dict(r) for r in rows]
