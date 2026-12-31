#!/usr/bin/env python3
"""GuildBot Test Account Lab — local-only account registration for our own sandbox.

This does NOT create Free Fire/Garena accounts and does not contact Garena.
It provides a real registration/login service so the GuildBot account pipeline
can be tested without touching third-party accounts.
"""
import argparse
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

DB_DEFAULT = Path.home() / ".guildbot" / "test_accounts.sqlite3"
ITERATIONS = 310_000
MAX_BODY = 16_384


def connect_db(path):
    path = Path(path).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE COLLATE NOCASE,
        salt BLOB NOT NULL,
        password_hash BLOB NOT NULL,
        created_at INTEGER NOT NULL
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS sessions (
        token_hash BLOB PRIMARY KEY,
        account_id INTEGER NOT NULL REFERENCES accounts(id),
        created_at INTEGER NOT NULL,
        expires_at INTEGER NOT NULL
    )""")
    db.commit()
    return db


def password_hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)


def json_bytes(value):
    return json.dumps(value, separators=(",", ":")).encode()


class Handler(BaseHTTPRequestHandler):
    db_path = DB_DEFAULT
    token_ttl = 86400

    def send_json(self, status, payload):
        body = json_bytes(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("Invalid Content-Length")
        if length < 1 or length > MAX_BODY:
            raise ValueError("Request body must be between 1 and 16384 bytes")
        data = json.loads(self.rfile.read(length))
        if not isinstance(data, dict):
            raise ValueError("JSON object required")
        return data

    def do_GET(self):
        route = urlparse(self.path).path
        if route == "/health":
            return self.send_json(200, {"ok": True, "service": "GuildBot Test Account Lab",
                                        "third_party_game_connected": False})
        if route == "/me":
            token = self.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            if not token:
                return self.send_json(401, {"error": "Bearer token required"})
            db = connect_db(self.db_path)
            row = db.execute("""SELECT a.id,a.username,a.created_at FROM sessions s
                JOIN accounts a ON a.id=s.account_id
                WHERE s.token_hash=? AND s.expires_at>?""",
                (hashlib.sha256(token.encode()).digest(), int(time.time()))).fetchone()
            db.close()
            if not row:
                return self.send_json(401, {"error": "Invalid or expired session"})
            return self.send_json(200, {"id": row[0], "username": row[1], "created_at": row[2]})
        return self.send_json(404, {"error": "Not found"})

    def do_POST(self):
        route = urlparse(self.path).path
        try:
            data = self.read_json()
            username = str(data.get("username", "")).strip()
            password = str(data.get("password", ""))
            if not (3 <= len(username) <= 24) or not username.replace("_", "").isalnum():
                return self.send_json(400, {"error": "Username must be 3-24 letters, digits or underscores"})
            if len(password) < 10 or len(password) > 128:
                return self.send_json(400, {"error": "Password must be 10-128 characters"})
            db = connect_db(self.db_path)
            if route == "/register":
                salt = secrets.token_bytes(16)
                digest = password_hash(password, salt)
                try:
                    cur = db.execute("INSERT INTO accounts(username,salt,password_hash,created_at) VALUES(?,?,?,?)",
                                     (username, salt, digest, int(time.time())))
                    db.commit()
                except sqlite3.IntegrityError:
                    db.close()
                    return self.send_json(409, {"error": "Username already exists"})
                account_id = cur.lastrowid
                db.close()
                return self.send_json(201, {"created": True, "account_id": account_id,
                                             "username": username,
                                             "notice": "Sandbox account only; not a Free Fire account"})
            if route == "/login":
                row = db.execute("SELECT id,salt,password_hash FROM accounts WHERE username=?",
                                 (username,)).fetchone()
                if not row or not hmac.compare_digest(password_hash(password, row[1]), row[2]):
                    db.close()
                    return self.send_json(401, {"error": "Invalid username or password"})
                token = secrets.token_urlsafe(32)
                now = int(time.time())
                db.execute("INSERT INTO sessions(token_hash,account_id,created_at,expires_at) VALUES(?,?,?,?)",
                           (hashlib.sha256(token.encode()).digest(), row[0], now, now + self.token_ttl))
                db.commit()
                db.close()
                return self.send_json(200, {"login": True, "access_token": token,
                                             "token_type": "Bearer", "expires_in": self.token_ttl})
            db.close()
            return self.send_json(404, {"error": "Not found"})
        except (ValueError, json.JSONDecodeError) as exc:
            return self.send_json(400, {"error": str(exc)})
        except Exception:
            return self.send_json(500, {"error": "Internal server error"})

    def log_message(self, fmt, *args):
        print("[HTTP]", fmt % args)


def main():
    parser = argparse.ArgumentParser(description="Local sandbox account server (not Free Fire)")
    parser.add_argument("--host", default="127.0.0.1", help="Defaults to localhost for safety")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--db", default=str(DB_DEFAULT))
    args = parser.parse_args()
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        parser.error("Remote binding is disabled in this test build; use localhost")
    if not 1 <= args.port <= 65535:
        parser.error("Port must be between 1 and 65535")
    Handler.db_path = Path(args.db)
    connect_db(Handler.db_path).close()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"GuildBot Test Account Lab: http://{args.host}:{args.port}")
    print("Local sandbox accounts only. No Garena/Free Fire connection.")
    print("Endpoints: POST /register, POST /login, GET /me, GET /health")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
