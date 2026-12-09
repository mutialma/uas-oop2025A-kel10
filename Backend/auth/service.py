import re
from typing import Optional

from Frontend.exceptions import InvalidCredentialsError, InvalidInputError
from .account import Account
from .hasher import PasswordHasher
from .store import AccountStore

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")
MIN_PASSWORD = 6


class AuthService:
    def __init__(self, store: AccountStore, hasher: PasswordHasher = None):
        self._store = store
        self._hasher = hasher or PasswordHasher()

    def register(self, username: str, password: str, confirm: str) -> Account:
        username = username.strip()
        if not USERNAME_RE.match(username):
            raise InvalidInputError("Username 3-20 karakter: huruf, angka, atau garis bawah")
        if len(password) < MIN_PASSWORD:
            raise InvalidInputError(f"Kata sandi minimal {MIN_PASSWORD} karakter")
        if password != confirm:
            raise InvalidInputError("Konfirmasi kata sandi tidak sama")
        salt = self._hasher.new_salt()
        acc = Account(username, salt, self._hasher.hash(password, salt))
        self._store.add(acc)
        return acc

    def login(self, username: str, password: str) -> Account:
        acc = self._store.find(username.strip())
        # pesan sengaja sama agar tidak membocorkan username yang terdaftar
        if acc is None or not self._hasher.verify(password, acc.salt, acc.password_hash):
            raise InvalidCredentialsError("Username atau kata sandi salah")
        return acc

    def find_account(self, username: str) -> Optional[Account]:
        return self._store.find(username.strip()) if username.strip() else None
