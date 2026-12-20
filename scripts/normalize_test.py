"""Can a normalized melody explain one-way glyph order? Exploratory, rule fixed before running (2026-12-17).

Version 1, circular steps: each glyph is the step from the previous note counted upward modulo 7
(a step down by 1 is written as up 6). Every move is then 'up'. Measure: two-way balance of glyph
neighbors (scale_direction.balance). Voynich A/B: 0.11 / 0.07. Rule: the version can explain the
one-way order only if chant written this way has balance < 0.3.
Version 2, sorted sets: each Voynich word lists the distinct pitches of a sung syllable (or sung
word) from low to high, like a chord written in one line. One-way order is automatic. Rule: fits
only if, against Voynich A or B, all of these are within +-20%: mean word length, next-symbol bits,
place info share, top-10 word share, types per 10k; and the repeat bar of round 2 passes
(lag 1 >= 1.06, lag 2 >= 1.17, mean 3-10 >= 1.09).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402
import song_check as sc  # noqa: E402
from scale_direction import balance  # noqa: E402

TOL = 0.20


def fp(words):
    n, m, sd, k, h1, h2, mi, share = sc.fingerprint(words)
    units = ["".join(w) for w in words]
    p = rs.ratios(units, range(1, 11))
    return {"length": m, "next bits": h2, "place share": mi, "top-10": share,
            "types/10k": len(set(units[:10_000])), "lag1": p[0], "lag2": p[1], "mean3-10": sum(p[2:]) / 8}


def fits(c, v):
    keys = ["length", "next bits", "place share", "top-10", "types/10k"]
    close = all(abs(c[k] / v[k] - 1) <= TOL for k in keys)
    rep = c["lag1"] >= 1.06 and c["lag2"] >= 1.17 and c["mean3-10"] >= 1.09
    return close and rep


if __name__ == "__main__":
    ch = ds.chants()
    print("Version 1: circular steps (mod 7)\n")
    seven = {p: i % 7 for i, p in enumerate(ds.PITCH)}
    words = []
    for w in sc.melody_words(ch, "word")[:60_000]:
        steps = [str((seven[b] - seven[a]) % 7) for a, b in zip(w, w[1:])]
        if steps:
            words.append(steps)
    b, s = balance(words)
    print(f"Chant as upward steps mod 7: balance {b:.2f} (rule: < 0.3 to explain Voynich 0.07-0.11)")
    print(f"  busiest pairs: {s}\n")

    print("Version 2: sorted pitch sets\n")
    vy = rs.voynich_by_language()
    ref = {f"Voynich {L}": fp([sc.TOK.findall(w) for w in vy[L]]) for L in "AB"}
    cand = {}
    for level in ("syllable", "word"):
        sets = [sorted(set(w), key=ds.PITCH.index) for w in sc.melody_words(ch, level)[:60_000]]
        cand[f"Chant sung {level}, sorted set"] = fp(sets)
    cols = ["length", "next bits", "place share", "top-10", "types/10k", "lag1", "lag2", "mean3-10"]
    print("| Text | " + " | ".join(cols) + " | Fits A | Fits B |\n|---|" + "---:|" * len(cols) + "---|---|")
    for name, f in list(ref.items()) + list(cand.items()):
        cells = [f"{f[c]:.1%}" if c in ("place share", "top-10") else f"{f[c]:,.0f}" if c == "types/10k" else f"{f[c]:.2f}" for c in cols]
        fa = fb = ""
        if name in cand:
            fa, fb = ("yes" if fits(f, ref[f"Voynich {L}"]) else "no" for L in "AB")
        print(f"| {name} | " + " | ".join(cells) + f" | {fa} | {fb} |")
