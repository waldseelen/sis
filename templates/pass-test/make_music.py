"""make_music.py - a very soft, wordless background pad, synthesized locally with numpy (sine partials, slow chord
changes). No sample, no licensed material, no cost. build_long.py sets its level.
"""
import numpy as np

SR = 48000
# Chord loop in C major, each chord 8 s. Frequencies are equal-tempered, rounded to 0.01 Hz.
CHORDS = [
    [130.81, 164.81, 196.00, 246.94],   # Cmaj7 (C3 E3 G3 B3)
    [110.00, 130.81, 164.81, 196.00],   # Am7   (A2 C3 E3 G3)
    [87.31, 110.00, 130.81, 164.81],    # Fmaj7 (F2 A2 C3 E3)
    [98.00, 123.47, 146.83, 220.00],    # G6    (G2 B2 D3 A3)
]
CHORD_SECONDS = 8.0
OVERLAP = 2.5  # seconds each chord fades in and out, so changes are gradual
PARTIALS = [(1.0, 1.0), (2.0, 0.35), (3.0, 0.12), (4.0, 0.05)]  # (harmonic, relative amplitude)


def build(seconds: float) -> np.ndarray:
    total = int(round(seconds * SR))
    out = np.zeros(total, dtype=np.float64)
    slot = int(round(CHORD_SECONDS * SR))
    seg_n = slot + int(round(OVERLAP * SR))  # each chord rings slightly past its slot
    k = 0
    start = 0
    while start < total:
        freqs = CHORDS[k % len(CHORDS)]
        n = min(seg_n, total - start)
        t = np.arange(n) / SR
        seg = np.zeros(n, dtype=np.float64)
        for f in freqs:
            for harm, amp in PARTIALS:
                # slight detune per partial keeps the pad from sounding like a test tone
                seg += amp * np.sin(2 * np.pi * f * harm * 1.0003 * t)
        env = np.zeros(n, dtype=np.float64)
        e_len = min(seg_n, n)
        tt = np.arange(e_len) / SR
        env[:e_len] = np.clip(tt / OVERLAP, 0, 1) * np.clip((seg_n / SR - tt) / OVERLAP, 0, 1)
        out[start:start + n] += seg * env
        start += slot
        k += 1
    # gentle fade in and out of the whole bed
    fade_n = int(3.0 * SR)
    out[:fade_n] *= np.linspace(0, 1, fade_n)
    out[-fade_n:] *= np.linspace(1, 0, fade_n)
    return out
