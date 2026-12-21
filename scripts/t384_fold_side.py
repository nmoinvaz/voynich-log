"""T384a: do line ends crowd on the fold side of the leaf? A verso's line ends meet the fold (gutter); a recto's meet the open
outer margin. If line-end forms answer a lack of space, they rise on versos.
M1: last word ends in m. M2: last word's length minus the mean length of the line's other words (lines of 3+ words).
D = verso mean minus recto mean, both centered within (leaf, words-per-line class); null permutes side within those strata.
Controls: Latin Bible poured into the same lines, plain and with the last letter rewritten as m on versos at rate Q.
The line-level null (test) failed its controls; the leaf-level null (leaf_test) is the exploratory redesign.
Usage: t384_fold_side.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md [NFLIP]"""
import random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, CPERM, Q, OFFSETS = 2000, 1000, .045, (0, 90000, 180000, 270000, 360000)


def wcls(n): return 0 if n <= 5 else 1 if n <= 8 else 2


def units(L, fx, langs="AB"):
    """(stratum, side, x) per eligible line: single-panel leaf, not a paragraph's last line, 2+ words."""
    out = []
    for lg, pg, ws, gaps, st, en in L:
        m = re.fullmatch(r"f(\d+)([rv])", pg)
        if not m or en or len(ws) < 2 or lg not in langs: continue
        x = fx(ws)
        if x is not None: out.append(((m[1], wcls(len(ws))), m[2], x))
    return out


def m1(ws): return 1. if ws[-1][-1] == "m" else 0.
def m2(ws): return None if len(ws) < 3 else len(ws[-1]) - statistics.mean(len(w) for w in ws[:-1])
def endg(g): return lambda ws: 1. if ws[-1][-1] == g else 0.


def test(U, r, nperm):
    by = {}
    for s, side, x in U: by.setdefault(s, []).append((side, x))
    by = {s: v for s, v in by.items() if {"r", "v"} <= {a for a, _ in v}}
    cen, kv = [], []
    for v in by.values():
        mu = statistics.mean(x for _, x in v); c = [x - mu for _, x in v]; cen.append(c); kv.append(sum(a == "v" for a, _ in v))
    nv, n = sum(kv), sum(len(c) for c in cen); nr = n - nv
    if not nv or not nr: return None
    f = 1 / nv + 1 / nr
    obs = sum(x - statistics.mean(xx for _, xx in v) for v in by.values() for a, x in v if a == "v") * f
    null = [sum(sum(r.sample(c, k)) for c, k in zip(cen, kv)) * f for _ in range(nperm)]
    sd = statistics.pstdev(null) or 1e-9; mu = statistics.mean(null)
    raw = lambda side: statistics.mean([x for v in by.values() for a, x in v if a == side])
    return dict(leaves=len({s[0] for s in by}), nv=nv, nr=nr, rv=raw("v"), rr=raw("r"), d=obs, z=(obs - mu) / sd, lo=obs - 1.96 * sd, hi=obs + 1.96 * sd)


def plant(L, q, r):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        m = re.fullmatch(r"f(\d+)([rv])", pg)
        if m and m[2] == "v" and not en and len(ws) >= 2 and ws[-1][-1] != "m" and r.random() < q:
            ws = ws[:-1] + [tuple(ws[-1][:-1]) + ("m",)]
        out.append((lg, pg, ws, gaps, st, en))
    return out


