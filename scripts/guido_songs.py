"""Four renderings of version C (Guido's vowel method).

1 full page: all paragraph lines of the folio, piano, as variants.py C.
2 Latin side by side: the folio's first 10 lines, then the opening verses of Macer's herbal (repo
  vers.tsv) through the same recipe, matched to about the same number of notes.
3 sung: a synthesized voice sings each note on its own vowel (formants for a e i o u), an octave
  lower, in free chant rhythm over a D-A drone.
4 organum: the sung line plus a second voice a perfect fifth below (parallel organum).
Usage: guido_songs.py ZL_FILE FOLIO OUT_DIR
"""
import re
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import variants as va  # noqa: E402
from piano import SR  # noqa: E402
from sonify import TOK, lines_of  # noqa: E402

VOWEL = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "y": "u"}
FORMANTS = {"a": [(730, 90, 1.0), (1090, 110, 0.5), (2440, 160, 0.25)],
            "e": [(530, 80, 1.0), (1840, 120, 0.45), (2480, 160, 0.3)],
            "i": [(270, 60, 1.0), (2290, 120, 0.35), (3010, 170, 0.25)],
            "o": [(570, 80, 1.0), (840, 100, 0.6), (2410, 160, 0.15)],
            "u": [(300, 60, 1.0), (870, 100, 0.35), (2240, 160, 0.1)]}
NOTE, WORD_GAP, LINE_GAP = 0.32, 0.10, 0.7


def guido_any(g, prev):
    v = VOWEL.get(g)
    return va.nearest(va.GUIDO[v], prev) if v else None


def macer_lines(n_notes):
    out, count = [], 0
    rows = open(va.rs.REPO / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8").read().splitlines()[1:]
    for row in rows:
        t = row.split("\t")[-1].lower().replace("v", "u").replace("j", "i")
        words = re.findall(r"[a-z]+", t)
        out.append(words); count += sum(ch in "aeiouy" for w in words for ch in w)
        if count >= n_notes:
            break
    return out


def sung_notes(lines):
    """[(line_no, word_no, midi, vowel)] with Guido pitches."""
    notes, prev = [], 69
    for li, line in enumerate(lines):
        for wi, w in enumerate(line):
            for g in TOK.findall(w):
                if (m := guido_any(g, prev)) is not None:
                    notes.append((li, wi, m, VOWEL[g])); prev = m
    return notes


def sing(m, dur, vowel, gain=1.0):
    f0 = 440 * 2 ** ((m - 69) / 12)
    t = np.arange(int(SR * (dur + 0.12))) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - 0.08) / 0.2, 0, 1)
    phase = 2 * np.pi * f0 * np.cumsum(vib) / SR
    x = np.zeros_like(t)
    for k in range(1, int(4200 // f0) + 1):
        a = sum(g / (1 + ((k * f0 - F) / B) ** 2) for F, B, g in FORMANTS[vowel]) / k ** 0.6
        x += a * np.sin(k * phase)
    env = np.clip(t / 0.06, 0, 1) * np.clip((dur + 0.12 - t) / 0.12, 0, 1)
    return gain * x * env


def church(x):
    out = x.copy()
    for delay, gain in ((0.0297, 0.72), (0.0371, 0.7), (0.0411, 0.68), (0.0437, 0.66), (0.053, 0.62), (0.067, 0.6)):
        d = int(SR * delay); y = x.copy()
        for i in range(d, len(y), d):
            y[i:i + d] += gain * y[i - d:i][: len(y[i:i + d])]
        out += 0.1 * y
    return out


def render_sung(notes, path, organum=False):
    events, t, last = [], 0.6, (0, 0)
    for li, wi, m, v in notes:
        if (li, wi) != last:
            t += LINE_GAP if li != last[0] else WORD_GAP
            last = (li, wi)
        events.append((t, m - 12, v, 1.0))
        if organum:
            events.append((t, m - 19, v, 0.7))
        t += NOTE
    final = notes[-1][2] - 12
    events.append((t + 0.2, final, "a", 1.0))
    if organum:
        events.append((t + 0.2, final - 7, "a", 0.7))
    end = t + 4.0
    buf = np.zeros(int(SR * end))
    for start, m, v, g in events:
        dur = 2.2 if start > t else NOTE
        x = sing(m, dur, v, g); s = int(SR * start)
        buf[s:s + len(x)] += x[: len(buf) - s]
    tt = np.arange(len(buf)) / SR
    drone = 0.25 * (np.sin(2 * np.pi * 73.42 * tt) + 0.45 * np.sin(2 * np.pi * 110.0 * tt))
    drone *= np.clip(np.minimum(tt / 2.0, (tt[-1] - tt) / 2.5), 0, 1)
    mix = church(buf / np.max(np.abs(buf)) + drone)
    mix = 0.9 * mix / np.max(np.abs(mix))
    write(path, mix)
    return len(mix) / SR


def write(path, mix):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((mix * 32767).astype(np.int16).tobytes())


def piano_version(lines, path, eighth=0.15):
    melody, ends, marks = va.glyph_melody(lines, guido_any, strokes=False)
    return va.render(melody, va.harmony(melody, ends, marks), eighth, path), len(melody) - 1


def join(paths, out, gap=2.0):
    parts, marks, t = [], [], 0.0
    for p in paths:
        with wave.open(str(p)) as f:
            x = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16)
        marks.append((p.stem, t)); parts += [x, np.zeros(int(SR * gap), np.int16)]; t += len(x) / SR + gap
    with wave.open(str(out), "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(np.concatenate(parts).tobytes())
    return marks, t


if __name__ == "__main__":
    zl, folio, outdir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    va.rs.REPO = Path(zl).resolve().parents[2]
    ten, page = lines_of(zl, folio, 10), lines_of(zl, folio, 999)

    secs, n = piano_version(page, outdir / f"{folio}_C_fullpage.wav")
    print(f"1 full page: {len(page)} lines, {n} notes, {secs:.0f} s")

    v_secs, v_notes = piano_version(ten, outdir / f"{folio}_C_10lines.wav")
    macer = macer_lines(v_notes)
    m_secs, m_notes = piano_version(macer, outdir / "macer_C.wav")
    marks, total = join([outdir / f"{folio}_C_10lines.wav", outdir / "macer_C.wav"], outdir / f"{folio}_vs_macer_C.wav")
    print(f"2 side by side: Voynich {v_notes} notes ({v_secs:.0f} s), Macer {len(macer)} verses {m_notes} notes "
          f"({m_secs:.0f} s); Macer starts at {int(marks[1][1] // 60)}:{int(marks[1][1] % 60):02d}")

    notes = sung_notes(ten)
    print(f"3 sung: {render_sung(notes, outdir / f'{folio}_C_sung.wav'):.0f} s")
    print(f"4 organum: {render_sung(notes, outdir / f'{folio}_C_organum.wav', organum=True):.0f} s")
