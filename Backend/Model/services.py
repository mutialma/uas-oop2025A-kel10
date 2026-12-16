"""Model layanan jaringan Kota Arunika (ServiceNode, turunannya, dan Network).

Hubungan antar-komponen (sesuai Panduan NETWATCH):
- GameSession mengurangi health layanan saat terjadi serangan dan memulihkannya saat pergantian hari/keputusan.
- HudPanel dan MapCanvas membaca nilai uptime, status, dan health_map() dari sesi untuk ditampilkan di UI.
"""
from __future__ import annotations  # Mengaktifkan evaluasi type hint tertunda (forward references)

from typing import Dict, Iterator   # Import tipe bantu Dict (kamus) dan Iterator (perulangan)


class ServiceNode:
    """Kelas dasar (parent) untuk setiap node layanan publik pada Arunika Grid.

    Menerapkan Encapsulation pada atribut `_health` agar hanya diubah lewat method tervalidasi.
    """

    service_id = "service"  # ID unik default layanan (di-override oleh kelas turunan)
    name = "Layanan"        # Nama tampilan default layanan di HUD/Peta/Analitik

    def __init__(self, health: float = 100.0):
        # Inisialisasi kondisi kesehatan awal layanan (default 100.0 = sehat penuh)
        self._health = float(health)

    @property
    def health(self) -> float:
        # Getter read-only untuk membaca nilai health saat ini (0.0 sampai 100.0)
        return self._health

    @property
    def status(self) -> str:
        # Menentukan kategori status layanan berdasarkan ambang batas health
        if self._health > 60:
            return "sehat"                                    # Health > 60: kondisi aman/sehat
        return "terganggu" if self._health > 30 else "kritis" # 31-60: terganggu, <= 30: kritis

    def take_damage(self, amount: float) -> None:
        # Mengurangi health layanan akibat serangan (dipanggil oleh GameSession saat tick)
        if amount < 0:
            raise ValueError("kerusakan tidak boleh negatif") # Validasi agar nilai damage tidak negatif
        self._health = max(0.0, self._health - amount)        # Batasi nilai minimum health agar tidak < 0.0

    def heal(self, amount: float) -> None:
        # Memulihkan health layanan (mis. saat lanjut hari atau efek keputusan cerita)
        self._health = min(100.0, self._health + amount)      # Batasi nilai maksimum health agar tidak > 100.0

    def set_health(self, value: float) -> None:
        # Menetapkan health secara langsung dalam rentang aman 0.0..100.0 (dipakai saat restore/reset)
        self._health = max(0.0, min(100.0, float(value)))


class PortalService(ServiceNode):
    """Turunan ServiceNode untuk layanan Portal Warga (Inheritance)."""

    service_id = "portal"       # Kunci ID layanan Portal Warga di Network & event target
    name = "Portal Warga"       # Nama tampilan pada MapCanvas & laporan Debrief


class DatabaseService(ServiceNode):
    """Turunan ServiceNode untuk layanan DB Kependudukan (Inheritance)."""

    service_id = "db"           # Kunci ID layanan Database di Network & event target
    name = "DB Kependudukan"    # Nama tampilan pada MapCanvas & laporan Debrief


class TrafficLightService(ServiceNode):
    """Turunan ServiceNode untuk layanan Lampu Lalu Lintas (Inheritance)."""

    service_id = "lamp"             # Kunci ID layanan Lampu Lalu Lintas di Network & event target
    name = "Lampu Lalu Lintas"      # Nama tampilan pada MapCanvas & laporan Debrief


class Network:
    """Representasi keseluruhan jaringan Arunika Grid yang memiliki ketiga ServiceNode (Composition)."""

    def __init__(self):
        # Menyimpan ketiga objek layanan dalam dictionary berindeks service_id ("portal", "db", "lamp")
        self._services: Dict[str, ServiceNode] = {
            s.service_id: s for s in (PortalService(), DatabaseService(), TrafficLightService())
        }

    def __getitem__(self, service_id: str) -> ServiceNode:
        # Mengizinkan akses node layanan dengan sintaks indeks: network["portal"]
        return self._services[service_id]

    def __iter__(self) -> Iterator[ServiceNode]:
        # Mengizinkan iterasi langsung terhadap semua objek ServiceNode: for node in network
        return iter(self._services.values())

    @property
    def ids(self):
        # Mengembalikan daftar seluruh service_id yang terdaftar di jaringan
        return list(self._services)

    def uptime(self) -> int:
        # Menghitung uptime kota sebagai rata-rata pembulatan health dari ketiga layanan (dibaca HudPanel)
        vals = [s.health for s in self._services.values()]
        return round(sum(vals) / len(vals))

    def min_health(self) -> float:
        # Mengembalikan nilai health terendah di antara semua layanan (dipakai evaluasi SLA/tantangan)
        return min(s.health for s in self._services.values())

    def health_map(self) -> Dict[str, float]:
        # Mengembalikan peta {service_id: health} untuk dibaca MapCanvas dan disimpan ke SaveData
        return {k: s.health for k, s in self._services.items()}

    def restore(self, values: Dict[str, float]) -> None:
        # Memulihkan health masing-masing layanan dari data simpanan/snapshot (dipakai saat resume/retry)
        for k, v in values.items():
            self._services[k].set_health(v)

    def heal_all(self, amount: float) -> None:
        # Memulihkan seluruh layanan sekaligus sejumlah `amount` (mis. saat pergantian hari/keputusan)
        for s in self._services.values():
            s.heal(amount)
