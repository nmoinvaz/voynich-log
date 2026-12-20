"""Sing a Voynich page as plainchant in mode 1 (D Dorian).

Glyph -> pitch: glyphs in the order the hidden-scale search found for Currier B, so glyphs that
follow each other in the text sit a step apart; 'o' lands on the final, D4. Each glyph is one
equal note (plainchant has no meter), each word is one phrase, each line ends with a breath, and a
drone holds D and A underneath. With "timed", runs of i or e are not notes: each stroke adds one
beat to the note before it; with "timed-next", to the note after it. Usage:
sonify.py ZL_FILE FOLIO LINES OUT_DIR [timed | timed-next]
"""
import re
import sys
import wave
from collections import Counter
from pathlib import Path

import numpy as np

ORDER = "m n i a r s q o k l sh t y d e ch p".split()
ALIAS = {"cth": "t", "ckh": "k", "cph": "p", "cfh": "p", "f": "p", "g": "d", "x": "s", "v": "a"}
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
DORIAN = [0, 2, 3, 5, 7, 9, 10]
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
SR, NOTE, WORD_GAP, LINE_GAP = 22050, 0.24, 0.14, 0.7


def midi_of(glyph):
    g = ALIAS.get(glyph, glyph)
    if g not in ORDER:
        return None
    d = ORDER.index(g) - ORDER.index("o")
    return 62 + 12 * (d // 7) + DORIAN[d % 7]


def name(m):
    return f"{NAMES[m % 12]}{m // 12 - 1}"


def lines_of(path, folio, n):
    out = []
    for raw in open(path, encoding="utf-8"):
        m = re.match(rf"<{folio}\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if m:
            t = re.sub(r"<%>|<!.*?>", "", m[1]).replace("<->", ".").replace(",", ".")
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
            out.append([w for w in t.split(".") if re.fullmatch(r"[a-z]+", w)])
        if len(out) == n:
            break
    return out


def voice(freq, dur):
    t = np.arange(int(SR * dur)) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.clip(t / 0.15, 0, 1)
    phase = 2 * np.pi * freq * np.cumsum(vib) / SR
    tone = sum(a * np.sin(k * phase) for k, a in ((1, 1.0), (2, 0.55), (3, 0.35), (4, 0.18), (5, 0.1)))
    env = np.minimum(1, np.minimum(t / 0.025, (dur - t) / 0.05))
    return tone * np.clip(env, 0, 1)


def reverb(x):
    out = x.copy()
    for delay, gain in ((0.0297, 0.62), (0.0371, 0.58), (0.0411, 0.55), (0.0437, 0.5)):
        d = int(SR * delay)
        y = x.copy()
        for i in range(d, len(y), d):
            y[i:i + d] += gain * y[i - d:i][: len(y[i:i + d])]
        out += 0.18 * y
    return out


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    mode = sys.argv[5] if len(sys.argv) > 5 else ""
    timed, forward = mode.startswith("timed"), mode == "timed-next"
    beats = Counter()
    outdir.mkdir(parents=True, exist_ok=True)
    lines = lines_of(zl, folio, n)
    parts, score = [np.zeros(int(SR * 0.8))], []
    for line in lines:
        row = []
        for w in line:
            notes, pending = [], 0  # [midi, beats]; strokes waiting for the next note
            for g in TOK.findall(w):
                if timed and g in "ie":
                    if forward:
                        pending += 1
                    elif notes:
                        notes[-1][1] += 1
                elif m := midi_of(g):
                    notes.append([m, 1 + pending]); pending = 0
            if pending and notes:
                notes[-1][1] += pending
            row.append(f"{w}: " + " ".join(name(m) + ("" if b == 1 else f"x{b}") for m, b in notes))
            beats.update(b for _, b in notes)
            for m, b in notes:
                parts.append(voice(440 * 2 ** ((m - 69) / 12), NOTE * b))
            parts.append(np.zeros(int(SR * WORD_GAP)))
        parts.append(np.zeros(int(SR * LINE_GAP)))
        score.append("  ".join(row))
    parts.append(voice(440 * 2 ** ((62 - 69) / 12), 2.2))
    melody = np.concatenate(parts)
    t = np.arange(len(melody) + int(SR * 2.5)) / SR
    drone = 0.18 * (np.sin(2 * np.pi * 73.42 * t) + 0.5 * np.sin(2 * np.pi * 110.0 * t)
                    + 0.25 * np.sin(2 * np.pi * 146.83 * t))
    drone *= np.clip(np.minimum(t / 2.0, (t[-1] - t) / 2.5), 0, 1)
    mix = drone.copy()
    mix[: len(melody)] += 0.45 * melody
    mix = reverb(mix)
    mix = 0.9 * mix / np.max(np.abs(mix))
    pcm = (mix * 32767).astype(np.int16)
    tag = f"_{mode}" if mode else ""
    wav = outdir / f"{folio}_chant{tag}.wav"
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(pcm.tobytes())
    (outdir / f"{folio}_score{tag}.txt").write_text(
        f"Voynich {folio}, first {n} lines, sung in D Dorian{', i/e strokes = extra beats' if timed else ''}. Glyph -> note:\n"
        + "  ".join(f"{g}={name(midi_of(g))}" for g in ORDER) + "\n\n" + "\n".join(score) + "\n")
    print(f"{wav} {len(mix) / SR:.0f} s, {sum(len(l) for l in lines)} words, note lengths in beats: {dict(sorted(beats.items()))}")
