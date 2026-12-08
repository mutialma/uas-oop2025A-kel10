"""Anggaran Security Credits."""
from Frontend.exceptions import InsufficientCreditsError


class Treasury:
    def __init__(self, balance: int = 0):
        self._balance = int(balance)

    @property
    def balance(self) -> int:
        return self._balance

    def can_afford(self, amount: int) -> bool:
        return self._balance >= amount

    def add(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("gunakan spend() untuk mengurangi saldo")
        self._balance += int(amount)

    def spend(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("jumlah tidak boleh negatif")
        if amount > self._balance:
            raise InsufficientCreditsError(amount, self._balance)
        self._balance -= int(amount)

    def adjust(self, delta: int) -> None:
        """Perubahan dari keputusan cerita (boleh positif atau negatif, tidak di bawah nol)."""
        self._balance = max(0, self._balance + int(delta))

    def set(self, value: int) -> None:
        self._balance = max(0, int(value))
