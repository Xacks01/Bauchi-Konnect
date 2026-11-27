"""Durable shared storage for the offline Vercel demo."""
from contextlib import contextmanager
import time

import psycopg
from psycopg.rows import dict_row

from server import Workspace, digest


class Database:
    def __init__(self, connection):
        self.connection = connection

    def execute(self, statement, params=()):
        return self.connection.execute(statement.replace("?", "%s"), params)


class PostgresWorkspace(Workspace):
    duplicate_error = psycopg.errors.UniqueViolation

    def __init__(self, database_url, officer_password, signing_key):
        super().__init__(database_url, officer_password, provider=None, budget=0, secure=True)
        self.signing_key = signing_key

    @contextmanager
    def connect(self):
        with psycopg.connect(self.db, row_factory=dict_row, connect_timeout=6, sslmode="require",
                             prepare_threshold=None) as connection:
            yield Database(connection)

    def init_schema(self):
        with self.connect() as db:
            db.execute("SELECT pg_advisory_xact_lock(738443729)")
            db.execute("""
                CREATE TABLE IF NOT EXISTS cases (
                    id TEXT PRIMARY KEY, token_hash TEXT UNIQUE NOT NULL, record TEXT NOT NULL,
                    rowid BIGINT GENERATED ALWAYS AS IDENTITY UNIQUE);
                CREATE TABLE IF NOT EXISTS used_reviews (fingerprint TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS events (
                    seq BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    case_id TEXT NOT NULL, occurred TEXT NOT NULL, actor TEXT NOT NULL, event TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, expires BIGINT);
                CREATE TABLE IF NOT EXISTS rate_limits (
                    identity TEXT NOT NULL, minute BIGINT NOT NULL, calls INTEGER NOT NULL,
                    PRIMARY KEY (identity, minute));
            """)

    def case_for_update(self, db, case_id):
        return db.execute("SELECT record FROM cases WHERE id=? FOR UPDATE", (case_id,)).fetchone()

    def allowed(self, identity, maximum):
        minute = int(time.time()) // 60
        key = digest(repr(identity))
        with self.connect() as db:
            db.execute("DELETE FROM rate_limits WHERE minute < ?", (minute - 2,))
            row = db.execute("""
                INSERT INTO rate_limits(identity, minute, calls) VALUES (?, ?, 1)
                ON CONFLICT(identity, minute) DO UPDATE SET calls=rate_limits.calls+1
                WHERE rate_limits.calls < ?
                RETURNING calls
            """, (key, minute, maximum)).fetchone()
        return row is not None
