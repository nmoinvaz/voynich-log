"""Post hoc, counts only: what other merges remove, to see what a follow-up could match. Computes no link value."""
import t1779_lib as N

N.self_test()
vms = N.T.L.voynich()


def keep_ends(w):
    return (w[0], w[-1]) if len(w) >= 3 else tuple(w)


def one_class(w):
    return (w[0], *("O" for _ in w[1:-1]), w[-1]) if len(w) >= 3 else tuple(w)


def classed_runs(w):
    return (w[0], *N.T.runs_letters(N.three_classes(w)[1:-1]), w[-1]) if len(w) >= 3 else tuple(w)


MERGES = (
    ("interior", "drop the second and second-to-last glyphs", lambda w: N.drop_second(N.drop_penultimate(w)) if len(w) >= 4 else N.drop_second(w)),
    ("interior", "3 classes, then collapse equal neighbors", classed_runs),
    ("interior", "one class for every interior glyph", one_class),
    ("interior", "drop every interior glyph", keep_ends),
    ("edge", "twin step only", N.T.runs),
    ("edge", "drop the first glyph", lambda w: N.T.cut(w, 1, 0)),
    ("edge", "drop the last glyph", lambda w: N.T.cut(w, 0, 1)),
    ("edge", "drop both ends", lambda w: N.T.cut(w, 1, 1)),
)

rows = [dict(side=side, merge=name, shares={k[-1]: N.removed(vms[k], f)["share"] for k in ("IT A", "IT B")})
        for side, name, f in MERGES]
md = ["# T1779 post hoc: types removed by other merges, IT2a (counts only, not deciding)\n",
      "| Side | Merge | Removed A | Removed B | In 60 to 65% in both |", "|---|---|---:|---:|---|"]
md += [f"| {r['side']} | {r['merge']} | {r['shares']['A']:.2%} | {r['shares']['B']:.2%} | "
       f"{'yes' if all(N.LOW <= v <= N.HIGH for v in r['shares'].values()) else 'no'} |" for r in rows]
N.write("posthoc", dict(rows=rows), md)
print("\n".join(md))
