"""Version C with glyph roles (from modifier_test.py): letters sing, marks modify.

o a y: notes on Guido's vowel pitches (y as u).  n m: end-of-word forms -> cadence note (D or A,
nearest), 2 beats.  i: one more beat on the next sung note.  ch sh and benched gallows (the h
stroke): grace note one step above the next note.  q: upbeat one step below the word's first note.
e: one more beat ("length") or a quick turn on the next note ("ornament").  Other glyphs silent.
Piano, 4/4, chords and cadences as variants.py. Usage: roles.py ZL_FILE FOLIO LINES OUT_DIR
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import variants as va  # noqa: E402
from classical import BAR  # noqa: E402
from sonify import TOK, lines_of  # noqa: E402

SCALE = {0, 2, 4, 5, 7, 9, 11}
BENCH = {"ch", "sh", "cth", "ckh", "cph", "cfh"}
SING = {"o": "o", "a": "a", "y": "u"}


def step(m, up):
    m += 1 if up else -1
    while m % 12 not in SCALE:
        m += 1 if up else -1
    return m


def melody(lines, e_mode):
    out, ends, t, prev = [], [], 0, 69
    for line in lines:
        for w in line:
            extra, grace, turn, pickup, first = 0, False, False, False, True
            for g in TOK.findall(w):
                if g == "q":
                    pickup = True
                elif g == "i" or (g == "e" and e_mode == "length"):
                    extra += 1
                elif g == "e":
                    turn = True
                elif g in BENCH:
                    grace = True
                elif g in SING or g in ("n", "m"):
                    if g in SING:
                        m, d = va.nearest(va.GUIDO[SING[g]], prev), 1 + extra
                    else:
                        m, d = va.nearest([2, 9], prev), 2 + extra
                    if pickup and first:
                        out.append((t, step(m, False), 1)); t += 1
                    if grace:
                        out.append((t, step(m, True), 0.25)); t += 0.25; d -= 0.25
                    if turn and d >= 1:
                        out += [(t, m, 0.25), (t + 0.25, step(m, True), 0.25)]; t += 0.5; d -= 0.5
                    out.append((t, m, d)); t += d; prev = m
                    extra, grace, turn, pickup, first = 0, False, False, False, False
            t = round(t * 4) / 4 + 1
        t = -(-int(-(-t // 1)) // BAR) * BAR
        ends.append(t // BAR - 1)
    out.append((t, va.nearest([2], prev), BAR))
    return out, ends


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    lines = lines_of(zl, folio, n)
    for e_mode in ("length", "ornament"):
        mel, ends = melody(lines, e_mode)
        path = outdir / f"{folio}_roles_e-{e_mode}.wav"
        secs = va.render(mel, va.harmony(mel, ends, []), 0.15, path)
        print(f"e as {e_mode}: {secs:.0f} s, {len(mel) - 1} notes")


def melody_on_beat(lines, e_mode):
    """Same roles, but every main note sits on the eighth grid: grace notes come just before the
    beat, turns fit inside the note, words start on a quarter beat, and the last note of each line
    holds to the end of its bar instead of a rest."""
    out, ends, t, prev = [], [], 0, 69
    for line in lines:
        last = None
        for w in line:
            extra, grace, turn, pickup, first = 0, False, False, False, True
            for g in TOK.findall(w):
                if g == "q":
                    pickup = True
                elif g == "i" or (g == "e" and e_mode == "length"):
                    extra += 1
                elif g == "e":
                    turn = True
                elif g in BENCH:
                    grace = True
                elif g in SING or g in ("n", "m"):
                    if g in SING:
                        m, d = va.nearest(va.GUIDO[SING[g]], prev), 1 + extra
                    else:
                        m, d = va.nearest([2, 9], prev), 2 + extra
                    if pickup and first:
                        out.append((t, step(m, False), 1)); t += 1
                    if grace:
                        out.append((t - 0.2, step(m, True), 0.2))
                    if turn and d >= 1:
                        out += [(t, m, 0.5), (t + 0.5, step(m, True), 0.25)]
                        out.append((t + 0.75, m, d - 0.75))
                    else:
                        out.append((t, m, d))
                    last = len(out) - 1; t += d; prev = m
                    extra, grace, turn, pickup, first = 0, False, False, False, False
            t += 1; t += t % 2
        t = -(-t // BAR) * BAR
        if last is not None:
            s, m, _ = out[last]; out[last] = (s, m, t - s)
        ends.append(t // BAR - 1)
    out.append((t, va.nearest([2], prev), BAR))
    return out, ends


def render_on_beat(lines, folio, outdir):
    for e_mode in ("length", "ornament"):
        mel, ends = melody_on_beat(lines, e_mode)
        path = outdir / f"{folio}_roles2_e-{e_mode}.wav"
        secs = va.render(mel, va.harmony(mel, ends, []), 0.15, path)
        print(f"on beat, e as {e_mode}: {secs:.0f} s, {len(mel) - 1} notes")
