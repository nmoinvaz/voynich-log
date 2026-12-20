"""T101-T104: interval-coded chant (R, compare8, near-variant reuse); stream rho on re-cut Latin;
line/phrase edge distinctiveness. Usage: t101_104.py REPO BIBLES WORK DL"""
import math
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8  # noqa: E402
import mx  # noqa: E402
import vx  # noqa: E402
from t042_syllables import VOW, syllabify  # noqa: E402
from t066_stream import rho  # noqa: E402
from t071_stream_cut import recut  # noqa: E402
from t095_100_battery import reuse  # noqa: E402


def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())


def edge_info(lns):
    """Share of first- and last-symbol entropy explained by place in the line (first/middle/last)."""
    fs, ls = Counter(), Counter()
    for ln in lns:
        if len(ln) < 3:
            continue
        for i, u in enumerate(ln):
            p = "first" if i == 0 else "last" if i == len(ln) - 1 else "mid"
            fs[p, u[0]] += 1; ls[p, u[-1]] += 1
    out = []
    for j in (fs, ls):
        a = Counter(); b = Counter()
        for (p, s), c in j.items():
            a[p] += c; b[s] += c
        out.append((H(a) + H(b) - H(j)) / H(b))
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); c8.setup(sys.argv[1], sys.argv[4])
    ch = mx.sample(mx.load())
    print("## T101/T102: chant coded as signed steps (clipped +-4)\n")
    print(c8.header(), end="")
    res = {}
    for lvl in ("word", "neume"):
        for coding in ("pitch", "interval"):
            pages = mx.chant_text(ch, lvl, coding); fl = mx.flat(pages)
            m, ok = c8.score([u for p in fl for u in p])
            _, e = mx.coupling(fl); w = mx.within_mi(fl)
            res[lvl, coding] = (len(ok), e, w, e / w, reuse(fl))
            print(c8.row(f"Chant {lvl}, {coding}", m, ok))
    print("\n| Chant coding | compare8 | Edge excess | Within MI | R | Near-variant excess |\n|---|---:|---:|---:|---:|---:|")
    for (lvl, coding), (k, e, w, r, ru) in res.items():
        print(f"| {lvl}, {coding} | {k}/8 | {e:+.3f} | {w:.3f} | {r:.2f} | {ru:+.1%} |")

    print("\n## T103: stream rho on texts whose spaces ignore word structure\n")
    lat = vx.bible("Latin")[:30000]
    sy = [s for w in lat for s in syllabify(w, VOW["Latin"])]
    blocks = "".join(lat); blocks = [blocks[i:i + 4] for i in range(0, len(blocks), 4)]
    texts = {"Latin words": lat, "Latin re-cut at random": vx.recut(lat, 1) if hasattr(vx, "recut") else recut(lat, 1),
             "Latin syllables": sy, "Latin 4-letter blocks": blocks}
    print("| Text | Stream rho |\n|---|---:|")
    for n, ws in texts.items():
        r, k = rho([[list(w) for w in ws[i:i + 8]] for i in range(0, len(ws), 8)])
        print(f"| {n} | {r:+.2f} ({k} cells) |")

    print("\n## T104: share of edge-symbol entropy explained by place in line or phrase\n")
    print("| Text | Lines | First-symbol info | Last-symbol info |\n|---|---:|---:|---:|")
    rows = {"Voynich A lines": mx.lines(mx.voynich_text("A")), "Voynich B lines": mx.lines(mx.voynich_text("B")),
            "Timm, 8-word cuts": mx.lines(mx.timm_text()), "Latin, 8-word cuts": mx.lines(mx.lang_text("Latin"))}
    for lvl in ("word", "neume"):
        pg = mx.chant_text(ch, lvl)
        rows[f"Chant {lvl}, phrases (barlines)"] = mx.lines(pg, ("bar", "gap"))
        rows[f"Chant {lvl}, staff lines"] = mx.lines(pg, ("sys", "page", "gap"))
    for n, lns in rows.items():
        f, l = edge_info(lns)
        print(f"| {n} | {sum(len(x) >= 3 for x in lns):,} | {f:.1%} | {l:.1%} |")
