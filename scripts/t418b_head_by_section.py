"""T418b: is the page-head p/f excess the same in every section, including the recipes, whose paragraphs are separate starred entries?
Scribe's process: two habits give a page head stronger than later paragraph heads (T413d, F440). Entry heading: the scribe heads each
entry; a herbal page is one entry (one plant), so its first line is the entry's head and later paragraphs continue it; in the recipe
pages (S) every starred paragraph is its own entry, so the page head should be no stronger than the next paragraph heads. Page start:
the scribe marks the start of a page (or a sitting) whatever the entries; the excess is then the same in every section.
Falsifier of the page-start habit: the excess differs by section, or is missing in the recipes.
Pages and measure as T413d: pages with 2+ paragraphs of 2+ lines; d = p/f share (p, f, cph, cfh) of the page head minus the mean of the
later paragraph heads; D = mean d over a section's pages. Sections ($I): A herbal H, A pharma P; B herbal H, B biological B, B recipe
S; other sections (T, C, A-S) are listed but not tested.
Test 1, heterogeneity per layout: Q = sum over sections of n (D_s - D_all)^2; null permutes section labels across the layout's pages
(10000 draws). Test 2, recipes: D_S against T413d's null (a random paragraph head plays the page head, 5000 draws), one-sided.
Controls (Latin Bible poured into the ZL lines, 20 pours at evenly spaced offsets; plants replace page-head words with Latin p/f words
at the smallest rate q in .02 steps whose mean added D over the B pours reaches .017, the B excess):
  negative, no plant: Q false alarms (p <= .05) at most 3 of 20 per layout; recipe false alarms at most 3 of 20;
  uniform plant on every page head: recipe test detects it (p <= .05) in at least 10 of 20, and Q false alarms stay at most 3 of 20;
  herbal-only plant (same q on herbal page heads): Q detects it (p <= .05) in at least 10 of 20 in B.
Rule, fixed before running. Control-failed if any control fails (section values then exploratory). Else per layout: sections differ if
Q has p <= .01 in ZL and IT2a; the same if p > .05 in both; else undecided. Recipes: excess present if D_S has p <= .01 in both
transcriptions (the page head is a page-start habit there too); otherwise not shown.
Usage: t418b_head_by_section.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from anomaly_map import headers  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t413d_page_head import heads, m1, test  # noqa: E402
from t418a_recto_head import page_heads  # noqa: E402

NQ, NPOUR, TARGET, SEED = 10000, 20, .017, 4182
SECS = {"A": ("H", "P"), "B": ("H", "B", "S")}


def dvals(H): return {pg: m1(h[0]) - sum(m1(x) for x in h[1:]) / (len(h) - 1) for pg, h in H.items()}


def qtest(dv, sec, lg, r):
    pages = [p for p in dv if sec[p] in SECS[lg]]; d = [dv[p] for p in pages]; lab = [sec[p] for p in pages]; da = sum(d) / len(d)
    def Q(lb):
        g = collections.defaultdict(list)
        for x, s in zip(d, lb): g[s].append(x)
        return sum(len(v) * (sum(v) / len(v) - da) ** 2 for v in g.values())
    obs = Q(lab); ge = 0
    for _ in range(NQ): r.shuffle(lab); ge += Q(lab) >= obs
    return obs, (1 + ge) / (NQ + 1)


def plant(L, latpf, q, keep, r):
    PH = {i for pg, i in page_heads(L).items() if keep(pg)}
    return [(lg, pg, [r.choice(latpf) if r.random() < q else w for w in ws] if i in PH else ws, gaps, st, en)
            for i, (lg, pg, ws, gaps, st, en) in enumerate(L)]


def recipe_p(L, sec, r):
    H, _ = heads([l for l in L if l[0] == "B"]); HS = {p: h for p, h in H.items() if sec[p] == "S"}; return test(HS, m1, r)[2]


def qp(L, sec, lg, r): H, _ = heads([l for l in L if l[0] == lg]); return qtest(dvals(H), sec, lg, r)[1]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    sec = {p: h.get("I", "?") for p, h in headers(repo).items()}
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]; latpf = sorted({tuple(w) for w in lat if "p" in w or "f" in w})
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = lines(repo / "voynich_20261028/data/IT2a-n.txt")
    off = len(lat) // NPOUR; pours = [pour(ZL, lat[k * off:] + lat[:k * off]) for k in range(NPOUR)]
    def meanD(P): H, _ = heads([l for l in P if l[0] == "B"]); return statistics.mean(dvals(H).values())
    base = [meanD(P) for P in pours]; q, add = None, 0
    for qq in [.02 * k for k in range(1, 26)]:
        add = statistics.mean(meanD(plant(P, latpf, qq, lambda pg: True, random.Random(SEED + k))) - b for k, (P, b) in enumerate(zip(pours, base)))
        if add >= TARGET: q = qq; break
    print(f"q {q}, mean added D {add:+.4f}", file=sys.stderr, flush=True)
    uni = [plant(P, latpf, q, lambda pg: True, random.Random(SEED + k)) for k, P in enumerate(pours)]
    herb = [plant(P, latpf, q, lambda pg: sec[pg] == "H", random.Random(SEED + k)) for k, P in enumerate(pours)]
    c = {"neg_qA": sum(qp(P, sec, "A", r) <= .05 for P in pours), "neg_qB": sum(qp(P, sec, "B", r) <= .05 for P in pours),
         "neg_rec": sum(recipe_p(P, sec, r) <= .05 for P in pours), "uni_rec": sum(recipe_p(P, sec, r) <= .05 for P in uni),
         "uni_qA": sum(qp(P, sec, "A", r) <= .05 for P in uni), "uni_qB": sum(qp(P, sec, "B", r) <= .05 for P in uni),
         "herb_qB": sum(qp(P, sec, "B", r) <= .05 for P in herb)}
    print(c, file=sys.stderr, flush=True)
    ctl = all(c[k] <= 3 for k in ("neg_qA", "neg_qB", "neg_rec", "uni_qA", "uni_qB")) and c["uni_rec"] >= 10 and c["herb_qB"] >= 10
    md = ["## T418b: is the page-head p/f excess the same in every section?\n",
          f"Pages with 2+ paragraphs of 2+ lines (as T413d). d = page head minus mean later paragraph heads (p/f share). Plants: page-head "
          f"words replaced by Latin p/f words at q {q} (mean added D {add:+.4f} in B, target {TARGET}).\n",
          "| Control (Latin in the ZL lines, 20 pours) | Count (p <= .05) | Bar |", "|---|---:|---|",
          f"| No plant: heterogeneity A / B | {c['neg_qA']} / {c['neg_qB']} | at most 3 each |",
          f"| No plant: recipe excess | {c['neg_rec']} | at most 3 |",
          f"| Uniform plant: recipe excess found | {c['uni_rec']} | at least 10 |",
          f"| Uniform plant: heterogeneity A / B | {c['uni_qA']} / {c['uni_qB']} | at most 3 each |",
          f"| Herbal-only plant: heterogeneity B | {c['herb_qB']} | at least 10 |",
          "", f"Controls: {'pass' if ctl else 'FAIL'}.\n",
          "| Text | Layout | Section | Pages | Page head / later heads | D | 95% CI (pages resampled) | p (T413d null) |", "|---|---|---|---:|---|---:|---|---:|"]
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        for lg in "AB":
            H, _ = heads([l for l in L if l[0] == lg]); dv = dvals(H)
            for s in sorted({sec[p] for p in H}, key=lambda s: (s not in SECS[lg], s)):
                Hs = {p: h for p, h in H.items() if sec[p] == s}; d = [dv[p] for p in Hs]
                ph = statistics.mean(m1(h[0]) for h in Hs.values()); lh = statistics.mean(m1(x) for h in Hs.values() for x in h[1:])
                b = sorted(statistics.mean(r.choice(d) for _ in d) for _ in range(2000)); p = test(Hs, m1, r)[2]
                res[(name, lg, s)] = p
                md.append(f"| Voynich {name} | {lg} | {s}{'' if s in SECS[lg] else ' (not tested)'} | {len(Hs)} | {ph:.3f} / {lh:.3f} | "
                          f"{statistics.mean(d):+.4f} | {b[50]:+.4f} to {b[1949]:+.4f} | {p:.4f} |")
                print(md[-1], file=sys.stderr, flush=True)
            res[(name, lg, "Q")] = qtest(dv, sec, lg, r)
    md += ["", "| Text | Layout | Heterogeneity Q | p |", "|---|---|---:|---:|"]
    md += [f"| Voynich {n} | {lg} | {res[(n, lg, 'Q')][0]:.5f} | {res[(n, lg, 'Q')][1]:.4f} |" for n in ("ZL", "IT2a") for lg in "AB"]
    md.append("")
    for lg in "AB":
        a, b = res[("ZL", lg, "Q")][1], res[("IT2a", lg, "Q")][1]
        v = "control-failed" if not ctl else "sections differ" if a <= .01 and b <= .01 else "the same in every section" if a > .05 and b > .05 else "undecided"
        md.append(f"- {lg} heterogeneity: p ZL {a:.4f}, IT2a {b:.4f}: {v}.")
    a, b = res[("ZL", "B", "S")], res[("IT2a", "B", "S")]
    v = "control-failed" if not ctl else "present (a page-start habit, not an entry heading)" if a <= .01 and b <= .01 else "not shown"
    md.append(f"- Recipes (B, S): p ZL {a:.4f}, IT2a {b:.4f}: {v}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