def leaf_test(U, r, nflip):
    """Leaf as the unit: per leaf, precision-weighted mean over strata of (verso mean - recto mean); null flips whole leaves."""
    by = {}
    for s, side, x in U: by.setdefault(s[0], {}).setdefault(s[1], {"r": [], "v": []})[side].append(x)
    d, w = [], []
    for cl in by.values():
        num = den = 0.
        for g in cl.values():
            if g["r"] and g["v"]:
                wc = 1 / (1 / len(g["r"]) + 1 / len(g["v"])); num += wc * (statistics.mean(g["v"]) - statistics.mean(g["r"])); den += wc
        if den: d.append(num / den); w.append(den)
    W = sum(w); obs = sum(a * b for a, b in zip(d, w)) / W
    null = [sum(a * b * (1 if r.random() < .5 else -1) for a, b in zip(d, w)) / W for _ in range(nflip)]
    sd = statistics.pstdev(null) or 1e-9
    nv = sum(1 for s, side, x in U if side == "v"); nr = len(U) - nv
    raw = lambda side: statistics.mean([x for s, a, x in U if a == side])
    return dict(leaves=len(d), nv=nv, nr=nr, rv=raw("v"), rr=raw("r"), d=obs, z=obs / sd, lo=obs - 1.96 * sd, hi=obs + 1.96 * sd)


if __name__ == "__main__":
    repo, bib, src, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[5], Path(sys.argv[6])
    nflip = int(sys.argv[7]) if len(sys.argv) > 7 else 10000; r = random.Random(384)
    L = lines(repo / src)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; need = sum(len(l[2]) for l in L)
    md = [f"## T384a (exploratory redesign): line ends on the fold side, leaf as the unit ({src})\n",
          "The posted line-level rule failed its controls (pages cluster; see #28). Redesign after the Voynich rows had been printed once, so "
          "exploratory: single-panel leaves, paragraph lines except each paragraph's last, 2+ words; per leaf, precision-weighted mean over "
          f"words-per-line strata (2-5 / 6-8 / 9+) of verso minus recto; D = weighted mean over leaves; null flips whole leaves ({nflip} draws).\n",
          "### Controls: Latin Bible poured into the same lines (M1 = last word ends in m)\n",
          "| Pour offset | Plain D | z | Planted q .045: D | z | Planted q .09: D | z |", "|---|---:|---:|---:|---:|---:|---:|"]
    cnt = {"plain": 0, .045: 0, .09: 0}; ds = {.045: [], .09: []}
    for off in OFFSETS:
        P = pour(L, lat[off:off + need]); a = leaf_test(units(P, m1), r, nflip); cnt["plain"] += abs(a["z"]) >= 1.96; row = [f"| {off} | {a['d']:+.3f} | {a['z']:.2f}"]
        for q in (.045, .09):
            b = leaf_test(units(plant(P, q, r), m1), r, nflip); cnt[q] += b["z"] >= 1.96; ds[q].append(b["d"] - a["d"]); row.append(f"{b['d']:+.3f} | {b['z']:.2f}")
        md.append(" | ".join(row) + " |")
    md += ["", f"- False alarms (plain |z| >= 1.96): {cnt['plain']}/5. Planted effect detected (z >= 1.96): q .045 {cnt[.045]}/5 "
           f"(mean planted rise {statistics.mean(ds[.045]):+.3f}), q .09 {cnt[.09]}/5 (rise {statistics.mean(ds[.09]):+.3f}).\n",
           "### Voynich (exploratory)\n", "| Measure | Layout | Leaves | Lines v / r | Raw v / r | D | 95% interval | z |", "|---|---|---:|---|---|---:|---|---:|"]
    for name, fx in (("M1 ends in m", m1), ("M2 last-word shortening", m2)):
        for lay in ("AB", "A", "B"):
            t = leaf_test(units(L, fx, lay), r, nflip)
            md.append(f"| {name} | {lay} | {t['leaves']} | {t['nv']} / {t['nr']} | {t['rv']:.3f} / {t['rr']:.3f} | {t['d']:+.3f} | "
                      f"{t['lo']:+.3f} to {t['hi']:+.3f} | {t['z']:.2f} |")
    md += ["", "Last glyph by side (A+B, same design):\n", "| Last glyph | Raw v / r | D | z |", "|---|---|---:|---:|"]
    for g in ("y", "n", "l", "r", "s", "m", "o"):
        t = leaf_test(units(L, endg(g)), r, nflip); md.append(f"| `{g}` | {t['rv']:.3f} / {t['rr']:.3f} | {t['d']:+.3f} | {t['z']:.2f} |")
    outp.write_text("\n".join(md)); print("\n".join(md))
