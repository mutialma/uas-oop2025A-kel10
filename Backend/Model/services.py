"""Layanan kota dan jaringan yang menyusunnya."""
from __future__ import annotations

from typing import Dict, Iterator


class ServiceNode:
    """Layanan kota dengan kesehatan 0..100."""

    service_id = "service"
    name = "Layanan"

    def __init__(self, health: float = 100.0):
        self._health = float(health)

    @property
    def health(self) -> float:
        return self._health

    @property
    def status(self) -> str:
        if self._health > 60:
            return "sehat"
        return "terganggu" if self._health > 30 else "kritis"

    def take_damage(self, amount: float) -> None:
        if amount < 0:
            raise ValueError("kerusakan tidak boleh negatif")
        self._health = max(0.0, self._health - amount)

    def heal(self, amount: float) -> None:
        self._health = min(100.0, self._health + amount)

    def set_health(self, value: float) -> None:
        self._health = max(0.0, min(100.0, float(value)))


class PortalService(ServiceNode):
    service_id = "portal"
    name = "Portal Warga"


class DatabaseService(ServiceNode):
    service_id = "db"
    name = "DB Kependudukan"


class TrafficLightService(ServiceNode):
    service_id = "lamp"
    name = "Lampu Lalu Lintas"


class Network:
    """Kumpulan layanan; menghitung uptime gabungan."""

    def __init__(self):
        self._services: Dict[str, ServiceNode] = {
            s.service_id: s for s in (PortalService(), DatabaseService(), TrafficLightService())
        }

    def __getitem__(self, service_id: str) -> ServiceNode:
        return self._services[service_id]

    def __iter__(self) -> Iterator[ServiceNode]:
        return iter(self._services.values())

    @property
    def ids(self):
        return list(self._services)

    def uptime(self) -> int:
        vals = [s.health for s in self._services.values()]
        return round(sum(vals) / len(vals))

    def min_health(self) -> float:
        return min(s.health for s in self._services.values())

    def health_map(self) -> Dict[str, float]:
        return {k: s.health for k, s in self._services.items()}

    def restore(self, values: Dict[str, float]) -> None:
        for k, v in values.items():
            self._services[k].set_health(v)

    def heal_all(self, amount: float) -> None:
        for s in self._services.values():
            s.heal(amount)
