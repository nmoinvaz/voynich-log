"""T413a: are labels named in the running text of their own page?
Scribe's process: a scribe labeling a drawing writes beside it a word that the page's text uses for the drawn thing (a herbal names
its plant in the chapter; a list of parts names each part), or copies the label from a nearby line. Then a label word turns up in the
text of its own page more than in the text of other pages of the same section, and more than an ordinary text word turns up again on
its page (page style and local copying lift every word on its own page).
Falsifier: labels are no more bound to their own page than frequency-matched ordinary text words (R near or below 1).
Measure. Labels: words of L loci (3+ glyphs as t409.words splits them; types seen at least twice in running text). Text: P, R, C loci in
file order. For a label on page p and each other page q of the same illustration type ($I) with 10+ text words: m = min(n_p, n_q);
own = share of m-word windows of p's text holding the label; other = the same on q. Averaged over q. L_lab = sum own / sum other.
Pseudo-labels: for each label, 20 text tokens of the same page whose type falls in the same count band (floor log2 of its count in the
rest of the text; nearest band if none), scored the same way with a 21-word hole cut around the token. L_txt likewise. R = L_lab/L_txt.
95% intervals from 2000 bootstraps over label pages. Descriptive: the same with q limited to same-type pages within 3 pages in the
current binding order (drift-matched; the binding is not the original order).
Controls (Latin Bible poured into the same text slots, labels replaced): each label is a type drawn from a page's text among types
with 2-20 tokens in the text (any type if none). Negative: the page is a random other same-type page. Positive: the own page with
probability .25, else as negative.
Rule, fixed before running. Controls pass if the negative is not supported and the positive is (support = lower CI of L_lab > 1 and
lower CI of R > 1); else control-failed and the Voynich is not scored. Voynich A+B: supported if supported in ZL and IT2a; refuted if
R's upper CI < 1.2 in both; else undecided. A and B rows, the drift-matched rows and the .10 plant are descriptive.
Usage: t413a_label_own_page.py REPO BIBLES WORK DL OUT.md"""
import bisect, collections, math, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from anomaly_map import headers  # noqa: E402
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t409_label_closers import words  # noqa: E402

NBOOT, NPS, SEED, PLANT, MINN, HOLE, NEAR = 2000, 20, 413, .25, 10, 10, 3


def frac(pos, n, m):
    """Share of the n - m + 1 windows of m words that hold at least one of the sorted positions."""
    if not pos: return 0.0
    if m >= n: return 1.0
    cov, end = 0, -1
    for x in pos:
        a, b = max(0, x - m + 1), min(x, n - m)
        if b < a: continue
        a = max(a, end + 1)
        if b >= a: cov += b - a + 1; end = b
    return cov / (n - m + 1)


def build(W, hdr):
    text, labels = collections.defaultdict(list), []
    for pg, t, g in W:
        if t in "PRC": text[pg].append(g)
        elif t == "L" and len(g) >= 3: labels.append((pg, g))
    return text, labels


def score(text, labels, hdr, order, r, near=False):
    """Per label: (page, own, other, ps_own, ps_other) or None if it has no pool."""
    pos = {p: collections.defaultdict(list) for p in text}
    for p, ws in text.items():
        for i, w in enumerate(ws): pos[p][w].append(i)
    cnt = collections.Counter(w for ws in text.values() for w in ws)
    band = lambda c: int(math.log2(c)) if c >= 1 else -1
    sec = collections.defaultdict(list)
    for p, ws in text.items():
        if len(ws) >= MINN: sec[hdr.get(p, {}).get("I")].append(p)
    bybands = {}
    out, dropped = [], 0
    for p, g in labels:
        if cnt[g] < 2 or len(text.get(p, [])) < MINN: dropped += cnt[g] >= 2; continue
        pool = [q for q in sec[hdr.get(p, {}).get("I")] if q != p and (not near or abs(order[q] - order[p]) <= NEAR)]
        if not pool: dropped += 1; continue
        n = len(text[p])
        own = sum(frac(pos[p][g], n, min(n, len(text[q]))) for q in pool) / len(pool)
        oth = sum(frac(pos[q][g], len(text[q]), min(n, len(text[q]))) for q in pool) / len(pool)
        if p not in bybands:
            d = collections.defaultdict(list)
            for i, w in enumerate(text[p]):
                if cnt[w] - 1 >= 2: d[band(cnt[w] - 1)].append(i)
            bybands[p] = d
        d, b = bybands[p], band(cnt[g])
        cand = next((d[b + s] for s in (0, -1, 1, -2, 2, -3, 3) if d.get(b + s)), None)
        po = pt = 0.0
        if cand:
            for i in (r.choice(cand) for _ in range(NPS)):
                w = text[p][i]; lo, hi = max(0, i - HOLE), min(n, i + HOLE + 1); n2 = n - (hi - lo)
                pp = [x if x < lo else x - (hi - lo) for x in pos[p][w] if x < lo or x >= hi]
                po += sum(frac(pp, n2, min(n2, len(text[q]))) for q in pool) / len(pool)
                pt += sum(frac(pos[q][w], len(text[q]), min(n2, len(text[q]))) for q in pool) / len(pool)
            po /= NPS; pt /= NPS
        out.append((p, own, oth, po, pt))
    return out, dropped


