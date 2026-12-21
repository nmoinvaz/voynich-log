"""T422d: do recipe paragraphs open like page heads (an entry heading for every recipe), or like ordinary later paragraph heads?
Scribe's process: a scribe writing a book of entries opens each entry with a display line. A herbal or biological page in B is one
entry, so its first line is the heading and later paragraphs continue it. In the recipe pages (B, $I=S, f103-f116) each starred
paragraph is its own entry, so under an entry habit every recipe paragraph head carries page-head display. T418b found the page-head
excess missing on recipe pages (page head .043-.045 vs later .039-.040, whole-line p/f share); that cannot tell whether every recipe
head is raised to page-head level (entry headings, with long recipe lines diluting the share) or every one is an ordinary head.
Falsifier of the entry habit: recipe paragraph heads sit at the level of other B sections' later heads on measures free of line length.
Measures, new by section (T418b split only the whole-line share): init = the first word holds p, f, cph or cfh (the big initial);
count = number of p, f, cph, cfh units in the rest of the head line (display per heading, not diluted by a long line). Line length in
glyph units and the rest-of-line share are descriptive.
Units: B pages with 2+ paragraphs of 2+ lines (T413d). O = herbal and biological pages ($I = H, B); R = recipe pages ($I = S).
lambda = (M(R later heads) - M(O later heads)) / (M(O page heads) - M(O later heads)): 1 = recipe heads at page-head level, 0 = at
later-head level. 95% CIs: O and R pages resampled separately (2000 draws). A measure is usable in a transcription only if the gap
M(O page) - M(O later) has its CI above 0.
Controls (Latin Bible poured into the ZL lines, 10 pours at evenly spaced offsets): entry plant: page heads of O pages and every head of
R pages get display (first word replaced by a Latin word starting with p or f with probability .4; each later word by a Latin word
holding p or f with probability .15); page-only plant: the same on the page heads of O and R pages only. A pour reads "entry" if some usable
measure has lambda's CI lower end above .5 and none has its upper end below .5; "ordinary" if every usable measure has lambda's upper
end below .5 (and one is usable). Bars: entry plant reads entry in 8+ of 10; page-only plant reads ordinary in 8+ of 10 and entry in at
most 1; no plant: entry in at most 1 of 10.
Rule, fixed before running: control-failed if a bar is missed. Else supported (recipe heads are entry headings) if the Voynich reads
entry in ZL and IT2a; refuted (recipe heads are ordinary paragraph heads) if it reads ordinary in both; cannot be scored if no measure
is usable in either; else undecided. The recipe page heads (R page) are shown for comparison, not scored.
Usage: t422d_recipe_entry_heads.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from anomaly_map import headers  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402
from t413d_page_head import PF  # noqa: E402
from t418a_recto_head import paragraphs  # noqa: E402

NBOOT, NPOUR, SEED, QI, QC = 2000, 10, 4224, .4, .15


def head_index(L):
    """page -> line indices of the first lines of its 2+ line paragraphs, page head first (pages as T413d)."""
    out, first = collections.defaultdict(list), {}
    for p in paragraphs(L):
        pg = L[p[0]][1]; first.setdefault(pg, p)
        if len(p) >= 2: out[pg].append(p[0])
    return {pg: v for pg, v in out.items() if len(v) >= 2 and len(first[pg]) >= 2}


def init(ws): return float(any(g in PF for g in ws[0]))
def count(ws): return float(sum(g in PF for w in ws[1:] for g in w))
def glyphs(ws): return float(sum(len(w) for w in ws))
def rest_share(ws): n = sum(len(w) for w in ws[1:]); return sum(g in PF for w in ws[1:] for g in w) / n if n else 0.0


MEAS = (("init", init), ("count", count))


def groups(L, HI, sec, f):
    """Per page values: O page head, O later heads (list), R page head, R later heads (list)."""
    O = {pg: (f(L[v[0]][2]), [f(L[i][2]) for i in v[1:]]) for pg, v in HI.items() if sec.get(pg) in ("H", "B")}
    R = {pg: (f(L[v[0]][2]), [f(L[i][2]) for i in v[1:]]) for pg, v in HI.items() if sec.get(pg) == "S"}
    return O, R


def stats(O, R):
    op = statistics.mean(a for a, _ in O.values()); ol = statistics.mean(x for _, b in O.values() for x in b)
    rp = statistics.mean(a for a, _ in R.values()); rl = statistics.mean(x for _, b in R.values() for x in b)
    gap = op - ol; return dict(op=op, ol=ol, rp=rp, rl=rl, gap=gap, lam=(rl - ol) / gap if gap else float("nan"))


def boot(O, R, r):
    ok, rk = sorted(O), sorted(R); g, lam = [], []
    for _ in range(NBOOT):
        s = stats({i: O[k] for i, k in enumerate(r.choice(ok) for _ in ok)}, {i: R[k] for i, k in enumerate(r.choice(rk) for _ in rk)})
        g.append(s["gap"]); lam.append(s["lam"] if s["gap"] else 0.0)
    q = lambda v: (sorted(v)[int(.025 * NBOOT)], sorted(v)[int(.975 * NBOOT) - 1]); return q(g), q(lam)


def reading(L, HI, sec, r):
    out = {}
    for nm, f in MEAS:
        O, R = groups(L, HI, sec, f); s = stats(O, R); (gl, gh), (ll, lh) = boot(O, R, r)
        out[nm] = dict(s, gci=(gl, gh), lci=(ll, lh), usable=gl > 0, nO=len(O), nR=len(R))
    use = [x for x in out.values() if x["usable"]]
    if not use: v = "none usable"
    elif any(x["lci"][0] > .5 for x in use) and not any(x["lci"][1] < .5 for x in use): v = "entry"
    elif all(x["lci"][1] < .5 for x in use): v = "ordinary"
    else: v = "undecided"
    return v, out


def plant(L, HI, sec, latp, latpf, mode, r):
    tgt = set()
    for pg, v in HI.items():
        if sec.get(pg) not in ("H", "B", "S"): continue
        tgt.add(v[0])
        if mode == "entry" and sec.get(pg) == "S": tgt.update(v[1:])
    out = []
    for i, (lg, pg, ws, gaps, s, e) in enumerate(L):
        if i in tgt:
            ws = [r.choice(latp) if r.random() < QI else ws[0]] + [r.choice(latpf) if r.random() < QC else w for w in ws[1:]]
        out.append((lg, pg, ws, gaps, s, e))
    return out


def row(name, v, out):
    cells = []
    for nm, _ in MEAS:
        x = out[nm]
        cells.append(f"{x['op']:.3f} / {x['ol']:.3f} / {x['rp']:.3f} / {x['rl']:.3f} | {x['gap']:+.3f} ({x['gci'][0]:+.3f} to {x['gci'][1]:+.3f}) | "
                     f"{x['lam']:.2f} ({x['lci'][0]:.2f} to {x['lci'][1]:.2f}){'' if x['usable'] else ' (not usable)'}")
    return f"| {name} | {out['init']['nO']} / {out['init']['nR']} | " + " | ".join(cells) + f" | {v} |"


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    HD = headers(repo); sec = {pg: h.get("I") for pg, h in HD.items()}
    lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    latp = sorted({tuple(w) for w in lat if w[0] in ("p", "f")}); latpf = sorted({tuple(w) for w in lat if "p" in w or "f" in w})
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); IT = lines(repo / "voynich_20261028/data/IT2a-n.txt")
    hdr = ["| Text | Pages O / R | init: O page / O later / R page / R later | init gap (CI) | init lambda (CI) | count: O page / O later / R page / R later | "
           "count gap (CI) | count lambda (CI) | Reading |", "|---|---|---|---|---|---|---|---|---|"]
    md = ["## T422d: do recipe paragraphs open like page heads (entry headings)?\n",
          "B pages with 2+ paragraphs of 2+ lines. O = herbal and biological pages, R = recipe pages. init = first word holds p/f; count = p/f "
          "units in the rest of the head line. lambda = (R later - O later) / (O page - O later). CIs: pages resampled.\n",
          "### Controls (Latin in the ZL lines)\n"] + hdr
    off = len(lat) // NPOUR; tally = collections.Counter()
    for mode in ("none", "entry", "page-only"):
        for k in range(NPOUR):
            P = [l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == "B"]; HI = head_index(P)
            if mode != "none": P = plant(P, HI, sec, latp, latpf, mode, random.Random(SEED + k))
            v, out = reading(P, HI, sec, random.Random(SEED + 7 * k)); tally[(mode, v)] += 1
            if k < 2: md.append(row(f"Latin, {mode} plant, pour {k + 1}", v, out))
            print(mode, k, v, {n: (round(x["gap"], 3), round(x["lam"], 2), [round(c, 2) for c in x["lci"]]) for n, x in out.items()}, file=sys.stderr, flush=True)
    ctl = tally[("entry", "entry")] >= 8 and tally[("page-only", "ordinary")] >= 8 and tally[("page-only", "entry")] <= 1 and tally[("none", "entry")] <= 1
    md += ["", "Readings out of 10: " + ", ".join(f"{m} plant -> {v} {c}" for (m, v), c in sorted(tally.items())),
           f"\nControls: {'pass' if ctl else 'FAIL'} (entry plant reads entry 8+; page-only reads ordinary 8+ and entry at most 1; no plant entry at most 1).\n",
           "### Voynich\n"] + hdr
    res = {}
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        LL = [l for l in L if l[0] == "B"]; HI = head_index(LL); v, out = reading(LL, HI, sec, r); res[name] = v
        md.append(row(f"Voynich {name}", v, out)); print(md[-1], file=sys.stderr, flush=True)
    md += ["", "Descriptive (not scored): mean head-line length in glyph units and rest-of-line p/f share.\n",
           "| Text | Length: O page / O later / R page / R later | Rest-of-line share: O page / O later / R page / R later |", "|---|---|---|"]
    for name, L in (("ZL", ZL), ("IT2a", IT)):
        LL = [l for l in L if l[0] == "B"]; HI = head_index(LL); c = []
        for f in (glyphs, rest_share):
            s = stats(*groups(LL, HI, sec, f)); c.append(f"{s['op']:.1f} / {s['ol']:.1f} / {s['rp']:.1f} / {s['rl']:.1f}" if f is glyphs else
                                                         f"{s['op']:.3f} / {s['ol']:.3f} / {s['rp']:.3f} / {s['rl']:.3f}")
        md.append(f"| Voynich {name} | {c[0]} | {c[1]} |")
    a, b = res["ZL"], res["IT2a"]
    v = ("control-failed" if not ctl else "supported (recipe heads are entry headings)" if a == b == "entry" else
         "refuted (recipe heads are ordinary paragraph heads)" if a == b == "ordinary" else
         "cannot be scored (no usable measure)" if a == b == "none usable" else "undecided")
    md += ["", f"- Readings: ZL {a}, IT2a {b}: {v}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
