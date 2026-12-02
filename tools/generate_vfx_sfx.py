"""Generate 16-bit WAV SFX for Boost BP charge tiers and 3D BREAK shatter."""

from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "assets" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
SAMPLE_RATE = 44100


def write_wav(filename: str, samples: list[float]) -> None:
    path = AUDIO_DIR / filename
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for s in samples:
            val = max(-1.0, min(1.0, s))
            frames.extend(struct.pack("<h", int(val * 32767.0)))
        wf.writeframes(bytes(frames))


def make_boost_charge(level: int) -> list[float]:
    dur = 0.24 + 0.05 * float(level)
    n = int(SAMPLE_RATE * dur)
    base_f = 340.0 + 110.0 * float(level)
    top_f = base_f * (1.55 + 0.15 * float(level))
    out: list[float] = []
    for i in range(n):
        t = float(i) / float(SAMPLE_RATE)
        u = float(i) / float(max(n - 1, 1))
        freq = base_f + (top_f - base_f) * (u ** 1.1)
        env = math.sin(min(1.0, u / 0.12) * math.pi * 0.5) * ((1.0 - u) ** 1.3)
        s = (
            0.55 * math.sin(math.tau * freq * t)
            + 0.30 * math.sin(math.tau * freq * 1.5 * t)
            + 0.18 * math.sin(math.tau * freq * 2.0 * t)
        )
        out.append(s * env * 0.65)
    return out


def make_break_shatter() -> list[float]:
    dur = 0.52
    n = int(SAMPLE_RATE * dur)
    rng = random.Random(2026)
    chimes = [1240.0, 1680.0, 2190.0, 2780.0]
    out: list[float] = []
    for i in range(n):
        t = float(i) / float(SAMPLE_RATE)
        u = float(i) / float(max(n - 1, 1))
        # Sub-bass punch + crisp glass/crystal crackle + harmonic bell ring
        punch_f = 135.0 * math.exp(-u * 10.0) + 42.0
        punch = math.sin(math.tau * punch_f * t) * math.exp(-u * 8.5) * 0.72
        crack = (rng.random() * 2.0 - 1.0) * math.exp(-u * 14.0) * 0.45
        shard_sum = 0.0
        for idx, cf in enumerate(chimes):
            delay = idx * 0.028
            if t >= delay:
                dt = t - delay
                shard_sum += math.sin(math.tau * cf * dt) * math.exp(-dt * 9.5) * 0.22
        out.append((punch + crack + shard_sum) * 0.78)
    return out


def main() -> None:
    write_wav("boost_charge_1.wav", make_boost_charge(1))
    write_wav("boost_charge_2.wav", make_boost_charge(2))
    write_wav("boost_charge_3.wav", make_boost_charge(3))
    write_wav("break_shatter_aaa.wav", make_break_shatter())
    print("[OK] Generated boost_charge_1..3.wav and break_shatter_aaa.wav in res://assets/audio/")


if __name__ == "__main__":
    main()
