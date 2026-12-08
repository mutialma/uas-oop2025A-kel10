import hashlib
import hmac
import os


class PasswordHasher:
    """PBKDF2-HMAC-SHA256. Kata sandi tidak pernah disimpan dalam bentuk asli."""

    ITERATIONS = 200_000

    def new_salt(self) -> bytes:
        return os.urandom(16)

    def hash(self, password: str, salt: bytes) -> bytes:
        return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, self.ITERATIONS)

    def verify(self, password: str, salt: bytes, expected: bytes) -> bool:
        return hmac.compare_digest(self.hash(password, salt), expected)
