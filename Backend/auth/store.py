import os
import sqlite3
from abc import ABC, abstractmethod
from typing import Optional

from Frontend.exceptions import SaveFileError, UsernameTakenError
from .account import Account


class AccountStore(ABC):
    @abstractmethod
    def add(self, account: Account) -> None: ...

    @abstractmethod
    def find(self, username: str) -> Optional[Account]: ...


class SqliteAccountStore(AccountStore):
    def __init__(self, path):
        self._path = str(path)
        try:
            with sqlite3.connect(self._path) as c:
                c.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY COLLATE NOCASE, "
                          "salt BLOB NOT NULL, hash BLOB NOT NULL)")
        except sqlite3.Error as exc:
            raise SaveFileError(f"basis data akun tidak dapat dibuka: {exc}") from exc

    def add(self, account):
        try:
            with sqlite3.connect(self._path) as c:
                c.execute("INSERT INTO users(username, salt, hash) VALUES (?,?,?)",
                          (account.username, account.salt, account.password_hash))
        except sqlite3.IntegrityError as exc:
            raise UsernameTakenError("Username sudah dipakai") from exc

    def find(self, username):
        with sqlite3.connect(self._path) as c:
            row = c.execute("SELECT username, salt, hash FROM users WHERE username=?", (username,)).fetchone()
        return Account(row[0], row[1], row[2]) if row else None


class PostgresAccountStore(AccountStore):
    """Penyimpanan akun pemain (login & register) menggunakan PostgreSQL."""

    def __init__(self, dsn: str = None, **kwargs):
        try:
            import psycopg2
            from psycopg2 import errors as pg_errors
        except ImportError as exc:
            raise SaveFileError("psycopg2-binary belum terpasang") from exc

        self._pg = psycopg2
        self._unique_err = pg_errors.UniqueViolation
        if dsn:
            self._conn_args = (dsn,)
            self._conn_kw = {}
        elif kwargs:
            self._conn_args = ()
            self._conn_kw = kwargs
        else:
            env_dsn = os.getenv("NETWATCH_PG_DSN") or os.getenv("DATABASE_URL")
            if env_dsn:
                self._conn_args = (env_dsn,)
                self._conn_kw = {}
            else:
                self._conn_args = ()
                self._conn_kw = {
                    "host": os.getenv("PGHOST", "localhost"),
                    "port": int(os.getenv("PGPORT", "5432")),
                    "dbname": os.getenv("PGDATABASE", "netwatch"),
                    "user": os.getenv("PGUSER", "postgres"),
                    "password": os.getenv("PGPASSWORD", ""),
                }

        try:
            with self._connect() as c:
                with c.cursor() as cur:
                    cur.execute(
                        "CREATE TABLE IF NOT EXISTS users ("
                        "username TEXT PRIMARY KEY, "
                        "salt BYTEA NOT NULL, "
                        "hash BYTEA NOT NULL)"
                    )
                    cur.execute(
                        "CREATE UNIQUE INDEX IF NOT EXISTS users_username_lower_idx "
                        "ON users (LOWER(username))"
                    )
        except self._pg.Error as exc:
            raise SaveFileError(f"basis data akun PostgreSQL tidak dapat dibuka: {exc}") from exc

    def _connect(self):
        return self._pg.connect(*self._conn_args, **self._conn_kw)

    def add(self, account: Account) -> None:
        try:
            with self._connect() as c:
                with c.cursor() as cur:
                    cur.execute(
                        "INSERT INTO users(username, salt, hash) VALUES (%s, %s, %s)",
                        (account.username, account.salt, account.password_hash),
                    )
        except self._unique_err as exc:
            raise UsernameTakenError("Username sudah dipakai") from exc
        except self._pg.IntegrityError as exc:
            raise UsernameTakenError("Username sudah dipakai") from exc
        except self._pg.Error as exc:
            raise SaveFileError(f"gagal menyimpan akun ke PostgreSQL: {exc}") from exc

    def find(self, username: str) -> Optional[Account]:
        try:
            with self._connect() as c:
                with c.cursor() as cur:
                    cur.execute(
                        "SELECT username, salt, hash FROM users WHERE LOWER(username) = LOWER(%s)",
                        (username,),
                    )
                    row = cur.fetchone()
        except self._pg.Error as exc:
            raise SaveFileError(f"gagal membaca akun dari PostgreSQL: {exc}") from exc
        return Account(row[0], bytes(row[1]), bytes(row[2])) if row else None
