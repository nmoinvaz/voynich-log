"""E3b (exploratory): B hapax post-hoc-insertion signature without paragraph first lines, and matched on the first-line flag.
Usage: nulls_hapax_firstline.py REPO BIBLES WORK DL OUT.md"""
import math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import nulls_screen as NS  # noqa: E402
import nulls_mix as MX  # noqa: E402
import nulls_class as NC  # noqa: E402
import nulls_hapax_explore as E  # noqa: E402
import nulls_hapax_confirm as C  # noqa: E402

T = NS.T


def token_sides_fl(paras):
    """E.token_sides plus the first-line flag (line 0 of its paragraph) in place of the page."""
    tb = [NS.tables(paras, 0), NS.tables(paras, 1)]; out = []
    for pi, p in enumerate(paras):
        t = tb[1 - pi % 2]
        for li, l in enumerate(p["lines"]):
            for k in range(1, len(l) - 1):
                w, x, y = l[k], l[k - 1][-1], l[k + 1][0]
                pxf, px = MX.prob(t["left"], w[0], x); pyl, py = MX.prob(t["right"], w[-1], y); pyx, pyb = MX.prob(t["bridge"], x, y)
                out.append((w, li == 0, (math.log(px / pxf), math.log(pyx / pyb), math.log(py / pyl))))
    return out


if __name__ == "__main__":
    T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); hdr = T.headers(repo); md = []
    for name, rows in (("ZL", T.zl_lines(repo)), ("IT2a", C.lines_from(repo / "voynich_20261028/data/IT2a-n.txt"))):
        for lg in "BA":
            P = T.build(rows, lg, hdr); cl, _, _ = NC.classes(P); hap = cl["C3 hapax"]; L = token_sides_fl(P)
            share = sum(hap(w) for w, fl, _ in L if fl) / max(1, sum(fl for _, fl, _ in L)), sum(hap(w) for w, fl, _ in L if not fl) / max(1, sum(not fl for _, fl, _ in L))
            for label, LL, key in (("all lines, (F,L)", L, lambda w, f: (w[0], w[-1])), ("all lines, (F,L,first-line)", L, lambda w, f: (w[0], w[-1], f)),
                                   ("first lines removed, (F,L)", [t for t in L if not t[1]], lambda w, f: (w[0], w[-1])),
                                   ("first lines only, (F,L)", [t for t in L if t[1]], lambda w, f: (w[0], w[-1]))):
                r = random.Random(81); c = [E.shift(LL, hap, key, s, r) for s in range(3)]
                md.append(f"| {name} | {lg} | {label} | {c[0][2]} | " + " | ".join(f"{z:.1f} ({m:+.3f})" for z, m, _ in c) + " |")
                print(md[-1], file=sys.stderr, flush=True)
            md.append(f"| {name} | {lg} | hapax share of mid-line tokens: first lines {share[0]:.3f}, other lines {share[1]:.3f} | | | | |")
    head = ["## E3b (exploratory): hapax signature and paragraph first lines\n", "| Transcription | Layout | Tokens used, matching | Hapax tokens | Left unlinked | Bridge linked | Right unlinked |",
            "|---|---|---|---:|---:|---:|---:|"]
    Path(sys.argv[5]).write_text("\n".join(head + md) + "\n")
