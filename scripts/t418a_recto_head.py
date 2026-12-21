"""T418a: does a recto open with a stronger page head than the verso of the same leaf? Fixed rule in A; B is exploratory.
Scribe's process: a scribe who treats each new leaf as a fresh start (the recto is the first page of the leaf; the verso continues on
its back) writes the recto's first line with more display (p/f gallows, F440) than the verso's. Whether bound or written on a flat sheet,
the recto is the right-hand page of its spread, so the habit could also be a right-page habit. T413f saw rectos ahead in B (.064-.066 vs
.052-.055) after the fact, so B is the source of the lead and only A can test it. A's side means for pages with 2+ paragraph heads were
printed in T413f's descriptive table (.066 vs .062-.063), so A is not blind: this run widens the set to every page with a page head.
Falsifier: in A, recto and verso heads of the same leaf carry the same p/f share.
Page head: the first line of a page's first paragraph, when that paragraph has 2+ lines (as T413d). Leaf: folio number; a side with
several panels uses its first panel. Measure m1 = p/f share of the head line's glyph units (p, f, cph, cfh), as T413d. Per leaf with
both heads d = m1(recto) - m1(verso); dbar = mean d. Null: sign flips per leaf (10000 draws); one-sided p for dbar > 0. 95% CI: leaves
resampled (5000 draws).
Controls (A, Latin Bible poured into the ZL lines, 20 pours starting at evenly spaced offsets):
  negative: no plant; false alarms (p <= .05) in at most 3 of 20;
  positive: recto heads get a B-sized excess (+.011): each word replaced, with probability q, by a Latin word holding p or f; q is the
  smallest of .02, .04, ... whose mean added dbar over the 20 pours reaches .011. Detected (p <= .05) in at least 10 of 20.
Rule, fixed before running (A only). Control-failed if either control fails. Else: supported (rectos carry a stronger head) if p <= .01
in ZL and IT2a; refuted (no B-sized recto excess) if the CI's upper end is below .011 in both; else undecided.
Exploratory: the same test in B; head means by side and by half of the quire ($F a-f: recto on the sheet's outer face; u-z: inner face).
Usage: t418a_recto_head.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from anomaly_map import headers  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t413d_page_head import m1  # noqa: E402

NDRAW, NBOOT, NPOUR, LEAD, SEED = 10000, 5000, 20, .011, 418


def paragraphs(L):
    """Paragraphs as lists of line indices into L, split as T413d does (paragraph flags and page changes)."""
    paras, cur = [], []
    for i, l in enumerate(L):
        if (l[4] or (cur and L[cur[-1]][1] != l[1])) and cur: paras.append(cur); cur = []
        cur.append(i)
        if l[5]: paras.append(cur); cur = []
    if cur: paras.append(cur)
    return paras


def page_heads(L):
    """page -> index into L of its head line (first line of the page's first paragraph, which has 2+ lines)."""
    out, seen = {}, set()
    for p in paragraphs(L):
        pg = L[p[0]][1]
        if pg in seen: continue
        seen.add(pg)
        if len(p) >= 2: out[pg] = p[0]
    return out


def side(pg):
    m = re.match(r"f(\d+)([rv])(\d?)", pg); return int(m[1]), m[2], int(m[3] or 0)


def leaves(pages):
    """folio -> (recto page, verso page), first panel of each side, only folios with both."""
    by = collections.defaultdict(dict)
    for pg in sorted(pages, key=lambda p: side(p)[2]):
        f, s, _ = side(pg); by[f].setdefault(s, pg)
    return {f: (v["r"], v["v"]) for f, v in by.items() if "r" in v and "v" in v}


def diffs(L, PH, LV): return [m1(L[PH[r]][2]) - m1(L[PH[v]][2]) for r, v in LV.values()]


def signflip(d, r):
    obs = sum(d) / len(d); ge = 0
    for _ in range(NDRAW): ge += sum(x if r.random() < .5 else -x for x in d) / len(d) >= obs
    return obs, (1 + ge) / (NDRAW + 1)


def ci(d, r):
    b = sorted(sum(r.choice(d) for _ in d) / len(d) for _ in range(NBOOT)); return b[int(.025 * NBOOT)], b[int(.975 * NBOOT) - 1]


def plant(L, PH, latpf, q, r):
    rh = {i for pg, i in PH.items() if side(pg)[1] == "r"}
    return [(lg, pg, [r.choice(latpf) if r.random() < q else w for w in ws] if i in rh else ws, gaps, st, en)
            for i, (lg, pg, ws, gaps, st, en) in enumerate(L)]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    HD = headers(repo)
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; latpf = sorted({tuple(w) for w in lat if "p" in w or "f" in w})
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = lines(repo / "voynich_20261028/data/IT2a-n.txt")
    ZA = [l for l in ZL if l[0] == "A"]; PHA = page_heads(ZA); LVA = leaves(PHA)
    off = len(lat) // NPOUR; pours = [[l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == "A"] for k in range(NPOUR)]
    md = ["## T418a: recto versus verso page heads (A by the rule; B exploratory)\n",
          f"Page head = first line of a page's first paragraph (2+ lines). d = p/f share of the recto head minus the verso head of the same "
          f"leaf. Null: sign flips per leaf, {NDRAW} draws; one-sided p for rectos ahead. CI: leaves resampled, {NBOOT} draws.\n"]
    neg = [signflip(diffs(P, PHA, LVA), r)[1] for P in pours]; fa = sum(p <= .05 for p in neg)
    base = [statistics.mean(diffs(P, PHA, LVA)) for P in pours]; q, pos, add = None, [], 0
    for qq in [.02 * k for k in range(1, 26)]:
        pl = [plant(P, PHA, latpf, qq, random.Random(4180 + k)) for k, P in enumerate(pours)]
        dd = [diffs(P, PHA, LVA) for P in pl]; add = statistics.mean(statistics.mean(d) - b for d, b in zip(dd, base))
        if add >= LEAD: q = qq; pos = [signflip(d, r)[1] for d in dd]; break
    det = sum(p <= .05 for p in pos)
    ctl = fa <= 3 and q is not None and det >= 10
    md += ["| Control (A, Latin in the ZL lines, 20 pours) | Leaves | Result | Bar |", "|---|---:|---|---|",
           f"| Negative: no plant | {len(LVA)} | false alarms {fa}/20 (p <= .05); mean dbar {statistics.mean(base):+.4f} | at most 3 |",
           f"| Positive: recto heads +{LEAD} (q {q}, mean added {add:+.4f}) | {len(LVA)} | detected {det}/20 (p <= .05) | at least 10 |",
           "", f"Controls: {'pass' if ctl else 'FAIL'}.\n",
           "| Text | Layout | Leaves | Recto head p/f | Verso head p/f | dbar | 95% CI | p (rectos ahead) |", "|---|---|---:|---:|---:|---:|---|---:|"]
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            LL = [l for l in L if l[0] == lg]; PH = page_heads(LL); LV = leaves(PH); d = diffs(LL, PH, LV)
            rm = statistics.mean(m1(LL[PH[a]][2]) for a, _ in LV.values()); vm = statistics.mean(m1(LL[PH[b]][2]) for _, b in LV.values())
            obs, p = signflip(d, r); lo, hi = ci(d, r); res[(name, lg)] = (p, hi)
            md.append(f"| Voynich {name} | {lg}{'' if lg == 'A' else ' (exploratory)'} | {len(LV)} | {rm:.3f} | {vm:.3f} | {obs:+.4f} | {lo:+.4f} to {hi:+.4f} | {p:.4f} |")
            print(md[-1], file=sys.stderr, flush=True)
    a, b = res[("ZL", "A")], res[("IT2a", "A")]
    v = ("control-failed" if not ctl else "supported (rectos open with a stronger head)" if a[0] <= .01 and b[0] <= .01 else
         "refuted (no B-sized recto excess in A)" if a[1] < LEAD and b[1] < LEAD else "undecided")
    md += ["", f"- A: p ZL {a[0]:.4f}, IT2a {b[0]:.4f}; CI upper ZL {a[1]:+.4f}, IT2a {b[1]:+.4f} (bar {LEAD}): {v}.", "",
           "Exploratory: page-head p/f share by side and quire half (a-f: recto on the sheet's outer face, u-z: inner face).\n",
           "| Text | Layout | Half | Recto heads (n) | Verso heads (n) |", "|---|---|---|---|---|"]
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            LL = [l for l in L if l[0] == lg]; PH = page_heads(LL); g = collections.defaultdict(list)
            for pg, i in PH.items():
                fl = HD.get(pg, HD.get(re.sub(r"\d$", "", pg), {})).get("F", "?")
                g[("outer half a-f" if fl in "abcdef" else "inner half u-z", side(pg)[1])].append(m1(LL[i][2]))
            for h in ("outer half a-f", "inner half u-z"):
                c = [f"{statistics.mean(g[(h, s)]):.3f} ({len(g[(h, s)])})" if g[(h, s)] else "-" for s in "rv"]
                md.append(f"| Voynich {name} | {lg} | {h} | {c[0]} | {c[1]} |")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
