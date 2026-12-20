"""Voynich page on piano with a steady meter and real cadences.

Melody: same note names and timing rule as piano.py (D Dorian, i/e strokes lengthen the next note),
but each note takes the octave closest to the previous note (A3..A5), so the line moves by step,
placed on an eighth-note grid in 4/4; words are one eighth apart and each line is padded to the end
of its bar. Left hand: broken chords, one per bar, chosen to fit the melody in that bar. The last
bar of each line takes the dominant (A, or Am if the melody has C natural), the next line opens on
Dm, and the piece ends with A -> D. Usage: classical.py ZL_FILE FOLIO LINES OUT_DIR [EIGHTH_SECONDS]
"""
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from piano import SR, piano, reverb  # noqa: E402
from sonify import ALIAS, DORIAN, ORDER, TOK, lines_of  # noqa: E402

BAR = 8
CHORDS = {"Dm": (38, [2, 5, 9]), "F": (41, [5, 9, 0]), "G": (43, [7, 11, 2]), "Am": (45, [9, 0, 4]),
          "C": (36, [0, 4, 7]), "A": (45, [9, 1, 4]), "D": (38, [2, 6, 9])}


LOW, HIGH = 57, 81  # A3..A5


def near(glyph, prev):
    """Glyph keeps its note name; its octave is the one closest to the previous note."""
    g = ALIAS.get(glyph, glyph)
    if g not in ORDER:
        return None
    pc = 2 + DORIAN[(ORDER.index(g) - ORDER.index("o")) % 7]
    options = [pc + 12 * k for k in range(13) if LOW <= pc + 12 * k <= HIGH]
    return min(options, key=lambda m: (abs(m - prev), m))


def cover(name, bar_notes):
    return sum(d for m, d in bar_notes if m % 12 in CHORDS[name][1])


def fit(bar_notes):
    """Chord whose tones cover the most melody time in the bar; Dm wins ties."""
    return max(["Dm", "F", "G", "Am", "C"], key=lambda c: (cover(c, bar_notes), c == "Dm"))


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    eighth = float(sys.argv[5]) if len(sys.argv) > 5 else 0.12
    melody, line_ends, t, prev = [], [], 0, 69  # melody: (start eighth, midi, eighths)
    for line in lines_of(zl, folio, n):
        for w in line:
            pending, notes = 0, []
            for g in TOK.findall(w):
                if g in "ie":
                    pending += 1
                elif m := near(g, prev):
                    notes.append([m, 1 + pending]); pending = 0; prev = m
            if pending and notes:
                notes[-1][1] += pending
            for m, d in notes:
                melody.append((t, m, d)); t += d
            t += 1
        t = -(-t // BAR) * BAR
        line_ends.append(t // BAR - 1)
    melody.append((t, near("o", prev), BAR))
    bars = t // BAR + 1

    harmony = []
    for b in range(bars):
        inbar = [(m, d) for s, m, d in melody if b * BAR <= s < (b + 1) * BAR]
        if b == bars - 1:
            harmony.append("D")
        elif b in line_ends or b == bars - 2:
            best = max(["A", "Am"], key=lambda c: cover(c, inbar))
            total = sum(d for _, d in inbar) or 1
            harmony.append(best if cover(best, inbar) / total >= 0.4 else fit(inbar))
        elif b - 1 in line_ends or b == 0:
            harmony.append("Dm")
        else:
            harmony.append(fit(inbar))

    events = []  # (seconds, midi, hold seconds, velocity)
    for s, m, d in melody:
        accent = 0.95 if s % BAR == 0 else 0.85 if s % 2 == 0 else 0.72
        events.append((0.5 + s * eighth, m, d * eighth * 1.05, accent))
    for b, name in enumerate(harmony):
        root, pcs = CHORDS[name]
        third = root + (pcs[1] - pcs[0]) % 12
        fifth = root + 7
        start = 0.5 + b * BAR * eighth
        if b == bars - 1:
            for m in (root, fifth, root + 12, third + 12):
                events.append((start, m, BAR * eighth * 2, 0.35))
            continue
        for k, m in enumerate((root, fifth, third + 12, fifth)):
            events.append((start + 2 * k * eighth, m, 2 * eighth * 1.1, 0.42 if k == 0 else 0.3))

    end = 0.5 + bars * BAR * eighth + 3
    buf = np.zeros(int(SR * end))
    for start, m, hold, vel in events:
        x = piano(m, hold, vel); s = int(SR * start)
        buf[s:s + len(x)] += x[: len(buf) - s]
    mix = reverb(buf)
    mix = 0.9 * mix / np.max(np.abs(mix))
    wav = outdir / f"{folio}_classical_smooth.wav"
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((mix * 32767).astype(np.int16).tobytes())
    print(f"{wav} {len(mix) / SR:.0f} s, {bars} bars; chords: {' '.join(harmony)}")
