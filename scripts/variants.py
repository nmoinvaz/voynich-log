"""Four more ways to play a Voynich page on piano (same page, tempo and instrument).

A pentatonic: glyph order -> D F G A C, nearest octave, i/e strokes lengthen the next note.
B word-note: each word is one note; the commonest words (Currier B counts) take the most stable
  degrees (D A F C G E B), others by first glyph; longer words get longer notes.
C guido: Guido of Arezzo's vowel method (Micrologus, c. 1026): vowels a e i o u are written under
  the scale from G2 upward and repeat every five notes; a vowel may sing any of its pitches (the
  one nearest the previous note here). Voynich a e i o sing, y sings as u, other glyphs are silent.
D gallows: k t p f (and their benched forms) change the left-hand chord (k Dm, t F, p G, f Am);
  the other glyphs carry the melody as in classical.py.
Every version: 4/4 eighth grid, broken-chord left hand, lines close on A (or Am) -> Dm, ends A -> D.
Usage: variants.py ZL_FILE FOLIO LINES OUT_DIR [EIGHTH_SECONDS]
"""
import sys
import wave
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs  # noqa: E402
from classical import BAR, CHORDS, cover, fit, near  # noqa: E402
from piano import SR, piano, reverb  # noqa: E402
from sonify import ALIAS, ORDER, TOK, lines_of  # noqa: E402

LOW, HIGH = 57, 81
GALLOWS = {"k": "Dm", "t": "F", "p": "G", "f": "Am", "ckh": "Dm", "cth": "F", "cph": "G", "cfh": "Am"}


def nearest(pcs, prev):
    options = [pc + 12 * k for pc in pcs for k in range(11) if LOW <= pc + 12 * k <= HIGH]
    return min(options, key=lambda m: (abs(m - prev), m))


def glyph_melody(lines, pitch, skip=(), strokes=True):
    """Glyph-level melody with the forward stroke rule; returns melody, line_ends, chord marks."""
    melody, ends, marks, t, prev = [], [], [], 0, 69
    for line in lines:
        for w in line:
            pending, notes = 0, []
            for g in TOK.findall(w):
                if g in skip:
                    marks.append((t + sum(d for _, d in notes), GALLOWS[g]))
                elif strokes and g in "ie":
                    pending += 1
                elif (m := pitch(g, prev)) is not None:
                    notes.append([m, 1 + pending]); pending = 0; prev = m
            if pending and notes:
                notes[-1][1] += pending
            for m, d in notes:
                melody.append((t, m, d)); t += d
            t += 1
        t = -(-t // BAR) * BAR; ends.append(t // BAR - 1)
    melody.append((t, nearest([2], prev), BAR))
    return melody, ends, marks


def pentatonic(g, prev):
    g = ALIAS.get(g, g)
    if g not in ORDER:
        return None
    return nearest([[2, 5, 7, 9, 0][(ORDER.index(g) - ORDER.index("o")) % 5]], prev)


GUIDO = {}
for i, m in enumerate([43, 45, 47, 48, 50, 52, 53, 55, 57, 59, 60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81]):
    GUIDO.setdefault("aeiou"[i % 5], []).append(m % 12)


def guido(g, prev):
    v = {"a": "a", "e": "e", "i": "i", "o": "o", "y": "u"}.get(g)
    return nearest(GUIDO[v], prev) if v else None


def word_melody(lines):
    freq = Counter(rs.voynich_by_language()["B"])
    stable = [2, 9, 5, 0, 7, 4, 11]
    top = {w: stable[i] for i, (w, _) in enumerate(freq.most_common(7))}
    melody, ends, t, prev = [], [], 0, 69
    for line in lines:
        for w in line:
            g = TOK.findall(w)
            first = ALIAS.get(g[0], g[0]) if g else "o"
            pc = top.get(w, stable[(ORDER.index(first) if first in ORDER else 0) % 7])
            m = nearest([pc], prev); prev = m
            d = 2 if len(g) <= 3 else 4 if len(g) <= 5 else 6
            melody.append((t, m, d)); t += d
        t = -(-t // BAR) * BAR; ends.append(t // BAR - 1)
    melody.append((t, nearest([2], prev), BAR))
    return melody, ends, []


def harmony(melody, ends, marks):
    bars = melody[-1][0] // BAR + 1
    out = []
    for b in range(bars):
        inbar = [(m, d) for s, m, d in melody if b * BAR <= s < (b + 1) * BAR]
        if b == bars - 1:
            out.append(["D"] * BAR)
        elif b in ends or b == bars - 2:
            best = max(["A", "Am"], key=lambda c: cover(c, inbar))
            total = sum(d for _, d in inbar) or 1
            out.append([best if cover(best, inbar) / total >= 0.4 else fit(inbar)] * BAR)
        elif marks:
            cur = out[-1][-1] if out else "Dm"
            row = []
            for e in range(b * BAR, (b + 1) * BAR):
                for pos, ch in marks:
                    if pos == e:
                        cur = ch
                row.append(cur)
            out.append(row)
        else:
            out.append(["Dm" if b == 0 or b - 1 in ends else fit(inbar)] * BAR)
    return out


def render(melody, chords, eighth, path):
    events = [(0.5 + s * eighth, m, d * eighth * 1.05, 0.95 if s % BAR == 0 else 0.85 if s % 2 == 0 else 0.72)
              for s, m, d in melody]
    for b, row in enumerate(chords):
        start = 0.5 + b * BAR * eighth
        if b == len(chords) - 1:
            root, pcs = CHORDS["D"]
            for m in (root, root + 7, root + 12, root + 16):
                events.append((start, m, BAR * eighth * 2, 0.35))
            continue
        for k in range(4):
            root, pcs = CHORDS[row[2 * k]]
            third = root + (pcs[1] - pcs[0]) % 12
            m = (root, root + 7, third + 12, root + 7)[k]
            events.append((start + 2 * k * eighth, m, 2 * eighth * 1.1, 0.42 if k == 0 else 0.3))
    buf = np.zeros(int(SR * (0.5 + len(chords) * BAR * eighth + 3)))
    for start, m, hold, vel in events:
        x = piano(m, hold, vel); s = int(SR * start)
        buf[s:s + len(x)] += x[: len(buf) - s]
    mix = reverb(buf)
    mix = 0.9 * mix / np.max(np.abs(mix))
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((mix * 32767).astype(np.int16).tobytes())
    return len(mix) / SR


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    eighth = float(sys.argv[5]) if len(sys.argv) > 5 else 0.15
    rs.REPO = Path(zl).resolve().parents[2]
    lines = lines_of(zl, folio, n)
    versions = {
        "A_pentatonic": glyph_melody(lines, pentatonic),
        "B_word_note": word_melody(lines),
        "C_guido": glyph_melody(lines, guido, strokes=False),
        "D_gallows": glyph_melody(lines, lambda g, p: near(g, p) if g not in GALLOWS else None, skip=GALLOWS),
    }
    for name, (melody, ends, marks) in versions.items():
        path = outdir / f"{folio}_{name}.wav"
        secs = render(melody, harmony(melody, ends, marks), eighth, path)
        print(f"{name}: {secs:.0f} s, {len(melody)} notes")
