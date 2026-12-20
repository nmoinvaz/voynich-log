"""Sing a folio decoded with the best chant key (chant_key_best.json): one voice, free rhythm,
G-D drone, church echo. Each glyph is one note; it is sung on its own vowel if it has one, else
on the next vowel glyph in the word. Volpiano 9 = G2; sung an octave up (G3-A3 centre).
Usage: sing_key.py ZL_FILE FOLIO LINES OUT_DIR"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import guido_songs as gs  # noqa: E402
from piano import SR  # noqa: E402
from sonify import TOK, lines_of  # noqa: E402

PITCH = "9abcdefghjklmnopqrs"; STEP = [0, 2, 4, 5, 7, 9, 10]
NOTE, WORD_GAP, LINE_GAP = 0.27, 0.12, 0.8
VOW = {"a": "a", "e": "e", "i": "i", "o": "o", "y": "u"}

def midi(p):
    i = PITCH.index(p); return 55 + 12 * (i // 7) + STEP[i % 7]

if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    key = json.load(open(Path(__file__).parent / "chant_key_best.json"))
    names = "GABCDEF"; events, t, score = [], 0.8, []
    for line in lines_of(zl, folio, n):
        row = []
        for w in line:
            gl = TOK.findall(w)
            ns = []
            for i, g in enumerate(gl):
                if g not in key: continue
                v = VOW.get(g) or next((VOW[x] for x in gl[i:] if x in VOW), "o")
                events.append((t, midi(key[g]), v)); t += NOTE; ns.append(names[PITCH.index(key[g]) % 7])
            row.append(f"{w}={''.join(ns)}"); t += WORD_GAP
        score.append("  ".join(row)); t += LINE_GAP
    end = t + 3.5
    buf = np.zeros(int(SR * end))
    for k, (start, m, v) in enumerate(events):
        dur = 1.6 if k == len(events) - 1 else NOTE
        x = gs.sing(m, dur, v); s = int(SR * start)
        buf[s:s + len(x)] += x[: len(buf) - s]
    tt = np.arange(len(buf)) / SR
    drone = 0.22 * (np.sin(2 * np.pi * 98.0 * tt) + 0.45 * np.sin(2 * np.pi * 146.83 * tt))
    drone *= np.clip(np.minimum(tt / 2.0, (tt[-1] - tt) / 2.5), 0, 1)
    mix = gs.church(buf / np.max(np.abs(buf)) + drone); mix = 0.9 * mix / np.max(np.abs(mix))
    wav = outdir / f"{folio}_chantkey_sung.wav"; gs.write(wav, mix)
    (outdir / f"{folio}_chantkey_score.txt").write_text("\n".join(score) + "\n")
    print(f"{wav} {len(mix) / SR:.0f} s, {len(events)} notes"); print("\n".join(score[:3]))
