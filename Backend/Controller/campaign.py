"""Status kampanye 30 hari: hari berjalan, bintang, dan jejak keputusan."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from Backend.Database.data.content_repository import DAYS


@dataclass
class Campaign:
    day: int = 1
    stars: Dict[int, int] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    pending: int = 0   # hari yang keputusannya belum dipilih

    @property
    def is_last_day(self) -> bool:
        return self.day == DAYS

    def average_stars(self) -> float:
        v = list(self.stars.values())
        return sum(v) / len(v) if v else 1.0

    def leaning(self) -> Tuple[str, str]:
        """(nama, kalimat) penutup berdasarkan keputusan; kosong bila tak ada keputusan."""
        if not self.tags:
            return "", ""
        sa = self.tags.count("sasha")
        da = len(self.tags) - sa
        if sa > da:
            return "Sasha", ("Hampir setiap keputusanmu mengutamakan keamanan lebih dulu. "
                             "Itu sikap defender sejati, walau warga kadang harus bersabar.")
        if da > sa:
            return "Pak Darma", ("Kamu selalu ingat bahwa di balik server ada warga yang butuh "
                                 "layanan. Itu yang membuat kota percaya pada SOC-nya.")
        return "Sasha dan Pak Darma", ("Kamu menyeimbangkan keamanan dan layanan warga. "
                                       "Itu yang paling sulit dalam pekerjaan ini.")
