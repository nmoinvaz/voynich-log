"""T422c: is there untouched data that can decide B's recto page-head lead (T413f, T418a)? Count first, test only if it has power.
Scribe's process: a scribe who treats each new leaf as a fresh start opens the recto with more display (p/f gallows) than the verso.
B's lead (recto .068 / .070 vs verso .055 / .056, dbar +.012 / +.014, 36 leaves) was seen after the fact; A, the only other layout,
gave an interval (-.018 to +.016) that cannot exclude a B-sized gap; later heads carry no recto lead (T418f).
Question: which B page heads were not in T418a's 36 leaves, and could they detect a B-sized recto excess?
Units: page heads as T418a (first line of the page's first paragraph, 2+ lines; a side with several panels used its first panel only).
Untouched = B heads not on a leaf T418a used. Power: Latin Bible poured into the ZL lines (20 pours, as T418a); recto heads among the
untouched get the B-sized excess (+.012) by T418a's plant (Latin words holding p or f, q .08, as T418a's calibration); test = sign
flips over untouched leaves with both sides, else a two-sample permutation of side labels over untouched heads (one-sided, 2000 draws).
Rule, fixed before running: test the Voynich only if the plant is detected (p <= .05) in at least 10 of 20 pours; otherwise report
that the lead cannot be decided on this manuscript and do not compute the Voynich's untouched recto/verso difference.
Usage: t422c_recto_untouched.py REPO BIBLES WORK DL OUT.md"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t413d_page_head import m1  # noqa: E402
from t418a_recto_head import NPOUR, leaves, page_heads, plant, side  # noqa: E402

Q, NDRAW, SEED = .08, 2000, 4223


def untouched(LL):
    PH = page_heads(LL); used = {x for v in leaves(PH).values() for x in v}
    return PH, {pg: i for pg, i in PH.items() if pg not in used}


def test(LL, U, r):
    """One-sided p for rectos ahead among untouched heads: sign flips over leaves with both sides, else a label permutation."""
    LV = leaves(U)
    if len(LV) >= 5:
        d = [m1(LL[U[a]][2]) - m1(LL[U[b]][2]) for a, b in LV.values()]; obs = statistics.mean(d)
        ge = sum(statistics.mean(x if r.random() < .5 else -x for x in d) >= obs for _ in range(NDRAW)); return obs, (1 + ge) / (NDRAW + 1)
    v = [(side(pg)[1], m1(LL[i][2])) for pg, i in U.items()]; lab = [s for s, _ in v]; x = [m for _, m in v]
    def diff(lb):
        a = [m for s, m in zip(lb, x) if s == "r"]; b = [m for s, m in zip(lb, x) if s == "v"]
        return statistics.mean(a) - statistics.mean(b) if a and b else 0.0
    obs = diff(lab); ge = 0
    for _ in range(NDRAW): p = lab[:]; r.shuffle(p); ge += diff(p) >= obs
    return obs, (1 + ge) / (NDRAW + 1)


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; latpf = sorted({tuple(w) for w in lat if "p" in w or "f" in w})
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = lines(repo / "voynich_20261028/data/IT2a-n.txt")
    md = ["## T422c: can B's recto page-head lead be decided on untouched pages?\n",
          "| Text | Layout | Pages | Page heads | Heads on T418a's leaves | Untouched heads | Untouched leaves with both sides | Untouched heads |",
          "|---|---|---:|---:|---:|---:|---:|---|"]
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            LL = [l for l in L if l[0] == lg]; PH, U = untouched(LL)
            md.append(f"| {name} | {lg} | {len({l[1] for l in LL})} | {len(PH)} | {len(PH) - len(U)} | {len(U)} | {len(leaves(U))} | {', '.join(sorted(U))} |")
    ZB = [l for l in ZL if l[0] == "B"]; _, UB = untouched(ZB)
    off = len(lat) // NPOUR; det, adds = 0, []
    for k in range(NPOUR):
        P = [l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == "B"]
        base, _ = test(P, UB, random.Random(SEED + k)); X = plant(P, UB, latpf, Q, random.Random(4180 + k))
        obs, p = test(X, UB, random.Random(SEED + k)); det += p <= .05; adds.append(obs - base)
    ok = det >= 10
    md += ["", f"Power (B, Latin in the ZL lines, {NPOUR} pours): recto heads among the {len(UB)} untouched get T418a's plant (q {Q}); mean added "
           f"difference {statistics.mean(adds):+.4f}; detected (p <= .05) in {det}/{NPOUR} (bar 10).", ""]
    if ok:
        for name, L in (("ZL", ZL), ("IT2a", IT)):
            LL = [l for l in L if l[0] == "B"]; _, U = untouched(LL); obs, p = test(LL, U, r)
            md.append(f"- Voynich {name} B untouched: recto minus verso {obs:+.4f}, p {p:.4f}.")
    else:
        md.append("- Verdict: cannot be decided. The plant is not found on the untouched heads, so the Voynich's untouched difference was "
                  "not computed. B has no other page heads, A cannot exclude a B-sized gap (T418a), and later heads do not carry it (T418f).")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
