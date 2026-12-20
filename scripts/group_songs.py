"""Four renderings of "each glyph is a group of notes" (same page, piano, tempo, on-beat timing).

A neume: glyphs ranked by frequency take chant neume shapes ranked by frequency (Cantus); each
  neume starts on the previous note and steps through D Dorian by its shape.
B neume+entry: same with shape+entry-step neumes (the neume starts a step up, down or level).
C chord: each word is a chord, like a chord symbol: the first glyph after q names the chord on its
  scale degree (D Dorian, vii -> G), every glyph plays one chord tone as an arpeggio.
D tablature: letters are pitches in D Dorian from D3; i and e strokes raise the next letter an
  octave (at most two), as in German organ tablature.
Words start on a beat, the last note of a line holds to the end of its bar.
Usage: group_songs.py ZL_FILE FOLIO LINES OUT_DIR
"""
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import classical  # noqa: E402
import datatypes_screen as ds  # noqa: E402
import guido_songs as gs  # noqa: E402
import neume_test as nt  # noqa: E402
import variants as va  # noqa: E402
from classical import BAR  # noqa: E402
from sonify import ALIAS, DORIAN, ORDER, TOK, lines_of  # noqa: E402

LOW_DEG, HIGH_DEG = -4, 9  # scale degrees from D4: A3 .. F5
classical.CHORDS["Em"] = (40, [4, 7, 11])
TRIAD = ["Dm", "Em", "F", "G", "Am", "G", "C"]  # D Dorian degrees, B dim -> G


def midi(deg):
    return 62 + 12 * (deg // 7) + DORIAN[deg % 7]


def degree_of(g):
    g = ALIAS.get(g, g)
    return ORDER.index(g) - ORDER.index("o") if g in ORDER else None


def layout(played):
    """played: per line, per word (label, [(midi, eighths)]); returns melody, line-end bars, word starts."""
    out, ends, starts, t = [], [], [], 0
    for line in played:
        last = None
        for wn in line:
            starts.append((t, wn))
            for m, d in wn[1]:
                out.append((t, m, d)); last = len(out) - 1; t += d
            t += 1; t += t % 2
        t = -(-t // BAR) * BAR
        if last is not None:
            s, m, _ = out[last]; out[last] = (s, m, t - s)
        ends.append(t // BAR - 1)
    out.append((t, midi(0), BAR))
    return out, ends, starts


def neume_play(lines, table, entry):
    deg, lines_out = 0, []
    for line in lines:
        row = []
        for w in line:
            notes = []
            for g in TOK.findall(w):
                tok = table.get(g)
                if tok is None:
                    continue
                if entry:
                    e, shape = tok.split(":")
                    deg += {"U": 1, "D": -1, "S": 0}[e]
                else:
                    shape = tok
                seq = [deg]
                for s in shape.replace(".", ""):
                    seq.append(seq[-1] + {"U": 1, "D": -1, "S": 0}[s])
                shift = 7 if min(seq) < LOW_DEG else -7 if max(seq) > HIGH_DEG else 0
                seq = [x + shift for x in seq]
                notes += [(midi(x), 1) for x in seq]
                deg = seq[-1]
            row.append((w, notes))
        lines_out.append(row)
    return lines_out


def chord_play(lines):
    prev, lines_out = 69, []
    for line in lines:
        row = []
        for w in line:
            gl = [g for g in TOK.findall(w) if g != "q"]
            root = next((degree_of(g) for g in gl if degree_of(g) is not None), 0)
            name = TRIAD[root % 7]; pcs = classical.CHORDS[name][1]
            notes = []
            for g in gl:
                k = (ORDER.index(ALIAS.get(g, g)) if ALIAS.get(g, g) in ORDER else 0) % 3
                m = va.nearest([pcs[k]], prev); prev = m; notes.append((m, 1))
            row.append(((w, name), notes))
        lines_out.append(row)
    return lines_out


def tab_play(lines):
    lines_out = []
    for line in lines:
        row = []
        for w in line:
            notes, up = [], 0
            for g in TOK.findall(w):
                if g in ("i", "e"):
                    up = min(up + 1, 2); continue
                d = degree_of(g)
                if d is None:
                    continue
                notes.append((midi(d % 7 - 7 + 7 * up), 1)); up = 0
            row.append((w, notes))
        lines_out.append(row)
    return lines_out


def chord_rows(melody, starts):
    bars = melody[-1][0] // BAR + 1
    marks = sorted((s, wn[0][1]) for s, wn in starts)
    rows, cur = [], "Dm"
    for b in range(bars - 1):
        row = []
        for e in range(b * BAR, (b + 1) * BAR):
            for s, name in marks:
                if s == e:
                    cur = name
            row.append(cur)
        rows.append(row)
    rows[-1] = ["A"] * BAR
    return rows + [["D"] * BAR]


if __name__ == "__main__":
    zl, folio, n, outdir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    va.rs.REPO = Path(zl).resolve().parents[2]
    lines = lines_of(zl, folio, n)
    ranked = [r["glyph"] for r in json.load(open(Path(__file__).parent / "glyph_dist.json"))]
    ds.DL = Path(__file__).resolve().parent.parent / "dl"
    rows = ds.chants()
    tables = {}
    for coding in ("shape", "shape+entry"):
        common = [s for s, _ in Counter(t for w in nt.neume_words(rows, coding) for t in w).most_common()]
        tables[coding] = dict(zip(ranked, common))
        print(f"{coding}: " + ", ".join(f"{g}={s}" for g, s in list(tables[coding].items())[:10]) + ", ...")
    files = []
    for name, played in (("A_neume", neume_play(lines, tables["shape"], False)),
                         ("B_neume_entry", neume_play(lines, tables["shape+entry"], True)),
                         ("C_chord", chord_play(lines)), ("D_tablature", tab_play(lines))):
        mel, ends, starts = layout(played)
        chords = chord_rows(mel, starts) if name == "C_chord" else va.harmony(mel, ends, [])
        path = outdir / f"{folio}_groups_{name}.wav"; files.append(path)
        print(f"{name}: {va.render(mel, chords, 0.15, path):.0f} s, {len(mel) - 1} notes")
    marks, total = gs.join(files, outdir / f"{folio}_groups_all.wav", gap=2.5)
    print("; ".join(f"{p} at {int(t // 60)}:{int(t % 60):02d}" for p, t in marks), f"; total {int(total // 60)}:{int(total % 60):02d}")
