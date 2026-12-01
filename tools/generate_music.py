"""Procedural 16-bit polyphonic JRPG soundtrack generator (FFVI / Octopath inspired).

Synthesizes 7 seamless, measure-locked stereo 16-bit WAV tracks (44100 Hz)
normalized to ~-14 LUFS / -3 dBFS peak using circular tail wraparound
for click-free infinite loops in Godot 4 AudioStreamWAV.
"""

from __future__ import annotations

import math
import wave
from pathlib import Path
import numpy as np

SR: int = 44100
OUT_DIR: Path = Path(__file__).resolve().parent.parent / "assets" / "audio" / "music"


def midi_to_hz(note: float) -> float:
    return 440.0 * (2.0 ** ((note - 69.0) / 12.0))


def synth_instrument(
    freq: float,
    dur: float,
    inst: str,
    vel: float = 1.0,
) -> np.ndarray:
    """Render a stereo note buffer (with trailing release tail) for circular loop placement."""
    tail_map = {
        "flute": 0.14,
        "lead_brass": 0.18,
        "harp": 0.42,
        "lute": 0.28,
        "pad": 0.45,
        "bass": 0.08,
        "metal_arp": 0.25,
    }
    tail = tail_map.get(inst, 0.20)
    total_s = dur + tail
    n = max(64, int(round(total_s * SR)))
    t = np.arange(n, dtype=np.float32) / float(SR)
    n_hold = max(1, int(round(dur * SR)))

    # Amplitude envelope
    env = np.zeros(n, dtype=np.float32)
    if inst == "flute":
        att = min(int(0.055 * SR), max(1, n_hold // 3))
        rel = min(int(0.12 * SR), max(1, n - n_hold))
        env[:att] = np.linspace(0.0, 1.0, att, dtype=np.float32)
        env[att:n_hold] = 0.88 + 0.12 * np.exp(-3.0 * t[: max(0, n_hold - att)])
        if rel > 0:
            env[n_hold : n_hold + rel] = env[n_hold - 1] * np.linspace(1.0, 0.0, rel, dtype=np.float32)
        vib = 1.0 + 0.0055 * np.sin(2.0 * np.pi * 5.2 * t) * np.clip((t - 0.08) / 0.12, 0.0, 1.0)
        ph = 2.0 * np.pi * freq * np.cumsum(vib, dtype=np.float64) / float(SR)
        sig = (
            0.70 * np.sin(ph)
            + 0.22 * np.sin(2.0 * ph)
            + 0.08 * np.sin(3.0 * ph)
        ).astype(np.float32)
    elif inst == "lead_brass":
        att = min(int(0.022 * SR), max(1, n_hold // 4))
        rel = min(int(0.15 * SR), max(1, n - n_hold))
        env[:att] = np.linspace(0.0, 1.0, att, dtype=np.float32)
        env[att:n_hold] = 0.78 + 0.22 * np.exp(-5.0 * t[: max(0, n_hold - att)])
        if rel > 0:
            env[n_hold : n_hold + rel] = env[n_hold - 1] * np.linspace(1.0, 0.0, rel, dtype=np.float32)
        vib = 1.0 + 0.004 * np.sin(2.0 * np.pi * 5.8 * t) * np.clip((t - 0.06) / 0.10, 0.0, 1.0)
        ph = 2.0 * np.pi * freq * np.cumsum(vib, dtype=np.float64) / float(SR)
        # SNES warm brass / hero square-saw hybrid
        sig = (
            0.55 * np.sin(ph)
            + 0.30 * np.sin(2.0 * ph)
            + 0.18 * np.sin(3.0 * ph)
            + 0.10 * np.sin(4.0 * ph)
            + 0.06 * np.sin(5.0 * ph)
        ).astype(np.float32)
    elif inst in ("harp", "lute", "metal_arp"):
        att = min(int(0.006 * SR), n)
        decay_rate = 5.5 if inst == "harp" else (7.5 if inst == "lute" else 9.0)
        env = np.exp(-decay_rate * t).astype(np.float32)
        if att > 0:
            env[:att] *= np.linspace(0.0, 1.0, att, dtype=np.float32)
        ph = 2.0 * np.pi * freq * t
        if inst == "harp":
            sig = (0.72 * np.sin(ph) + 0.24 * np.sin(2.0 * ph) + 0.08 * np.sin(3.0 * ph)).astype(np.float32)
        elif inst == "lute":
            sig = (0.58 * np.sin(ph) + 0.32 * np.sin(2.0 * ph) + 0.16 * np.sin(3.0 * ph) + 0.07 * np.sin(4.0 * ph)).astype(np.float32)
        else:
            # Metallic bell-pluck for Magitek ruins
            sig = (0.55 * np.sin(ph) + 0.30 * np.sin(2.0 * ph) + 0.22 * np.sin(3.41 * ph)).astype(np.float32)
    elif inst == "pad":
        att = min(int(0.24 * SR), max(1, n_hold // 2))
        rel = min(int(0.40 * SR), max(1, n - n_hold))
        env[:att] = np.linspace(0.0, 1.0, att, dtype=np.float32)
        env[att:n_hold] = 1.0
        if rel > 0:
            env[n_hold : n_hold + rel] = np.linspace(1.0, 0.0, rel, dtype=np.float32)
        ph1 = 2.0 * np.pi * (freq * 0.997) * t
        ph2 = 2.0 * np.pi * (freq * 1.003) * t
        s1 = 0.65 * np.sin(ph1) + 0.22 * np.sin(2.0 * ph1) + 0.10 * np.sin(3.0 * ph1)
        s2 = 0.65 * np.sin(ph2) + 0.22 * np.sin(2.0 * ph2) + 0.10 * np.sin(3.0 * ph2)
        left = 0.55 * s1 + 0.45 * s2
        right = 0.45 * s1 + 0.55 * s2
        return np.stack([left * env * vel, right * env * vel], axis=1).astype(np.float32)
    elif inst == "bass":
        att = min(int(0.010 * SR), n)
        rel = min(int(0.060 * SR), max(1, n - n_hold))
        env[:n_hold] = np.exp(-1.6 * t[:n_hold])
        if att > 0:
            env[:att] *= np.linspace(0.0, 1.0, att, dtype=np.float32)
        if rel > 0:
            env[n_hold : n_hold + rel] = env[n_hold - 1] * np.linspace(1.0, 0.0, rel, dtype=np.float32)
        ph = 2.0 * np.pi * freq * t
        sig = (0.76 * np.sin(ph) + 0.24 * np.sin(2.0 * ph) + 0.08 * np.sin(3.0 * ph)).astype(np.float32)
    else:
        sig = np.sin(2.0 * np.pi * freq * t).astype(np.float32)
        env[:] = np.exp(-4.0 * t).astype(np.float32)

    mono = (sig * env * vel).astype(np.float32)
    return np.stack([mono, mono], axis=1)


def synth_drum(kind: str, vel: float = 1.0, rng: np.random.Generator | None = None) -> np.ndarray:
    if rng is None:
        rng = np.random.default_rng(42)
    if kind == "kick":
        n = int(0.18 * SR)
        t = np.arange(n, dtype=np.float32) / float(SR)
        f = 46.0 + 95.0 * np.exp(-36.0 * t)
        ph = 2.0 * np.pi * np.cumsum(f, dtype=np.float64) / float(SR)
        env = np.exp(-18.0 * t).astype(np.float32)
        mono = (np.sin(ph).astype(np.float32) * env * vel).astype(np.float32)
        return np.stack([mono, mono], axis=1)
    if kind == "snare":
        n = int(0.15 * SR)
        t = np.arange(n, dtype=np.float32) / float(SR)
        noise = rng.uniform(-1.0, 1.0, n).astype(np.float32)
        # Gentle simple band-smoothing to avoid harsh hiss
        noise = 0.5 * noise + 0.5 * np.roll(noise, 1)
        body = np.sin(2.0 * np.pi * 185.0 * t) * np.exp(-26.0 * t)
        mono = ((0.55 * noise * np.exp(-22.0 * t) + 0.45 * body) * vel).astype(np.float32)
        return np.stack([mono, mono], axis=1)
    if kind == "hat":
        n = int(0.055 * SR)
        t = np.arange(n, dtype=np.float32) / float(SR)
        noise = rng.uniform(-1.0, 1.0, n).astype(np.float32)
        hp = noise - np.roll(noise, 1)
        mono = (0.45 * hp * np.exp(-55.0 * t) * vel).astype(np.float32)
        return np.stack([mono, mono], axis=1)
    if kind == "tom":
        n = int(0.22 * SR)
        t = np.arange(n, dtype=np.float32) / float(SR)
        f = 78.0 + 55.0 * np.exp(-22.0 * t)
        ph = 2.0 * np.pi * np.cumsum(f, dtype=np.float64) / float(SR)
        mono = (np.sin(ph).astype(np.float32) * np.exp(-14.0 * t) * vel).astype(np.float32)
        return np.stack([mono, mono], axis=1)
    return np.zeros((64, 2), dtype=np.float32)


def add_circular(buf: np.ndarray, start_beat: float, spb: float, clip: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
    """Mix stereo clip into circular loop buffer with pan (-1..+1)."""
    n_total = buf.shape[0]
    start_idx = int(round(start_beat * spb * SR)) % n_total
    pan_l = math.cos((pan + 1.0) * math.pi * 0.25) * gain
    pan_r = math.sin((pan + 1.0) * math.pi * 0.25) * gain

    scaled = np.empty_like(clip)
    scaled[:, 0] = clip[:, 0] * pan_l
    scaled[:, 1] = clip[:, 1] * pan_r

    m = scaled.shape[0]
    if start_idx + m <= n_total:
        buf[start_idx : start_idx + m] += scaled
    else:
        first = n_total - start_idx
        buf[start_idx:] += scaled[:first]
        rem = m - first
        if rem <= n_total:
            buf[:rem] += scaled[first:]
        else:
            buf[:] += scaled[first : first + n_total]


def apply_subtle_stereo_delay(buf: np.ndarray, spb: float, wet: float = 0.14) -> np.ndarray:
    """Wraparound dotted-eighth stereo echo that preserves seamless loop boundaries."""
    d_l = int(round(0.75 * spb * SR))
    d_r = int(round(0.50 * spb * SR))
    out = buf.copy()
    out[:, 0] += wet * np.roll(buf[:, 1], d_l)
    out[:, 1] += wet * np.roll(buf[:, 0], d_r)
    return out


def finalize_and_write(path: Path, buf: np.ndarray, target_rms_db: float = -15.5, peak_ceiling_db: float = -3.0) -> tuple[float, float]:
    """Soft-saturate, normalize near -14/-15 LUFS & cap peaks <= -3 dBFS, write 16-bit stereo WAV."""
    rms = float(np.sqrt(np.mean(buf ** 2)) + 1e-9)
    desired_rms = 10.0 ** (target_rms_db / 20.0)
    gain = desired_rms / rms
    peak_limit = 10.0 ** (peak_ceiling_db / 20.0)
    max_after = float(np.max(np.abs(buf))) * gain
    if max_after > peak_limit:
        # Soft-compress transients gently or scale down slightly so peak stays <= -3 dBFS
        buf = np.tanh(buf * (gain * 0.85)) * (peak_limit / np.tanh(0.85 * max_after / gain + 1e-6))
    else:
        buf = buf * gain

    peak = float(np.max(np.abs(buf)))
    if peak > peak_limit:
        buf = buf * (peak_limit / peak)
    peak_db = 20.0 * math.log10(max(float(np.max(np.abs(buf))), 1e-9))
    rms_db = 20.0 * math.log10(max(float(np.sqrt(np.mean(buf ** 2))), 1e-9))

    pcm = np.clip(buf * 32767.0, -32768.0, 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return rms_db, peak_db


def chord_notes(root: int, quality: str) -> list[int]:
    if quality == "m":
        return [root, root + 3, root + 7]
    if quality == "m7":
        return [root, root + 3, root + 7, root + 10]
    if quality == "maj7":
        return [root, root + 4, root + 7, root + 11]
    if quality == "dim":
        return [root, root + 3, root + 6]
    if quality == "sus4":
        return [root, root + 5, root + 7]
    return [root, root + 4, root + 7]


def build_title(rng: np.random.Generator) -> np.ndarray:
    """84 BPM, 12 bars (48 beats, ~34.3s), lyrical D minor nostalgic harp + flute + pads."""
    bpm = 84.0
    spb = 60.0 / bpm
    bars = 12
    buf = np.zeros((int(round(bars * 4 * spb * SR)), 2), dtype=np.float32)

    # Progression: Dm | Bbmaj7 | C | Am7 | Dm | Gm7 | Bb | A7sus4->A | ...
    prog = [
        (50, "m"), (46, "maj7"), (48, "M"), (45, "m7"),
        (50, "m"), (43, "m7"), (46, "M"), (45, "M"),
        (46, "maj7"), (48, "M"), (50, "m"), (45, "M"),
    ]
    arp_pat = [0, 1, 2, 1, 0, 2, 1, 2]
    for bar, (rt, q) in enumerate(prog):
        b0 = bar * 4.0
        cn = chord_notes(rt, q)
        add_circular(buf, b0, spb, synth_instrument(midi_to_hz(rt - 12), 3.6, "bass", 0.72), pan=0.0, gain=0.48)
        for v in cn:
            add_circular(buf, b0, spb, synth_instrument(midi_to_hz(v + 12), 3.7, "pad", 0.35), pan=-0.15, gain=0.22)
        for step in range(8):
            note = cn[arp_pat[step]] + (12 if step % 4 == 2 else 0)
            add_circular(buf, b0 + step * 0.5, spb, synth_instrument(midi_to_hz(note + 12), 0.45, "harp", 0.65), pan=-0.35 + (step % 2) * 0.7, gain=0.34)

    # Expressive melody across bars 2..11 (MIDI D5=74, E5=76, F5=77, G5=79, A5=81, Bb5=82, C6=84)
    melody = [
        (8.0, 74, 1.5), (9.5, 76, 0.5), (10.0, 77, 1.5), (11.5, 81, 0.5),
        (12.0, 79, 2.0), (14.0, 77, 1.0), (15.0, 76, 1.0),
        (16.0, 74, 2.5), (18.5, 72, 0.5), (19.0, 74, 1.0),
        (20.0, 77, 1.5), (21.5, 79, 0.5), (22.0, 76, 2.0),
        (24.0, 81, 1.5), (25.5, 79, 0.5), (26.0, 77, 1.5), (27.5, 76, 0.5),
        (28.0, 74, 2.0), (30.0, 76, 1.0), (31.0, 77, 1.0),
        (32.0, 82, 1.5), (33.5, 81, 0.5), (34.0, 79, 2.0),
        (36.0, 77, 1.5), (37.5, 76, 0.5), (38.0, 79, 1.0), (39.0, 77, 1.0),
        (40.0, 74, 3.0), (43.0, 72, 1.0),
        (44.0, 76, 3.0),
    ]
    for st, nt, dur in melody:
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt), dur * spb * 0.92, "flute", 0.85), pan=0.08, gain=0.52)

    return apply_subtle_stereo_delay(buf, spb, 0.16)


def build_village(rng: np.random.Generator) -> np.ndarray:
    """96 BPM, 12 bars (48 beats = 30.0s), warm rainy town theme (C Dorian / G minor feel)."""
    bpm = 96.0
    spb = 60.0 / bpm
    bars = 12
    buf = np.zeros((int(round(bars * 4 * spb * SR)), 2), dtype=np.float32)

    prog = [
        (48, "m7"), (43, "m7"), (46, "maj7"), (43, "m7"),
        (48, "m7"), (53, "M"), (46, "M"), (43, "m7"),
        (51, "maj7"), (53, "M"), (50, "m7"), (43, "m7"),
    ]
    for bar, (rt, q) in enumerate(prog):
        b0 = bar * 4.0
        cn = chord_notes(rt, q)
        add_circular(buf, b0, spb, synth_instrument(midi_to_hz(rt - 12), 1.8 * spb, "bass", 0.72), gain=0.45)
        add_circular(buf, b0 + 2.0, spb, synth_instrument(midi_to_hz(rt - 5), 1.6 * spb, "bass", 0.62), gain=0.40)
        for v in cn[:3]:
            add_circular(buf, b0, spb, synth_instrument(midi_to_hz(v + 12), 3.6 * spb, "pad", 0.28), pan=0.18, gain=0.18)
        for step in range(8):
            n_idx = [0, 1, 2, 3 % len(cn), 2, 1, 0, 2][step]
            add_circular(buf, b0 + step * 0.5, spb, synth_instrument(midi_to_hz(cn[n_idx] + 12), 0.42, "harp", 0.58), pan=-0.38 if step % 2 == 0 else 0.38, gain=0.32)
        # Gentle town shaker/brush pulse
        for b in range(4):
            add_circular(buf, b0 + b + 0.5, spb, synth_drum("hat", 0.25, rng), pan=0.25, gain=0.18)

    mel = [
        (0.0, 72, 1.5), (1.5, 74, 0.5), (2.0, 75, 1.5), (3.5, 74, 0.5),
        (4.0, 79, 2.0), (6.0, 77, 1.0), (7.0, 75, 1.0),
        (8.0, 74, 1.5), (9.5, 75, 0.5), (10.0, 74, 1.0), (11.0, 72, 1.0),
        (12.0, 70, 3.0),
        (16.0, 72, 1.0), (17.0, 75, 1.0), (18.0, 79, 1.5), (19.5, 77, 0.5),
        (20.0, 81, 2.0), (22.0, 79, 1.0), (23.0, 77, 1.0),
        (24.0, 75, 1.5), (25.5, 74, 0.5), (26.0, 72, 2.0),
        (28.0, 74, 3.0),
        (32.0, 79, 1.5), (33.5, 77, 0.5), (34.0, 75, 1.5), (35.5, 74, 0.5),
        (36.0, 77, 2.0), (38.0, 75, 1.0), (39.0, 74, 1.0),
        (40.0, 72, 1.5), (41.5, 74, 0.5), (42.0, 75, 1.0), (43.0, 74, 1.0),
        (44.0, 72, 3.2),
    ]
    for st, nt, dur in mel:
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt), dur * spb * 0.90, "flute", 0.85), pan=-0.06, gain=0.52)

    return apply_subtle_stereo_delay(buf, spb, 0.14)


def build_interior(rng: np.random.Generator) -> np.ndarray:
    """104 BPM, 12 bars (~27.7s), cozy tavern / library lute waltz/4-4 motif (G major)."""
    bpm = 104.0
    spb = 60.0 / bpm
    bars = 12
    buf = np.zeros((int(round(bars * 4 * spb * SR)), 2), dtype=np.float32)

    prog = [
        (55, "M"), (50, "M"), (52, "m7"), (47, "m"),
        (48, "maj7"), (55, "M"), (45, "m7"), (50, "sus4"),
        (55, "M"), (52, "m"), (48, "M"), (50, "M"),
    ]
    for bar, (rt, q) in enumerate(prog):
        b0 = bar * 4.0
        cn = chord_notes(rt, q)
        add_circular(buf, b0, spb, synth_instrument(midi_to_hz(rt - 12), 1.8 * spb, "bass", 0.65), gain=0.42)
        add_circular(buf, b0 + 2.0, spb, synth_instrument(midi_to_hz(rt - 5), 1.6 * spb, "bass", 0.55), gain=0.36)
        for step in range(8):
            v = cn[[0, 2, 1, 2, 0, 2, 1, 2][step]]
            add_circular(buf, b0 + step * 0.5, spb, synth_instrument(midi_to_hz(v + 12), 0.36, "lute", 0.62), pan=-0.30 if step % 2 == 0 else 0.30, gain=0.36)

    mel = [
        (0.0, 79, 1.0), (1.0, 78, 0.5), (1.5, 79, 0.5), (2.0, 83, 1.5), (3.5, 81, 0.5),
        (4.0, 78, 2.0), (6.0, 76, 1.0), (7.0, 74, 1.0),
        (8.0, 76, 1.5), (9.5, 78, 0.5), (10.0, 79, 1.5), (11.5, 76, 0.5),
        (12.0, 74, 3.0),
        (16.0, 72, 1.0), (17.0, 74, 1.0), (18.0, 76, 1.5), (19.5, 79, 0.5),
        (20.0, 78, 1.5), (21.5, 79, 0.5), (22.0, 83, 2.0),
        (24.0, 81, 1.5), (25.5, 79, 0.5), (26.0, 78, 1.0), (27.0, 76, 1.0),
        (28.0, 74, 3.2),
        (32.0, 79, 1.5), (33.5, 81, 0.5), (34.0, 83, 1.5), (35.5, 81, 0.5),
        (36.0, 79, 2.0), (38.0, 76, 1.0), (39.0, 78, 1.0),
        (40.0, 79, 1.5), (41.5, 76, 0.5), (42.0, 74, 2.0),
        (44.0, 74, 2.0), (46.0, 78, 2.0),
    ]
    for st, nt, dur in mel:
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt), dur * spb * 0.85, "lute", 0.82), pan=0.12, gain=0.48)

    return apply_subtle_stereo_delay(buf, spb, 0.12)


