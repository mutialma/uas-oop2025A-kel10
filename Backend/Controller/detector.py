"""Sensor IDS: memutuskan kapan sebuah event muncul sebagai alert."""
from __future__ import annotations

import random
from typing import List


class ThreatDetector:
    MAX_ALERTS = 8

    def __init__(self, rng: random.Random):
        self._rng = rng
        self._alerts: List = []

    @property
    def alerts(self) -> List:
        return list(self._alerts)

    def clear(self) -> None:
        self._alerts = []

    def arm(self, event, t: int, defenses, sense: bool) -> None:
        """Tentukan apakah event ini akan terdeteksi, dan kapan."""
        event.detect_at = t + 1
        if event.hostile:
            event.will_detect = self._rng.random() < defenses.ids.detect_probability(sense)
        else:
            event.will_detect = defenses.ids.level >= 1 and self._rng.random() < 0.8

    def scan(self, event, t: int) -> bool:
        """True bila event baru saja terdeteksi pada detik ini."""
        if event.will_detect and not event.detected and t >= event.detect_at:
            event.mark_detected()
            self._alerts.insert(0, event)
            del self._alerts[self.MAX_ALERTS:]
            return True
        return False

    def find(self, event_id: int):
        return next((a for a in self._alerts if a.id == event_id), None)
