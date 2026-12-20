"""Piano: Voynich f82v.10 decoded with the chant key, then the Cantus antiphon it matches.
The shared 18-note run is played louder. Soft low fifth on the piece's last note under each.
Usage: match_duet.py REPO BIBLES WORK DL OUT_DIR
"""
import json
import re
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm  # noqa: E402
import datatypes_screen as ds  # noqa: E402
from piano import SR, piano, reverb  # noqa: E402

PITCH = "9abcdefghjklmnopqrs"; STEP = [0, 2, 4, 5, 7, 9, 10]
RUN = "ghghgghgfghghgghgf"
NOTE = 0.24
NAMES = "GABCDEF"


def midi(p):
    i = PITCH.index(p); return 55 + 12 * (i // 7) + STEP[i % 7]


def chant_notes(volpiano):
    """(pitch, pause after) from volpiano: syllable, word and barline pauses."""
    v = volpiano.replace("1", "", 1); out = []
    for ch in v:
        c = ch.lower()
        if c in PITCH and c != "i":
            out.append([c, 0.0])
        elif out and ch == "-":
            out[-1][1] += 0.025
        elif out and ch in "34567":
            out[-1][1] += 0.4
    for n in out:
        n[1] = 0.0 if n[1] <= 0.03 else 0.05 if n[1] <= 0.06 else 0.16 if n[1] < 0.4 else n[1]
    return out


def render(notes, start_run, path):
    """notes: (pitch, pause after); the RUN starting at index start_run is accented."""
    final = midi(notes[-1][0]); root = final - 24
    events, t = [], 0.6
    for k, (p, pause) in enumerate(notes):
        hit = start_run <= k < start_run + len(RUN)
        events.append((t, midi(p), NOTE * 1.5, 0.9 if hit else 0.5)); t += NOTE + pause
    for s in np.arange(0.6, t, 3.2):
        events += [(s, root, 3.3, 0.28), (s, root + 7, 3.3, 0.22)]
    buf = np.zeros(int(SR * (t + 3.5)))
    for s0, m, hold, vel in events:
        x = piano(m, hold, vel); s = int(SR * s0)
        buf[s:s + len(x)] += x[: len(buf) - s]
    mix = reverb(buf); mix = 0.9 * mix / np.max(np.abs(mix))
    return (mix * 32767).astype(np.int16)


def show(notes, start):
    s = "".join(NAMES[PITCH.index(p) % 7] for p, _ in notes)
    return s[:start] + "[" + s[start:start + len(RUN)] + "]" + s[start + len(RUN):]


if __name__ == "__main__":
    repo, work, dl, out = Path(sys.argv[1]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
    ds.DL = dl
    key = json.load(open(work / "chant_key_best.json"))
    words = dict(cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt"))["f82v.10"]
    vnotes = []
    for w in words:
        ns = [[key[g], 0.0] for g in w if g in key]
        if ns:
            ns[-1][1] = 0.16; vnotes += ns
    vstr = "".join(p for p, _ in vnotes); vi = vstr.find(RUN)
    row = next(r for r in ds.chants() if r["source_id"] == "source_014" and r["folio"] == "027r"
               and r["full_text"].lower().startswith("venit lumen") and r["volpiano"]
               and RUN in "".join(p for p, _ in chant_notes(r["volpiano"])))
    cnotes = chant_notes(row["volpiano"]); ci = "".join(p for p, _ in cnotes).find(RUN)
    print(f"Voynich f82v.10: {' '.join('.'.join(w) for w in words)}")
    print(f"  decoded ({len(vnotes)} notes): {show(vnotes, vi)}")
    print(f"Antiphon: {row['full_text'][:120]}")
    print(f"  melody ({len(cnotes)} notes): {show(cnotes, ci)}")
    a, b = render(vnotes, vi, None), render(cnotes, ci, None)
    gap = np.zeros(int(SR * 2.5), np.int16)
    wav = out / "f82v10_vs_venit_lumen_piano.wav"
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(np.concatenate([a, gap, b]).tobytes())
    print(f"{wav}: Voynich 0:00-{len(a) // SR // 60}:{len(a) // SR % 60:02d}, antiphon from "
          f"{(len(a) + len(gap)) // SR // 60}:{(len(a) + len(gap)) // SR % 60:02d}, total {(len(a) + len(gap) + len(b)) // SR} s")