def build_ruins(rng: np.random.Generator) -> np.ndarray:
    """112 BPM, 12 bars (~25.7s), steampunk Magitek tension (F# Phrygian/minor pulsing)."""
    bpm = 112.0
    spb = 60.0 / bpm
    bars = 12
    buf = np.zeros((int(round(bars * 4 * spb * SR)), 2), dtype=np.float32)

    roots = [42, 42, 43, 40, 42, 42, 45, 43, 42, 43, 45, 41]
    for bar, rt in enumerate(roots):
        b0 = bar * 4.0
        for step in range(8):
            bnote = rt - 12 if step % 2 == 0 else rt
            add_circular(buf, b0 + step * 0.5, spb, synth_instrument(midi_to_hz(bnote), 0.36 * spb, "bass", 0.78), gain=0.48)
            arp_notes = [rt + 12, rt + 19, rt + 24, rt + 15]
            an = arp_notes[step % 4]
            add_circular(buf, b0 + step * 0.5, spb, synth_instrument(midi_to_hz(an), 0.32 * spb, "metal_arp", 0.58), pan=-0.42 if step % 2 == 0 else 0.42, gain=0.28)
        for v in chord_notes(rt, "m"):
            add_circular(buf, b0, spb, synth_instrument(midi_to_hz(v + 12), 3.6 * spb, "pad", 0.32), gain=0.20)
        # Mechanical clockwork tick
        add_circular(buf, b0, spb, synth_drum("kick", 0.48, rng), gain=0.35)
        add_circular(buf, b0 + 2.0, spb, synth_drum("tom", 0.45, rng), pan=-0.25, gain=0.30)
        for h in range(8):
            add_circular(buf, b0 + h * 0.5, spb, synth_drum("hat", 0.25 if h % 2 == 0 else 0.14, rng), pan=0.2, gain=0.20)

    eerie_mel = [
        (4.0, 78, 1.5), (5.5, 79, 0.5), (6.0, 81, 2.0),
        (8.0, 79, 1.5), (9.5, 78, 0.5), (10.0, 75, 2.0),
        (20.0, 81, 1.5), (21.5, 82, 0.5), (22.0, 85, 2.0),
        (24.0, 82, 1.5), (25.5, 81, 0.5), (26.0, 78, 2.0),
        (36.0, 78, 1.5), (37.5, 79, 0.5), (38.0, 76, 2.0),
        (40.0, 78, 3.0),
    ]
    for st, nt, dur in eerie_mel:
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt), dur * spb * 0.90, "flute", 0.78), pan=-0.10, gain=0.45)

    return apply_subtle_stereo_delay(buf, spb, 0.18)


