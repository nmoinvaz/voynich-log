"""Tablature-column reading: each Voynich word is a chord written lowest note first.

Glyph pitch = its place in the single order measured on Currier B (chord_order.py, strokes i and e
set aside, glyphs with >= 0.5% share). "steps": place k = k-th note of D Dorian up from D2.
"thirds": place k = pitch class k thirds above D, each note voiced just above the one before.
Each word is rolled upward like a lute or harp chord; i/e strokes add one eighth each (base two).
Words start on beats; the last chord of a line holds to the end of its bar; ends on D minor.
Usage: tab_chords.py ZL_FILE FOLIO LINES OUT_DIR
"""
import sys
import wave
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import chord_order as co  # noqa: E402
import guido_songs as gs  # noqa: E402
import repeat_screen as rs  # noqa: E402
from piano import SR, piano, reverb  # noqa: E402
from sonify import DORIAN, TOK, lines_of  # noqa: E402

BAR, EIGHTH, ROLL = 8, 0.15, 0.045


def deg_midi(d):
    return 38 + 12 * (d // 7) + DORIAN[d % 7]  # degree 0 = D2


def glyph_order():
    words = [TOK.findall(w) for w in rs.voynich_by_language()["B"]]
    c = Counter(g for w in words for g in w); n = sum(c.values())
    keep = {g for g, v in c.items() if v / n >= 0.005 and g not in ("i", "e")}
    _, order = co.agreement([[g for g in w if g in keep] for w in words])
    return order


def chord_notes(glyphs, rank, mode):
    notes = []
    for g in glyphs:
        if g not in rank:
            continue
        k = rank[g]
        if mode == "steps":
            notes.append(deg_midi(k + 7))  # start at D3
        else:
            pc = 2 + DORIAN[(2 * k) % 7]
            m = pc + 12 * 3 if not notes else pc + 12 * ((notes[-1] - pc) // 12 + 1)
            while m < 45 and not notes:
                m += 12
            notes.append(m)
    return notes


def render(lines, rank, mode, path):
    events, t = [], 0  # t in eighths
    for line in lines:
        last = None
        for w in line:
            gl = TOK.findall(w)
            notes = chord_notes(gl, rank, mode)
            if not notes:
                continue
            d = 2 + min(sum(g in ("i", "e") for g in gl), 4)
            events.append([t, notes, d]); last = events[-1]; t += d
            t += t % 2
        t = -(-t // BAR) * BAR
        if last:
            last[2] = t - last[0]
    events.append([t, [38, 45, 50, 53, 57], BAR * 2])
    out = []
    for s, notes, d in events:
        start = 0.5 + s * EIGHTH
        for i, m in enumerate(notes):
            out.append((start + i * ROLL, m, max(d * EIGHTH - i * ROLL, 0.1), 0.62 if i == 0 else 0.5))
    buf = np.zeros(int(SR * (0.5 + (t + BAR * 2) * EIGHTH + 3)))
    for start, m, hold, vel in out:
        x = piano(m, hold, vel); s = int(SR * start)
        buf[s:s + len(x)] += x[: len(buf) - s]
    mix = reverb(buf); mix = 0.9 * mix / np.max(np.abs(mix))
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((mix * 32767).astype(np.int16).tobytes())
    return len(mix) / SR, len(events) - 1, sum(len(e[1]) for e in events[:-1])


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    rs.REPO = Path(zl).resolve().parents[2]
    order = glyph_order(); rank = {g: i for i, g in enumerate(order)}
    print("order, low to high: " + " ".join(order))
    lines = lines_of(zl, folio, n)
    down = sum(any(b < a for a, b in zip(ns, ns[1:])) for l in lines for w in l
               for ns in [[rank[g] for g in TOK.findall(w) if g in rank]])
    print(f"words in these lines that step down somewhere (break the order): {down} of {sum(len(l) for l in lines)}")
    files = []
    for mode in ("steps", "thirds"):
        p = outdir / f"{folio}_tabchords_{mode}.wav"; files.append(p)
        secs, chords, notes = render(lines, rank, mode, p)
        print(f"{mode}: {secs:.0f} s, {chords} chords, {notes} notes")
    marks, _ = gs.join(files, outdir / f"{folio}_tabchords_both.wav", gap=2.5)
    print(f"thirds version starts at {int(marks[1][1] // 60)}:{int(marks[1][1] % 60):02d}")
