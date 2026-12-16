"""Manajer audio ringan berbasis WAV prosedural + Windows MCI (tanpa dependensi eksternal)."""
from __future__ import annotations

import math
import os
import queue
import struct
import sys
import tempfile
import threading
import time
import wave
from pathlib import Path
from typing import Dict, List, Optional, Tuple

SAMPLE_RATE = 22050
_CACHE_DIR = Path(tempfile.gettempdir()) / "netwatch_sfx_v1"

try:
    import ctypes
    _MCI = ctypes.windll.winmm.mciSendStringW if sys.platform == "win32" else None
except Exception:
    _MCI = None


def _tone_samples(
    notes: List[Tuple[float, float, float]],
    wave_type: str = "sine",
    volume: float = 0.25,
) -> List[int]:
    """Bangun sampel PCM 16-bit dari daftar (freq_start, freq_end, dur_sec)."""
    out: List[int] = []
    for f0, f1, dur in notes:
        n = max(1, int(SAMPLE_RATE * dur))
        attack = max(1, int(n * 0.08))
        release = max(1, int(n * 0.25))
        phase = 0.0
        for i in range(n):
            t = i / n
            freq = f0 + (f1 - f0) * t
            phase += 2.0 * math.pi * freq / SAMPLE_RATE
            if wave_type == "tri":
                raw = 2.0 * abs(2.0 * ((phase / (2.0 * math.pi)) % 1.0) - 1.0) - 1.0
            elif wave_type == "soft_sq":
                raw = math.tanh(2.2 * math.sin(phase))
            else:
                raw = math.sin(phase) + 0.18 * math.sin(2.0 * phase)
            env = 1.0
            if i < attack:
                env = i / attack
            elif i > n - release:
                env = max(0.0, (n - i) / release)
            out.append(max(-32767, min(32767, int(32767 * volume * env * raw))))
    return out


def _bgm_samples(dur: float = 8.0, volume: float = 0.07) -> List[int]:
    """Pad ambient cyber gelap 8 detik yang mulus untuk diputar berulang."""
    n = int(SAMPLE_RATE * dur)
    chords = [
        (110.0, 164.81, 220.0, 261.63),  # Am
        (98.0, 146.83, 196.0, 246.94),   # G
        (87.31, 130.81, 174.61, 220.0),  # F
        (82.41, 123.47, 164.81, 246.94), # Em
    ]
    seg = n // len(chords)
    fade = int(SAMPLE_RATE * 0.25)
    out: List[int] = []
    for i in range(n):
        c_idx = min(len(chords) - 1, i // seg)
        local = i % seg
        t = i / SAMPLE_RATE
        lfo = 0.72 + 0.28 * math.sin(2.0 * math.pi * 0.5 * t)
        val = sum(math.sin(2.0 * math.pi * f * t) for f in chords[c_idx]) / len(chords[c_idx])
        env = 1.0
        if local < fade:
            env = 0.65 + 0.35 * (local / fade)
        elif local > seg - fade:
            env = 0.65 + 0.35 * ((seg - local) / fade)
        if i < fade:
            env *= i / fade
        elif i > n - fade:
            env *= (n - i) / fade
        out.append(max(-32767, min(32767, int(32767 * volume * lfo * env * val))))
    return out


def _write_wav(path: Path, samples: List[int]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))


