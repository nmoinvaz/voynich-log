"""T383a follow-ups, exploratory (decided after seeing T383a).
1. Clean Voynich positive control: marks first shuffled within (frame, page), which removes any real context effect, then ch written
   sh in 25% of line-final body words holding ch. T383a planted on the real text, where line-final sh is already in deficit.
2. next: plume O/E by the next word's first glyph; CMI z with next words starting with a bench glyph (ch, sh, cKh) left out.
3. prime: z with the prior word restricted to words far from the target's frame word (edit distance >= 3), against near-variants.
Usage: t383_explore.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NPERM]"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t328_gap_junction import lines  # noqa: E402
import t383_context as tc  # noqa: E402

BENCH = {"ch", "sh", "cth", "ckh", "cph", "cfh"}


def lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        c = [i]
        for j, y in enumerate(b, 1): c.append(min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (x != y)))
        p = c
    return p[-1]


def shuffled_marks(L, cmap, r):
    """Voynich lines with each class glyph's mark permuted within (frame, page)."""
    slots = collections.defaultdict(list)
    for i, (lg, pg, ws, gaps, st, en) in enumerate(L):
        for j, w in enumerate(ws):
            norm = tuple(cmap[g][0] if g in cmap else g for g in w)
            for s, g in enumerate(w):
                if g in cmap: slots[((norm, s), pg)].append((i, j, s, g))
    W = [[list(w) for w in l[2]] for l in L]
    for v in slots.values():
        gs = [g for *_, g in v]; r.shuffle(gs)
        for (i, j, s, _), g in zip(v, gs): W[i][j][s] = g
    return [(lg, pg, [tuple(w) for w in W[i]], gaps, st, en) for i, (lg, pg, ws, gaps, st, en) in enumerate(L)]


def only(T, keep):
    out = []
    for t in T:
        u = dict(t); u["ctx"] = {k: v for k, v in t["ctx"].items() if keep(k, v)}; out.append(u)
    return out


if __name__ == "__main__":
    repo, src, outp = Path(sys.argv[1]).resolve(), sys.argv[5], Path(sys.argv[6])
    nperm = int(sys.argv[7]) if len(sys.argv) > 7 else 300; r = random.Random(3833); L = tc.lines(repo / src)
    md = [f"## T383a follow-ups, exploratory ({src})\n", "Decided after seeing T383a. Same statistic and null as T383a.\n",
          "### 1. Clean positive control: marks shuffled within (frame, page), then line-final plume planted\n",
          "| Seed | pos z | O/E line-last |", "|---:|---:|---:|"]
    for k in range(3):
        S = shuffled_marks(L, tc.CLASSES["plume"], r)
        base = tc.measure(tc.tokens(S, tc.CLASSES["plume"]), r, nperm)["vars"]["pos"]
        m = tc.measure(tc.tokens(tc.plant_voynich(S, r), tc.CLASSES["plume"]), r, nperm)["vars"]["pos"]
        md.append(f"| {k} (shuffled only) | {base['z']:.1f} | {base['vals']['last']['oe']:.2f} |")
        md.append(f"| {k} (shuffled + plant) | {m['z']:.1f} | {m['vals']['last']['oe']:.2f} |")
    T = tc.tokens(L, tc.CLASSES["plume"]); m = tc.measure(T, r, nperm)["vars"]["next"]
    md += ["", "### 2. Plume by the next word's first glyph\n", "| Next first glyph | Plume slots | O/E sh | count z |", "|---|---:|---:|---:|"]
    for c, v in sorted(m["vals"].items(), key=lambda x: -x[1]["n"]):
        if v["n"] >= 100: md.append(f"| `{c}` | {v['n']} | {v['oe']:.2f} | {v['z']:+.1f} |")
    m2 = tc.measure(only(T, lambda k, v: k != "next" or v not in BENCH), r, nperm)["vars"]["next"]
    md += ["", f"next z, all: {m['z']:.1f}; next words starting with a bench glyph left out: {m2['z']:.1f} ({m2['n']} slots)\n"]
    md += ["### 3. Priming by distance between the two words\n", "| Class | Prior word | Slots | prime z | O/E after a marked slot |", "|---|---|---:|---:|---:|"]
    for cls in ("plume", "loop"):
        T = tc.tokens(L, tc.CLASSES[cls])
        for name, keep in (("any", lambda d: True), ("near (edit <= 2)", lambda d: d <= 2), ("far (edit >= 3)", lambda d: d >= 3)):
            U = []
            for t in T:
                u = dict(t)
                if t["prior"] is not None and not keep(lev(T[t["prior"]]["word"], t["word"])): u["prior"] = None
                U.append(u)
            p = tc.measure(U, r, nperm)["vars"]["prime"]
            md.append(f"| {cls} | {name} | {p['n']} | {p['z']:.1f} | {p['vals'].get('after-marked', {}).get('oe', float('nan')):.2f} |")
    outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