def summarize(rows, r):
    def stats(rs):
        a, b, c, d = (sum(x[k] for x in rs) for k in (1, 2, 3, 4))
        ll = a / b if b else float("nan"); lt = c / d if d else float("nan")
        return ll, lt, ll / lt if lt and lt == lt else float("nan")
    by = collections.defaultdict(list)
    for x in rows: by[x[0]].append(x)
    pages = sorted(by); est = stats(rows); boot = []
    for _ in range(NBOOT):
        rs = [x for p in (r.choice(pages) for _ in pages) for x in by[p]]
        boot.append(stats(rs))
    ci = []
    for k in range(3):
        v = sorted(b[k] for b in boot if b[k] == b[k]); ci.append((v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]))
    return len(rows), len(pages), est, ci


def latin_copy(W, hdr, lat, r, plant):
    """Same slots, Latin words poured into the text; labels drawn from a page's text types with 2-20 tokens."""
    it = iter(lat); W2 = [(pg, t, tuple(next(it)) if t in "PRC" else g) for pg, t, g in W]
    text, _ = build(W2, hdr); cnt = collections.Counter(w for ws in text.values() for w in ws)
    sec = collections.defaultdict(list)
    for p, ws in text.items():
        if len(ws) >= MINN: sec[hdr.get(p, {}).get("I")].append(p)
    def draw(p):
        ts = sorted({w for w in text[p] if 2 <= cnt[w] <= 20}) or sorted(set(text[p])); return r.choice(ts)
    out = []
    for pg, t, g in W2:
        if t == "L" and len(g) >= 3:
            others = [q for q in sec[hdr.get(pg, {}).get("I")] if q != pg]
            if not others or len(text.get(pg, [])) < MINN: continue
            src = pg if r.random() < plant else r.choice(others)
            out.append((pg, "L", draw(src)))
        else: out.append((pg, t, g))
    return out


def fmt(name, res):
    n, npg, (ll, lt, R), ci = res
    sup = ci[0][0] > 1 and ci[2][0] > 1
    return (f"| {name} | {n} | {npg} | {ll:.2f} ({ci[0][0]:.2f}-{ci[0][1]:.2f}) | {lt:.2f} ({ci[1][0]:.2f}-{ci[1][1]:.2f}) | "
            f"{R:.2f} ({ci[2][0]:.2f}-{ci[2][1]:.2f}) |"), sup, ci[2][1]


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    hdr = headers(repo); order = {p: i for i, p in enumerate(hdr)}
    lat = [tuple(w) for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    WZ = words(repo / "voynich_20261028/data/ZL3b-n.txt")
    md = ["## T413a: are labels named in the text of their own page?\n",
          "L_lab: own-page over other-page presence of label words in size-matched windows of running text (same illustration type). "
          "L_txt: the same for frequency-matched text words of the label's page (21-word hole). R = L_lab / L_txt. 95% CI over label pages.\n",
          "| Text | Labels | Pages | L_lab (CI) | L_txt (CI) | R (CI) |", "|---|---:|---:|---|---|---|"]
    ctl = {}
    for name, plant in (("Latin, labels from other pages (negative)", 0.0), ("Latin, 25% of labels from own page (positive)", PLANT),
                        ("Latin, 10% from own page (descriptive)", .10)):
        W2 = latin_copy(WZ, hdr, lat, random.Random(SEED + int(plant * 100)), plant); text, labels = build(W2, hdr)
        rows, dr = score(text, labels, hdr, order, r); line, sup, _ = fmt(name, summarize(rows, r)); md.append(line); ctl[plant] = sup
        print(line, file=sys.stderr, flush=True)
    ok = not ctl[0.0] and ctl[PLANT]
    verdict = {}
    for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
        W = WZ if k == "ZL" else words(repo / f"voynich_20261028/data/{f}.txt"); text, labels = build(W, hdr)
        for near in (False, True):
            for lg in ("A+B", "A", "B"):
                lab = [x for x in labels if lg == "A+B" or hdr.get(x[0], {}).get("L") == lg]
                rows, dr = score(text, lab, hdr, order, r, near)
                if not rows: continue
                line, sup, rhi = fmt(f"Voynich {k} {lg}" + (", pages within 3 (descriptive)" if near else ""), summarize(rows, r))
                md.append(line + ("" if dr == 0 else f" <!-- {dr} labels without a pool -->"))
                print(line, file=sys.stderr, flush=True)
                if lg == "A+B" and not near: verdict[k] = "supported" if sup else "refuted" if rhi < 1.2 else "undecided"
    v = "control-failed" if not ok else verdict["ZL"] if verdict["ZL"] == verdict["IT2a"] and verdict["ZL"] != "undecided" else "undecided"
    md += ["", f"Controls: negative {'not supported (pass)' if not ctl[0.0] else 'supported (FAIL)'}; positive "
               f"{'supported (pass)' if ctl[PLANT] else 'not supported (FAIL)'}.",
           f"Per transcription (A+B): ZL {verdict['ZL']}, IT2a {verdict['IT2a']}.", f"Verdict: {v}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
