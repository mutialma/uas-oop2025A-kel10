from dataclasses import dataclass


@dataclass(frozen=True)
class Account:
    username: str
    salt: bytes
    password_hash: bytes

    @property
    def save_name(self) -> str:
        """Nama aman untuk berkas simpanan pemain."""
        return self.username.lower()