def build_battle(rng: np.random.Generator) -> np.ndarray:
    """148 BPM, 16 bars (64 beats, ~25.9s), energetic SNES JRPG battle theme (E minor)."""
    bpm = 148.0
    spb = 60.0 / bpm
    bars = 16
    buf = np.zeros((int(round(bars * 4 * spb * SR)), 2), dtype=np.float32)

    roots = [
        40, 40, 43, 45, 48, 47, 45, 47,
        40, 40, 43, 45, 48, 50, 47, 47,
    ]
    for bar, rt in enumerate(roots):
        b0 = bar * 4.0
        # Galloping bassline
        for sub in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]:
            bn = rt - 12 if sub in (0.0, 1.5, 3.0) else rt
            add_circular(buf, b0 + sub, spb, synth_instrument(midi_to_hz(bn), 0.38 * spb, "bass", 0.85), gain=0.48)
        # Fast arpeggio backing
        cn = chord_notes(rt, "m" if rt in (40, 45, 47) else "M")
        for step in range(8):
            n = cn[step % 3] + 12
            add_circular(buf, b0 + step * 0.5, spb, synth_instrument(midi_to_hz(n), 0.35 * spb, "lute", 0.52), pan=0.40 if step % 2 == 0 else -0.40, gain=0.25)
        # Punchy JRPG drums
        for d_beat in [0.0, 1.5, 2.0]:
            add_circular(buf, b0 + d_beat, spb, synth_drum("kick", 0.75, rng), gain=0.42)
        for s_beat in [1.0, 3.0]:
            add_circular(buf, b0 + s_beat, spb, synth_drum("snare", 0.65, rng), gain=0.35)
        for h in range(8):
            add_circular(buf, b0 + h * 0.5, spb, synth_drum("hat", 0.32 if h % 2 == 0 else 0.18, rng), pan=0.15, gain=0.24)

    mel = [
        (0.0, 76, 0.75), (0.75, 79, 0.75), (1.5, 83, 1.5), (3.0, 81, 1.0),
        (4.0, 79, 1.0), (5.0, 78, 1.0), (6.0, 76, 2.0),
        (8.0, 79, 0.75), (8.75, 81, 0.75), (9.5, 83, 1.5), (11.0, 86, 1.0),
        (12.0, 84, 2.0), (14.0, 83, 1.0), (15.0, 81, 1.0),
        (16.0, 84, 1.5), (17.5, 83, 0.5), (18.0, 81, 1.5), (19.5, 79, 0.5),
        (20.0, 83, 2.0), (22.0, 79, 1.0), (23.0, 78, 1.0),
        (24.0, 76, 1.5), (25.5, 78, 0.5), (26.0, 79, 1.0), (27.0, 81, 1.0),
        (28.0, 83, 3.5),
        # Second phrase (bars 8..15)
        (32.0, 88, 1.5), (33.5, 86, 0.5), (34.0, 83, 1.5), (35.5, 81, 0.5),
        (36.0, 83, 2.0), (38.0, 79, 1.0), (39.0, 81, 1.0),
        (40.0, 83, 1.5), (41.5, 84, 0.5), (42.0, 86, 1.5), (43.5, 88, 0.5),
        (44.0, 86, 2.0), (46.0, 83, 1.0), (47.0, 81, 1.0),
        (48.0, 84, 1.5), (49.5, 86, 0.5), (50.0, 88, 1.5), (51.5, 86, 0.5),
        (52.0, 84, 2.0), (54.0, 83, 2.0),
        (56.0, 81, 1.0), (57.0, 83, 1.0), (58.0, 78, 2.0),
        (60.0, 79, 1.5), (61.5, 78, 0.5), (62.0, 76, 2.0),
    ]
    for st, nt, dur in mel:
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt), dur * spb * 0.88, "lead_brass", 0.90), pan=-0.05, gain=0.52)

    return apply_subtle_stereo_delay(buf, spb, 0.14)


