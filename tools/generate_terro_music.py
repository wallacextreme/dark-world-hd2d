"""Dedicated looping 16-bit stereo WAV themes for TERRO: THE SCAR OF THE WORLD (CC0 1.0).

Synthesizes 3 seamless measure-locked tracks in assets/audio/music/:
  - bgm_terro_sanctuary.wav (Sanctuary hub — ethereal harp, pads & flute)
  - bgm_terro_fosso.wav (O Fosso — brooding subterranean bass, metal_arp & low pulse)
  - bgm_terro_torre.wav (A Torre — uplifting celestial brass & luminous harp)
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import generate_music as gm  # noqa: E402


def build_terro_sanctuary(_rng: np.random.Generator) -> np.ndarray:
    bpm = 80.0
    spb = 60.0 / bpm
    bars = 8
    buf = np.zeros((int(round(bars * 4 * spb * gm.SR)), 2), dtype=np.float32)

    prog = [
        (52, "m"), (48, "maj7"), (50, "M"), (47, "m7"),
        (52, "m"), (45, "m7"), (48, "maj7"), (47, "sus4"),
    ]
    arp_pat = [0, 1, 2, 1, 0, 2, 1, 2]
    for bar, (rt, q) in enumerate(prog):
        b0 = bar * 4.0
        cn = gm.chord_notes(rt, q)
        gm.add_circular(buf, b0, spb, gm.synth_instrument(gm.midi_to_hz(rt - 12), 3.6 * spb, "bass", 0.65), pan=0.0, gain=0.40)
        for v in cn:
            gm.add_circular(buf, b0, spb, gm.synth_instrument(gm.midi_to_hz(v + 12), 3.7 * spb, "pad", 0.34), pan=-0.12, gain=0.20)
        for step in range(8):
            note = cn[arp_pat[step]] + (12 if step % 4 == 3 else 0)
            gm.add_circular(buf, b0 + step * 0.5, spb, gm.synth_instrument(gm.midi_to_hz(note + 12), 0.48 * spb, "harp", 0.62), pan=-0.38 + (step % 2) * 0.76, gain=0.32)

    mel = [
        (4.0, 76, 1.5), (5.5, 79, 0.5), (6.0, 81, 2.0),
        (8.0, 79, 1.5), (9.5, 78, 0.5), (10.0, 76, 2.0),
        (12.0, 74, 1.5), (13.5, 76, 0.5), (14.0, 79, 2.0),
        (16.0, 83, 2.0), (18.0, 81, 1.0), (19.0, 79, 1.0),
        (20.0, 76, 2.0), (22.0, 74, 2.0),
        (24.0, 79, 1.5), (25.5, 81, 0.5), (26.0, 83, 2.0),
        (28.0, 81, 1.5), (29.5, 79, 0.5), (30.0, 76, 2.0),
    ]
    for st, nt, dur in mel:
        gm.add_circular(buf, st, spb, gm.synth_instrument(gm.midi_to_hz(nt), dur * spb * 0.90, "flute", 0.80), pan=0.06, gain=0.46)

    return gm.apply_subtle_stereo_delay(buf, spb, 0.18)


def build_terro_fosso(rng: np.random.Generator) -> np.ndarray:
    bpm = 96.0
    spb = 60.0 / bpm
    bars = 8
    buf = np.zeros((int(round(bars * 4 * spb * gm.SR)), 2), dtype=np.float32)

    prog = [
        (48, "m"), (44, "maj7"), (41, "m7"), (43, "dim"),
        (48, "m"), (46, "M"), (44, "maj7"), (43, "M"),
    ]
    for bar, (rt, q) in enumerate(prog):
        b0 = bar * 4.0
        cn = gm.chord_notes(rt, q)
        gm.add_circular(buf, b0, spb, gm.synth_instrument(gm.midi_to_hz(rt - 12), 1.8 * spb, "bass", 0.85), gain=0.52)
        gm.add_circular(buf, b0 + 2.0, spb, gm.synth_instrument(gm.midi_to_hz(rt - 5), 1.7 * spb, "bass", 0.72), gain=0.44)
        for v in cn:
            gm.add_circular(buf, b0, spb, gm.synth_instrument(gm.midi_to_hz(v + 12), 3.6 * spb, "pad", 0.30), pan=0.10, gain=0.18)
        for step in range(8):
            nt = cn[step % len(cn)] + (12 if step % 3 == 0 else 0)
            gm.add_circular(buf, b0 + step * 0.5, spb, gm.synth_instrument(gm.midi_to_hz(nt + 12), 0.36 * spb, "metal_arp", 0.62), pan=-0.32 + (step % 2) * 0.64, gain=0.28)
        gm.add_circular(buf, b0, spb, gm.synth_drum("kick", 0.75, rng), gain=0.38)
        gm.add_circular(buf, b0 + 2.5, spb, gm.synth_drum("kick", 0.58, rng), gain=0.28)
        gm.add_circular(buf, b0 + 1.5, spb, gm.synth_drum("hat", 0.40, rng), gain=0.16)
        gm.add_circular(buf, b0 + 3.0, spb, gm.synth_drum("snare", 0.45, rng), gain=0.22)

    mel = [
        (0.0, 72, 1.5), (1.5, 74, 0.5), (2.0, 75, 2.0),
        (4.0, 79, 1.5), (5.5, 77, 0.5), (6.0, 75, 2.0),
        (8.0, 74, 1.5), (9.5, 72, 0.5), (10.0, 71, 2.0),
        (12.0, 72, 2.0), (14.0, 67, 2.0),
        (16.0, 75, 1.5), (17.5, 77, 0.5), (18.0, 79, 2.0),
        (20.0, 82, 1.5), (21.5, 80, 0.5), (22.0, 79, 2.0),
        (24.0, 77, 1.5), (25.5, 75, 0.5), (26.0, 74, 2.0),
        (28.0, 72, 3.0), (31.0, 71, 1.0),
    ]
    for st, nt, dur in mel:
        gm.add_circular(buf, st, spb, gm.synth_instrument(gm.midi_to_hz(nt), dur * spb * 0.88, "flute", 0.78), pan=-0.06, gain=0.44)

    return gm.apply_subtle_stereo_delay(buf, spb, 0.16)


def build_terro_torre(rng: np.random.Generator) -> np.ndarray:
    bpm = 108.0
    spb = 60.0 / bpm
    bars = 8
    buf = np.zeros((int(round(bars * 4 * spb * gm.SR)), 2), dtype=np.float32)

    prog = [
        (53, "maj7"), (55, "M"), (57, "m7"), (48, "maj7"),
        (50, "m7"), (55, "sus4"), (53, "maj7"), (55, "M"),
    ]
    for bar, (rt, q) in enumerate(prog):
        b0 = bar * 4.0
        cn = gm.chord_notes(rt, q)
        gm.add_circular(buf, b0, spb, gm.synth_instrument(gm.midi_to_hz(rt - 12), 1.8 * spb, "bass", 0.76), gain=0.44)
        gm.add_circular(buf, b0 + 2.0, spb, gm.synth_instrument(gm.midi_to_hz(rt - 5), 1.6 * spb, "bass", 0.68), gain=0.38)
        for v in cn:
            gm.add_circular(buf, b0, spb, gm.synth_instrument(gm.midi_to_hz(v + 12), 3.6 * spb, "pad", 0.30), pan=-0.10, gain=0.18)
        for step in range(8):
            nt = cn[step % len(cn)] + (12 if step % 2 == 1 else 0)
            gm.add_circular(buf, b0 + step * 0.5, spb, gm.synth_instrument(gm.midi_to_hz(nt + 12), 0.42 * spb, "harp", 0.68), pan=-0.35 + (step % 2) * 0.70, gain=0.34)
        gm.add_circular(buf, b0, spb, gm.synth_drum("kick", 0.68, rng), gain=0.34)
        gm.add_circular(buf, b0 + 2.0, spb, gm.synth_drum("kick", 0.62, rng), gain=0.30)
        gm.add_circular(buf, b0 + 1.0, spb, gm.synth_drum("snare", 0.48, rng), gain=0.25)
        gm.add_circular(buf, b0 + 3.0, spb, gm.synth_drum("snare", 0.50, rng), gain=0.26)

    mel = [
        (0.0, 77, 1.0), (1.0, 79, 1.0), (2.0, 81, 1.5), (3.5, 84, 0.5),
        (4.0, 83, 2.0), (6.0, 81, 1.0), (7.0, 79, 1.0),
        (8.0, 81, 1.5), (9.5, 84, 0.5), (10.0, 86, 2.0),
        (12.0, 84, 2.0), (14.0, 81, 1.0), (15.0, 79, 1.0),
        (16.0, 77, 1.5), (17.5, 79, 0.5), (18.0, 81, 2.0),
        (20.0, 83, 1.5), (21.5, 81, 0.5), (22.0, 79, 2.0),
        (24.0, 81, 1.0), (25.0, 84, 1.0), (26.0, 86, 1.5), (27.5, 88, 0.5),
        (28.0, 86, 2.0), (30.0, 84, 2.0),
    ]
    for st, nt, dur in mel:
        gm.add_circular(buf, st, spb, gm.synth_instrument(gm.midi_to_hz(nt), dur * spb * 0.90, "lead_brass", 0.85), pan=0.0, gain=0.45)

    return gm.apply_subtle_stereo_delay(buf, spb, 0.15)


def main() -> None:
    gm.OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(202609)
    specs = [
        ("bgm_terro_sanctuary.wav", build_terro_sanctuary),
        ("bgm_terro_fosso.wav", build_terro_fosso),
        ("bgm_terro_torre.wav", build_terro_torre),
    ]
    for fname, fn in specs:
        out_path = gm.OUT_DIR / fname
        buf = fn(rng)
        rms_db, peak_db = gm.finalize_and_write(out_path, buf)
        dur_s = buf.shape[0] / float(gm.SR)
        print(f"[OK] {fname}: dur={dur_s:.2f}s stereo 16-bit {gm.SR}Hz | rms={rms_db:.1f} dBFS | peak={peak_db:.1f} dBFS")


if __name__ == "__main__":
    main()
