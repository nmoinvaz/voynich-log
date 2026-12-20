"""Version B (glyph = chant neume with entry step) sung with chant phrasing.

Notes inside a glyph's neume are quick, the last note of each word is stretched, each line ends
on a held note and a breath, and each line swells slightly in the middle. Each note is sung on its
glyph's vowel, or the next vowel glyph in the word. Male register over a soft D-A drone.
Usage: sing_b.py ZL_FILE FOLIO LINES OUT_DIR DL
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import group_songs as gr  # noqa: E402
import guido_songs as gs  # noqa: E402
import neume_test as nt  # noqa: E402
from piano import SR  # noqa: E402
from sonify import TOK, lines_of  # noqa: E402

QUICK, WORD_END, LINE_END, WORD_GAP, BREATH = 0.17, 0.38, 0.9, 0.05, 0.55
VOW = {"a": "a", "e": "e", "i": "i", "o": "o", "y": "u"}


def vowels(gl, table):
    """One vowel per note, aligned with neume_play's notes."""
    out = []
    for i, g in enumerate(gl):
        tok = table.get(g)
        if tok is None:
            continue
        v = VOW.get(g) or next((VOW[x] for x in gl[i:] if x in VOW), None) \
            or next((VOW[x] for x in reversed(gl[:i]) if x in VOW), "o")
        out += [v] * (len(tok.split(":")[1].replace(".", "")) + 1)
    return out


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    ds.DL = Path(sys.argv[5])
    ranked = [r["glyph"] for r in json.load(open(Path(__file__).parent / "glyph_dist.json"))]
    neumes = [s for s, _ in Counter(t for w in nt.neume_words(ds.chants(), "shape+entry") for t in w).most_common()]
    table = dict(zip(ranked, neumes))
    lines = lines_of(zl, folio, n)
    played = gr.neume_play(lines, table, True)
    events, t = [], 1.0
    for line, row in zip(lines, played):
        total = sum(len(notes) for _, notes in row) or 1
        k = 0
        for wi, (w, notes) in enumerate(row):
            vs = vowels(TOK.findall(w), table)
            for j, (m, _) in enumerate(notes):
                last_word, last_note = wi == len(row) - 1, j == len(notes) - 1
                dur = LINE_END if last_word and last_note else WORD_END if last_note else QUICK
                gain = 0.8 + 0.2 * math.sin(math.pi * k / total)
                events.append((t, m - 12, dur, vs[j] if j < len(vs) else "o", gain))
                t += dur; k += 1
            t += WORD_GAP
        t += BREATH
    end = t + 3.0
    buf = np.zeros(int(SR * end))
    for start, m, dur, v, g in events:
        x = gs.sing(m, dur + 0.04, v, g); s = int(SR * start)
        buf[s:s + len(x)] += x[: len(buf) - s]
    tt = np.arange(len(buf)) / SR
    drone = 0.16 * (np.sin(2 * np.pi * 73.42 * tt) + 0.45 * np.sin(2 * np.pi * 110.0 * tt))
    drone *= np.clip(np.minimum(tt / 2.5, (tt[-1] - tt) / 3.0), 0, 1)
    mix = gs.church(buf / np.max(np.abs(buf)) + drone)
    mix = 0.9 * mix / np.max(np.abs(mix))
    wav = outdir / f"{folio}_B_sung_{'page' if n >= 999 else f'{n}lines'}.wav"
    gs.write(wav, mix)
    print(f"{wav} {int(len(mix) / SR // 60)}:{int(len(mix) / SR % 60):02d}, {len(lines)} lines, {len(events)} notes")