def build_boss(rng: np.random.Generator) -> np.ndarray:
    """156 BPM, 16 bars (64 beats, ~24.6s), dramatic orchestral boss theme (C# minor)."""
    bpm = 156.0
    spb = 60.0 / bpm
    bars = 16
    buf = np.zeros((int(round(bars * 4 * spb * SR)), 2), dtype=np.float32)

    roots = [
        37, 37, 38, 37, 40, 42, 44, 44,
        37, 37, 45, 44, 42, 40, 38, 44,
    ]
    for bar, rt in enumerate(roots):
        b0 = bar * 4.0
        for sub in range(8):
            bn = rt if sub % 2 == 0 else rt + 7
            add_circular(buf, b0 + sub * 0.5, spb, synth_instrument(midi_to_hz(bn), 0.35 * spb, "bass", 0.90), gain=0.50)
        for v in chord_notes(rt, "m"):
            add_circular(buf, b0, spb, synth_instrument(midi_to_hz(v + 24), 3.6 * spb, "pad", 0.45), gain=0.24)
        for d_beat in [0.0, 0.5, 1.5, 2.0, 2.5]:
            add_circular(buf, b0 + d_beat, spb, synth_drum("kick", 0.82, rng), gain=0.45)
        for s_beat in [1.0, 3.0]:
            add_circular(buf, b0 + s_beat, spb, synth_drum("snare", 0.72, rng), gain=0.38)
        if bar % 4 == 3:
            add_circular(buf, b0 + 3.25, spb, synth_drum("tom", 0.72, rng), pan=-0.35, gain=0.35)
            add_circular(buf, b0 + 3.65, spb, synth_drum("tom", 0.75, rng), pan=0.35, gain=0.35)

    mel = [
        (0.0, 73, 1.5), (1.5, 74, 0.5), (2.0, 76, 1.0), (3.0, 80, 1.0),
        (4.0, 79, 2.0), (6.0, 76, 1.0), (7.0, 74, 1.0),
        (8.0, 73, 1.5), (9.5, 76, 0.5), (10.0, 80, 1.5), (11.5, 81, 0.5),
        (12.0, 80, 2.0), (14.0, 78, 1.0), (15.0, 76, 1.0),
        (16.0, 81, 1.5), (17.5, 80, 0.5), (18.0, 78, 1.5), (19.5, 76, 0.5),
        (20.0, 78, 2.0), (22.0, 80, 1.0), (23.0, 81, 1.0),
        (24.0, 80, 3.0), (28.0, 79, 1.5), (29.5, 80, 0.5), (30.0, 85, 2.0),
        (32.0, 85, 1.5), (33.5, 84, 0.5), (34.0, 81, 1.5), (35.5, 80, 0.5),
        (36.0, 81, 2.0), (38.0, 80, 1.0), (39.0, 78, 1.0),
        (40.0, 85, 1.5), (41.5, 83, 0.5), (42.0, 81, 1.5), (43.5, 80, 0.5),
        (44.0, 80, 2.0), (46.0, 76, 2.0),
        (48.0, 78, 1.5), (49.5, 80, 0.5), (50.0, 81, 1.5), (51.5, 83, 0.5),
        (52.0, 85, 2.0), (54.0, 84, 2.0),
        (56.0, 81, 1.5), (57.5, 80, 0.5), (58.0, 79, 2.0), (60.0, 80, 3.5),
    ]
    for st, nt, dur in mel:
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt), dur * spb * 0.90, "lead_brass", 0.95), pan=0.0, gain=0.54)
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt - 12), dur * spb * 0.90, "lead_brass", 0.55), pan=0.22, gain=0.24)

    return apply_subtle_stereo_delay(buf, spb, 0.14)


