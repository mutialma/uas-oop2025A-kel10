"""Hierarki exception khusus NETWATCH."""


class NetwatchError(Exception):
    """Kelas dasar semua kesalahan aplikasi."""


class InsufficientCreditsError(NetwatchError):
    """Security Credits tidak cukup untuk aksi yang diminta."""

    def __init__(self, needed: int, available: int):
        super().__init__(f"Credits kurang: butuh {needed}, tersedia {available}")
        self.needed = needed
        self.available = available


class InvalidActionError(NetwatchError):
    """Aksi tidak valid pada keadaan permainan saat ini."""


class MaxLevelError(InvalidActionError):
    """Pertahanan sudah berada di level maksimum."""


class ContentError(NetwatchError):
    """Berkas konten JSON hilang atau formatnya salah."""


class SaveFileError(NetwatchError):
    """Berkas atau basis data simpanan tidak dapat dibaca atau ditulis."""


class AuthError(NetwatchError):
    """Kesalahan pendaftaran atau login."""


class InvalidInputError(AuthError):
    """Username atau kata sandi tidak memenuhi aturan."""


class UsernameTakenError(AuthError):
    """Username sudah dipakai."""


class InvalidCredentialsError(AuthError):
    """Username atau kata sandi salah."""
