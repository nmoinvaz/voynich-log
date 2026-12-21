"""T418f: does B's recto lead reach the later paragraph heads, or only the page head?
Scribe's process: T413f and T418a saw B rectos open with more p/f gallows than versos of the same leaf (+.012 / +.014, p .057 / .037,
exploratory). Two habits could give that. A leaf-start habit: only the first line of a fresh leaf's front gets the extra display. A
side habit: the recto is written with more display throughout (another sitting, pen or care), so its later paragraph heads carry more
p/f too. The later heads by side have not been looked at, so they are fresh lines for this question.
Falsifier of the side habit: later paragraph heads on B rectos carry no more p/f than those on the versos of the same leaves.
Later heads: first lines of a page's paragraphs of 2+ lines after its first paragraph (T418a's paragraph split). Per page, mean p/f
share (p, f, cph, cfh) over its later heads; per leaf with later heads on both sides, d = recto minus verso; dbar = mean d. Null: sign
flips per leaf (10000 draws), one-sided p for rectos ahead; 95% CI: leaves resampled (5000 draws).
Controls (B, Latin Bible poured into the ZL lines, 20 pours at evenly spaced offsets): negative, no plant: false alarms (p <= .05) at
most 3 of 20; positive, recto later heads get +.011 (each word replaced with probability q by a Latin p/f word; q the smallest of .02,
.04, ... whose mean added dbar reaches .011): detected (p <= .05) in at least 10 of 20.
Rule, fixed before running (B). Control-failed if a control fails. Else: supported (a side habit: rectos carry more display in later
heads too) if p <= .01 in ZL and IT2a; refuted (the lead does not reach later heads) if the CI's upper end is below .011 in both; else
undecided. A is descriptive.
Usage: t418f_recto_later_heads.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t413d_page_head import m1  # noqa: E402
from t418a_recto_head import ci, leaves, paragraphs, side, signflip  # noqa: E402

NPOUR, LEAD, SEED = 20, .011, 4186


def later_heads(L):
    """page -> line indices of later paragraph heads (paragraphs of 2+ lines after the page's first paragraph)."""
    out, seen = collections.defaultdict(list), set()
    for p in paragraphs(L):
        pg = L[p[0]][1]
        if pg not in seen: seen.add(pg); continue
        if len(p) >= 2: out[pg].append(p[0])
    return dict(out)


def diffs(L, LH, LV): return [statistics.mean(m1(L[i][2]) for i in LH[r]) - statistics.mean(m1(L[i][2]) for i in LH[v]) for r, v in LV.values()]


def plant(L, LH, latpf, q, r):
    rh = {i for pg, ix in LH.items() if side(pg)[1] == "r" for i in ix}
    return [(lg, pg, [r.choice(latpf) if r.random() < q else w for w in ws] if i in rh else ws, gaps, st, en)
            for i, (lg, pg, ws, gaps, st, en) in enumerate(L)]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; latpf = sorted({tuple(w) for w in lat if "p" in w or "f" in w})
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = lines(repo / "voynich_20261028/data/IT2a-n.txt")
    ZB = [l for l in ZL if l[0] == "B"]; LHB = later_heads(ZB); LVB = leaves(LHB)
    off = len(lat) // NPOUR; pours = [[l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == "B"] for k in range(NPOUR)]
    neg = [signflip(diffs(P, LHB, LVB), r)[1] for P in pours]; fa = sum(p <= .05 for p in neg)
    base = [statistics.mean(diffs(P, LHB, LVB)) for P in pours]; q, pos, add = None, [], 0
    for qq in [.02 * k for k in range(1, 26)]:
        dd = [diffs(plant(P, LHB, latpf, qq, random.Random(SEED + k)), LHB, LVB) for k, P in enumerate(pours)]
        add = statistics.mean(statistics.mean(d) - b for d, b in zip(dd, base))
        if add >= LEAD: q = qq; pos = [signflip(d, r)[1] for d in dd]; break
    det = sum(p <= .05 for p in pos); ctl = fa <= 3 and q is not None and det >= 10
    md = ["## T418f: does B's recto lead reach the later paragraph heads?\n",
          "Later heads = first lines of a page's 2+ line paragraphs after its first paragraph. d = mean p/f share of a recto's later heads minus "
          "the verso's, same leaf. Null: sign flips per leaf; one-sided p for rectos ahead. CI: leaves resampled.\n",
          "| Control (B, Latin in the ZL lines, 20 pours) | Leaves | Result | Bar |", "|---|---:|---|---|",
          f"| Negative: no plant | {len(LVB)} | false alarms {fa}/20 (p <= .05); mean dbar {statistics.mean(base):+.4f} | at most 3 |",
          f"| Positive: recto later heads +{LEAD} (q {q}, mean added {add:+.4f}) | {len(LVB)} | detected {det}/20 (p <= .05) | at least 10 |",
          "", f"Controls: {'pass' if ctl else 'FAIL'}.\n",
          "| Text | Layout | Leaves | Recto later heads p/f | Verso later heads p/f | dbar | 95% CI | p (rectos ahead) |", "|---|---|---:|---:|---:|---:|---|---:|"]
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "BA":
            LL = [l for l in L if l[0] == lg]; LH = later_heads(LL); LV = leaves(LH); d = diffs(LL, LH, LV)
            rm = statistics.mean(statistics.mean(m1(LL[i][2]) for i in LH[a]) for a, _ in LV.values())
            vm = statistics.mean(statistics.mean(m1(LL[i][2]) for i in LH[b]) for _, b in LV.values())
            obs, p = signflip(d, r); lo, hi = ci(d, r); res[(name, lg)] = (p, hi)
            md.append(f"| Voynich {name} | {lg}{'' if lg == 'B' else ' (descriptive)'} | {len(LV)} | {rm:.3f} | {vm:.3f} | {obs:+.4f} | {lo:+.4f} to {hi:+.4f} | {p:.4f} |")
            print(md[-1], file=sys.stderr, flush=True)
    a, b = res[("ZL", "B")], res[("IT2a", "B")]
    v = ("control-failed" if not ctl else "supported (rectos carry more display in later heads too)" if a[0] <= .01 and b[0] <= .01 else
         "refuted (the recto lead does not reach later heads)" if a[1] < LEAD and b[1] < LEAD else "undecided")
    md += ["", f"- B: p ZL {a[0]:.4f}, IT2a {b[0]:.4f}; CI upper ZL {a[1]:+.4f}, IT2a {b[1]:+.4f} (bar {LEAD}): {v}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