def build_victory(rng: np.random.Generator) -> np.ndarray:
    """132 BPM, 8 bars (32 beats, ~14.5s), bright triumphant JRPG victory fanfare + groove loop (C major)."""
    bpm = 132.0
    spb = 60.0 / bpm
    bars = 8
    buf = np.zeros((int(round(bars * 4 * spb * SR)), 2), dtype=np.float32)

    prog = [
        (48, "M"), (45, "m"), (41, "M"), (43, "M"),
        (48, "M"), (45, "m"), (43, "sus4"), (48, "M"),
    ]
    for bar, (rt, q) in enumerate(prog):
        b0 = bar * 4.0
        cn = chord_notes(rt, q)
        for step in range(8):
            add_circular(buf, b0 + step * 0.5, spb, synth_instrument(midi_to_hz(cn[step % 3] + 12), 0.42 * spb, "harp", 0.65), pan=-0.35 if step % 2 == 0 else 0.35, gain=0.35)
        add_circular(buf, b0, spb, synth_instrument(midi_to_hz(rt - 12), 1.8 * spb, "bass", 0.78), gain=0.46)
        add_circular(buf, b0 + 2.0, spb, synth_instrument(midi_to_hz(rt - 5), 1.6 * spb, "bass", 0.68), gain=0.40)
        add_circular(buf, b0, spb, synth_drum("kick", 0.72, rng), gain=0.38)
        add_circular(buf, b0 + 2.0, spb, synth_drum("kick", 0.65, rng), gain=0.34)
        add_circular(buf, b0 + 1.0, spb, synth_drum("snare", 0.55, rng), gain=0.30)
        add_circular(buf, b0 + 3.0, spb, synth_drum("snare", 0.58, rng), gain=0.32)

    fanfare = [
        (0.0, 72, 0.33), (0.33, 72, 0.33), (0.66, 72, 0.33), (1.0, 72, 1.0),
        (2.0, 68, 0.75), (2.75, 70, 0.75), (3.5, 72, 0.5),
        (4.0, 70, 0.5), (4.5, 72, 2.5),
        (8.0, 76, 1.0), (9.0, 79, 1.0), (10.0, 84, 1.5), (11.5, 83, 0.5),
        (12.0, 81, 1.5), (13.5, 79, 0.5), (14.0, 76, 1.5), (15.5, 74, 0.5),
        (16.0, 72, 1.0), (17.0, 74, 1.0), (18.0, 76, 1.5), (19.5, 79, 0.5),
        (20.0, 77, 1.5), (21.5, 76, 0.5), (22.0, 74, 2.0),
        (24.0, 76, 1.0), (25.0, 79, 1.0), (26.0, 84, 2.0),
        (28.0, 83, 1.0), (29.0, 84, 2.5),
    ]
    for st, nt, dur in fanfare:
        add_circular(buf, st, spb, synth_instrument(midi_to_hz(nt), dur * spb * 0.90, "lead_brass", 0.90), pan=0.0, gain=0.52)

    return apply_subtle_stereo_delay(buf, spb, 0.14)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(2026)
    builders = [
        ("bgm_title.wav", build_title),
        ("bgm_village.wav", build_village),
        ("bgm_interior.wav", build_interior),
        ("bgm_ruins.wav", build_ruins),
        ("bgm_battle.wav", build_battle),
        ("bgm_boss.wav", build_boss),
        ("bgm_victory.wav", build_victory),
    ]
    for filename, fn in builders:
        out_path = OUT_DIR / filename
        buf = fn(rng)
        rms_db, peak_db = finalize_and_write(out_path, buf)
        dur_s = buf.shape[0] / float(SR)
        print(f"[OK] {filename}: dur={dur_s:.2f}s stereo 16-bit {SR}Hz | rms={rms_db:.1f} dBFS | peak={peak_db:.1f} dBFS")


if __name__ == "__main__":
    main()
