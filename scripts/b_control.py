"""Version B (glyph = chant neume with entry step, matched by frequency rank) on the Voynich, on
Macer's Latin herbal and on the same Voynich page with its glyphs shuffled. Distance of each
melody's step sizes from real chant (total variation, steps -5..+5, bigger pooled): 0 = identical.
Renders the Macer version for listening. Usage: b_control.py ZL_FILE FOLIO OUT_DIR"""
import random, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, group_songs as gr, guido_songs as gs, neume_test as nt, variants as va  # noqa: E401,E402
from sonify import TOK, lines_of  # noqa: E402

def steps(degs):
    c = Counter(max(-6, min(6, b - a)) for a, b in zip(degs, degs[1:])); n = sum(c.values())
    return {k: v / n for k, v in c.items()}

def tv(p, q):
    return 0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in set(p) | set(q))

def table_for(lines, neumes):
    ranked = [g for g, _ in Counter(g for l in lines for w in l for g in TOK.findall(w)).most_common()]
    return dict(zip(ranked, neumes))

def degrees(played):
    inv = {gr.midi(d): d for d in range(-14, 21)}
    return [inv[m] for line in played for _, notes in line for m, _ in notes]

if __name__ == "__main__":
    zl, folio, outdir = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    va.rs.REPO = Path(zl).resolve().parents[2]
    ds.DL = Path(__file__).resolve().parent.parent / "dl"
    rows = ds.chants()
    neumes = [s for s, _ in Counter(t for w in nt.neume_words(rows, "shape+entry") for t in w).most_common()]
    real = []
    for w in nt.neume_words(rows, "pitch")[:100_000]:
        real += [nt.PITCH.index(c) for n in w for c in n]
    ref = steps(real)
    page = lines_of(zl, folio, 999)
    n_glyphs = sum(len(TOK.findall(w)) for l in page for w in l)
    macer, count = [], 0
    for l in gs.macer_lines(10 ** 6):
        macer.append(l); count += sum(len(TOK.findall(w)) for w in l)
        if count >= n_glyphs: break
    r = random.Random(0); flat = [g for l in page for w in l for g in TOK.findall(w)]; r.shuffle(flat)
    it = iter(flat); shuffled = [["".join(next(it) for _ in TOK.findall(w)) for w in l] for l in page]
    print("| Text | Glyphs | Notes | Steps like real chant (distance, 0 = identical) | Same note | Step | Leap |\n|---|---:|---:|---:|---:|---:|---:|")
    for name, lines in ((f"Voynich {folio}, whole page", page), ("Same page, glyphs shuffled", shuffled),
                        ("Macer, Latin herbal", macer)):
        played = gr.neume_play(lines, table_for(lines, neumes), True)
        d = degrees(played); s = steps(d)
        same = s.get(0, 0); stp = s.get(1, 0) + s.get(-1, 0)
        print(f"| {name} | {sum(len(TOK.findall(w)) for l in lines for w in l):,} | {len(d):,} | {tv(s, ref):.2f} | "
              f"{same:.0%} | {stp:.0%} | {1 - same - stp:.0%} |")
    print(f"| Real chant (Cantus) | | {len(real):,} | 0.00 | {ref.get(0, 0):.0%} | {ref.get(1, 0) + ref.get(-1, 0):.0%} | "
          f"{1 - ref.get(0, 0) - ref.get(1, 0) - ref.get(-1, 0):.0%} |")
    ten_v = lines_of(zl, folio, 10); n10 = sum(len(TOK.findall(w)) for l in ten_v for w in l)
    ten_m, count = [], 0
    for l in macer:
        ten_m.append(l); count += sum(len(TOK.findall(w)) for w in l)
        if count >= n10: break
    files = []
    for name, lines, tab_src in (("voynich", ten_v, page), ("macer", ten_m, macer)):
        played = gr.neume_play(lines, table_for(tab_src, neumes), True)
        mel, ends, _ = gr.layout(played)
        p = outdir / f"{folio}_B_{name}.wav"; files.append(p)
        print(f"render {name}: {va.render(mel, va.harmony(mel, ends, []), 0.15, p):.0f} s")
    marks, _ = gs.join(files, outdir / f"{folio}_B_voynich_vs_macer.wav", gap=2.5)
    print("Macer starts at " + f"{int(marks[1][1] // 60)}:{int(marks[1][1] % 60):02d}")