class SoundManager:
    """Mengelola efek suara UI/game dan musik latar ambient."""

    def __init__(self):
        self.enabled = _MCI is not None and os.environ.get("NETWATCH_NO_SOUND") != "1"
        self.muted = False
        self._files: Dict[str, Path] = {}
        self._last_play: Dict[str, float] = {}
        self._sfx_idx = 0
        self._bgm_open = False
        self._bgm_active = False
        self._ready = False
        self._q: queue.Queue = queue.Queue()
        if self.enabled:
            self._worker = threading.Thread(target=self._loop, daemon=True)
            self._worker.start()
            # Pre-generate aset WAV di background saat startup agar klik pertama instan
            self._q.put(("init", None))

    def _loop(self) -> None:
        while True:
            cmd, arg = self._q.get()
            try:
                if cmd == "init":
                    self._ensure_assets()
                elif cmd == "play":
                    self._play_sync(arg)
                elif cmd == "start_bgm":
                    self._start_bgm_sync()
                elif cmd == "tick_bgm":
                    self._tick_bgm_sync()
                elif cmd == "stop_bgm":
                    self._stop_bgm_sync()
                elif cmd == "stop_all":
                    self._stop_all_sync()
            except Exception:
                pass

    def _ensure_assets(self) -> None:
        if self._ready or not self.enabled:
            return
        specs = {
            "click": lambda: _tone_samples([(780, 960, 0.035)], "sine", 0.12),
            "start_day": lambda: _tone_samples([(523, 523, 0.08), (659, 659, 0.08), (784, 784, 0.09), (1046, 1046, 0.16)], "tri", 0.22),
            "alert": lambda: _tone_samples([(880, 740, 0.08), (0, 0, 0.03), (880, 620, 0.10)], "soft_sq", 0.18),
            "block": lambda: _tone_samples([(920, 280, 0.09), (587, 880, 0.09)], "tri", 0.24),
            "false_block": lambda: _tone_samples([(230, 185, 0.14), (175, 140, 0.16)], "soft_sq", 0.22),
            "investigate": lambda: _tone_samples([(520, 780, 0.06), (780, 1040, 0.08)], "sine", 0.20),
            "buy": lambda: _tone_samples([(440, 440, 0.06), (554, 554, 0.06), (659, 880, 0.11)], "tri", 0.22),
            "attack": lambda: _tone_samples([(740, 1240, 0.07), (1180, 320, 0.14)], "soft_sq", 0.24),
            "terminal": lambda: _tone_samples([(587, 587, 0.07), (880, 880, 0.09), (659, 659, 0.11)], "soft_sq", 0.18),
            "term_ok": lambda: _tone_samples([(659, 659, 0.06), (988, 988, 0.11)], "tri", 0.20),
            "term_err": lambda: _tone_samples([(210, 155, 0.13)], "soft_sq", 0.20),
            "quiz_ok": lambda: _tone_samples([(523, 523, 0.07), (659, 659, 0.07), (784, 784, 0.08), (1046, 1046, 0.15)], "sine", 0.22),
            "quiz_bad": lambda: _tone_samples([(330, 262, 0.18)], "sine", 0.20),
            "win": lambda: _tone_samples([(523, 523, 0.09), (659, 659, 0.09), (784, 784, 0.10), (1046, 1046, 0.25)], "tri", 0.25),
            "fail": lambda: _tone_samples([(440, 330, 0.15), (330, 220, 0.18), (220, 130, 0.28)], "soft_sq", 0.22),
            "bgm": lambda: _bgm_samples(8.0, 0.07),
        }
        try:
            for name, builder in specs.items():
                p = _CACHE_DIR / f"{name}.wav"
                if not p.exists():
                    _write_wav(p, builder())
                self._files[name] = p
            self._ready = True
        except OSError:
            self.enabled = False

    @staticmethod
    def _send(cmd: str) -> str:
        if _MCI is None:
            return ""
        buf = ctypes.create_unicode_buffer(128)
        _MCI(cmd, buf, 127, None)
        return buf.value

    def play(self, name: str, cooldown: float = 0.04) -> None:
        """Putar efek suara secara asinkron tanpa memblokir thread UI."""
        if not self.enabled or self.muted:
            return
        now = time.monotonic()
        if now - self._last_play.get(name, 0.0) < cooldown:
            return
        self._last_play[name] = now
        self._q.put(("play", name))

    def _play_sync(self, name: str) -> None:
        self._ensure_assets()
        path = self._files.get(name)
        if not path:
            return
        self._sfx_idx = (self._sfx_idx + 1) % 4
        alias = f"nw_sfx_{self._sfx_idx}"
        self._send(f"close {alias}")
        self._send(f'open "{path}" type waveaudio alias {alias}')
        self._send(f"play {alias}")

    def start_bgm(self) -> None:
        if not self.enabled or self.muted:
            return
        self._bgm_active = True
        self._q.put(("start_bgm", None))

    def _start_bgm_sync(self) -> None:
        self._ensure_assets()
        path = self._files.get("bgm")
        if not path:
            return
        if not self._bgm_open:
            self._send(f'open "{path}" type waveaudio alias nw_bgm')
            self._bgm_open = True
        self._send("seek nw_bgm to start")
        self._send("play nw_bgm")

    def tick_bgm(self) -> None:
        """Pastikan musik latar ambient terus berulang saat aktif."""
        if not self.enabled or self.muted or not self._bgm_active:
            return
        self._q.put(("tick_bgm", None))

    def _tick_bgm_sync(self) -> None:
        if self._bgm_open and self._send("status nw_bgm mode").strip().lower() == "stopped":
            self._send("seek nw_bgm to start")
            self._send("play nw_bgm")

    def stop_bgm(self) -> None:
        self._bgm_active = False
        if self.enabled:
            self._q.put(("stop_bgm", None))

    def _stop_bgm_sync(self) -> None:
        if self._bgm_open:
            self._send("stop nw_bgm")
            self._send("close nw_bgm")
            self._bgm_open = False

    def stop_all(self) -> None:
        self._bgm_active = False
        if self.enabled:
            self._q.put(("stop_all", None))

    def _stop_all_sync(self) -> None:
        self._stop_bgm_sync()
        for i in range(4):
            self._send(f"close nw_sfx_{i}")

    def toggle_mute(self) -> bool:
        self.muted = not self.muted
        if self.muted:
            self.stop_bgm()
        else:
            self.start_bgm()
        return self.muted


sound = SoundManager()
