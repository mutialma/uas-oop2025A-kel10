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
