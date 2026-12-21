"""T419a: are the rare glyphs (g, x, b, j, u, z, v, lone c, lone h) slips of one common glyph, extra marks, or signs of their own?
Scribe's process tested: (slip) the scribe meant a common glyph and the pen made an odd shape, or the transcriber read an odd shape;
put the common glyph back and the word becomes an ordinary word, and always the same common glyph does it. (extra mark) a stroke or
sign added to an ordinary word (a tick, a numeral, a correction mark); take it out and the word becomes an ordinary word. (own sign)
a letter of its own, rare as Latin x or z are; putting another glyph in its place makes an ordinary word no more often than a real
glyph's minimal pairs do.
Units: paragraph text (t328 lines), vx glyph units, so a lone c is a c not in ch/sh/cth/ckh/cph/cfh, and ZL ligatures in braces are
read as their glyphs ({ikh} gives a lone h). Per rare glyph token: substitute each of the 20 common units (>= 200 tokens) and test
whether the new word is attested (>= 2 tokens in the same transcription's paragraph text); delete it and test the same. Per glyph:
S* = share of its tokens made ordinary by the best single partner c*; D = share made ordinary by deletion.
Controls, in each transcription, at each glyph's own token count n (200 draws each):
 - planted slips (positive): n random tokens of one common unit (chosen uniformly from the 20) relabeled to a new sign; the test
   must name the true unit as c* in >= 80% of draws, and the 5th percentile of slip S* must exceed the 95th percentile of
   the letter baseline's S*.
 - planted marks (positive): a new sign inserted at a random place in n random tokens; the 5th percentile of mark D must exceed
   the 95th percentile of the letter baseline's D.
 - letter baseline (negative): n random tokens of a real common unit, left as written; S* over partners other than the unit
   itself, and D. These are what a real letter scores.
Rule, fixed before running, per glyph with n >= 10 in a transcription: "slip of c*" if S* >= the planted slips' 5th percentile at
n and S* > the letter baseline's 95th percentile; else "extra mark" if D >= the planted marks' 5th percentile and D > the letter
baseline's 95th percentile; else "own sign" if S* and D are both <= the letter baseline's 95th percentile; else "between". Verdict
per glyph: the same reading in ZL and IT2a, else undecided; glyphs with n >= 10 in one transcription only are read from that one
and marked so. Rare glyphs are too few to split A and B for the rule; A and B counts and scores are descriptive.
Descriptive: what the other transcription reads at the same spot (pages whose lines and word counts align), and where the glyph sits
(word first or last glyph, line-first or line-last word, paragraph first line).
Usage: t419a_rare_glyphs.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t328_gap_junction import lines  # noqa: E402

FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
RARE = ("g", "x", "b", "j", "u", "z", "v", "c", "h")
NDRAW, SEED, MINN, MINATT = 200, 4191, 10, 2


def corpus(L):
    return [tuple(w) for l in L for w in l[2]]


def scores(toks, cnt, partners):
    """toks: (word, index) pairs; returns S* with partner, D, and S_any."""
    hit = collections.Counter(); dele = anyh = 0
    for w, i in toks:
        got = False
        for c in partners:
            if cnt.get(w[:i] + (c,) + w[i + 1:], 0) >= MINATT: hit[c] += 1; got = True
        anyh += got; d = w[:i] + w[i + 1:]; dele += bool(d) and cnt.get(d, 0) >= MINATT
    n = len(toks); c, k = hit.most_common(1)[0] if hit else ("-", 0)
    return dict(n=n, best=c, S=k / n, D=dele / n, any=anyh / n, hit=hit)


_OCC = {}


def occurrences(W, u):
    key = (id(W), u)
    if key not in _OCC: _OCC[key] = [(w, i) for w in W for i, x in enumerate(w) if x == u]
    return _OCC[key]


def plant_slip(W, cnt, partners, n, r):
    c = r.choice(partners); occ = r.sample(occurrences(W, c), n); k = cnt.copy()
    for w, _ in occ: k[w] -= 1
    toks = [(w[:i] + ("X",) + w[i + 1:], i) for w, i in occ]
    return c, scores(toks, k, partners)


def plant_mark(W, cnt, partners, n, r):
    ws = r.sample(W, n); k = cnt.copy(); toks = []
    for w in ws:
        k[w] -= 1; i = r.randrange(len(w) + 1); toks.append((w[:i] + ("X",) + w[i:], i))
    return scores(toks, k, partners)


def letter(W, cnt, partners, n, r):
    c = r.choice(partners); occ = r.sample(occurrences(W, c), n)
    return scores(occ, cnt, [p for p in partners if p != c])


def pct(v, q):
    v = sorted(v); return v[min(len(v) - 1, max(0, int(round(q * (len(v) - 1)))))]


def align(LX, LY):
    """Map (page, line index, word index) of X to Y's word, for pages whose line count and per-line word counts match."""
    bx, by = collections.defaultdict(list), collections.defaultdict(list)
    for l in LX: bx[l[1]].append(l)
    for l in LY: by[l[1]].append(l)
    out = {}
    for pg, la in bx.items():
        lb = by.get(pg, [])
        if len(la) != len(lb): continue
        for j, (a, b) in enumerate(zip(la, lb)):
            if len(a[2]) == len(b[2]):
                for k, wb in enumerate(b[2]): out[(pg, j, k)] = tuple(wb)
    return out


def where(L, u):
    """Rare-glyph tokens with place flags."""
    out, per = [], collections.defaultdict(int)
    first_line = set()
    for idx, l in enumerate(L):
        if l[4]: first_line.add(idx)
    for idx, (lg, pg, ws, gaps, st, en) in enumerate(L):
        j = per[pg]; per[pg] += 1
        for k, w in enumerate(ws):
            w = tuple(w)
            for i, x in enumerate(w):
                if x == u:
                    out.append(dict(lg=lg, pg=pg, j=j, k=k, w=w, i=i, wfirst=i == 0, wlast=i == len(w) - 1, lfirst=k == 0, llast=k == len(ws) - 1, para1=st))
    return out


def base_rates(L):
    n = wf = wl = lf = ll = p1 = 0
    for lg, pg, ws, gaps, st, en in L:
        for k, w in enumerate(ws):
            n += len(w); wf += 1; wl += 1; lf += (k == 0) * len(w); ll += (k == len(ws) - 1) * len(w); p1 += st * len(w)
    return dict(wfirst=wf / n, wlast=wl / n, lfirst=lf / n, llast=ll / n, para1=p1 / n)


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    LS = {k: lines(repo / f) for k, f in FILES.items()}
    md = ["## T419a: rare glyphs: slips, extra marks, or signs of their own?\n",
          f"Attested = the changed word occurs >= {MINATT} times in the same transcription's paragraph text. S* = share of a glyph's tokens made ordinary by its best single substitute; D = by deleting it. Controls: {NDRAW} draws at each glyph's own token count.\n"]
    reads, ctl_ok, rows, crows, desc = {}, True, [], [], []
    for k, L in LS.items():
        W = corpus(L); cnt = collections.Counter(W); units = collections.Counter(u for w in W for u in w)
        partners = [u for u, v in units.most_common() if v >= 200 and u not in RARE][:20]
        for u in RARE:
            occ = occurrences(W, u); n = len(occ)
            if n < MINN:
                if n: desc.append(f"| {k} | `{u}` | {n} | " + ", ".join(sorted({''.join(w) for w, _ in occ})[:8]) + " |")
                continue
            sl, mk, le, rec = [], [], [], 0
            for _ in range(NDRAW):
                c, s = plant_slip(W, cnt, partners, n, r); sl.append(s["S"]); rec += s["best"] == c
                mk.append(plant_mark(W, cnt, partners, n, r)["D"]); le.append(letter(W, cnt, partners, n, r))
            lS, lD = pct([x["S"] for x in le], .95), pct([x["D"] for x in le], .95)
            sl5, mk5 = pct(sl, .05), pct(mk, .05)
            ok = sl5 > lS and mk5 > lD and rec / NDRAW >= .8
            ctl_ok &= ok
            crows.append(f"| {k} | `{u}` | {n} | {rec / NDRAW:.2f} | {statistics.mean(sl):.2f} ({sl5:.2f}) | {statistics.mean(mk):.2f} ({mk5:.2f}) | "
                         f"{statistics.mean(x['S'] for x in le):.2f} ({lS:.2f}) | {statistics.mean(x['D'] for x in le):.2f} ({lD:.2f}) | {'pass' if ok else 'FAIL'} |")
            s = scores(occ, cnt, partners)
            rd = (f"slip of {s['best']}" if s["S"] >= sl5 and s["S"] > lS else "extra mark" if s["D"] >= mk5 and s["D"] > lD else
                  "own sign" if s["S"] <= lS and s["D"] <= lD else "between")
            reads[(k, u)] = rd
            ab = []
            for lg in "AB":
                o2 = [(w, i) for l in L if l[0] == lg for w in (tuple(x) for x in l[2]) for i, x in enumerate(w) if x == u]
                if len(o2) >= MINN: s2 = scores(o2, cnt, partners); ab.append(f"{lg} {len(o2)}: S* {s2['S']:.2f} ({s2['best']}), D {s2['D']:.2f}")
                else: ab.append(f"{lg} {len(o2)}")
            top = ", ".join(f"{c} {v}" for c, v in s["hit"].most_common(3))
            rows.append(f"| {k} | `{u}` | {n} | {s['S']:.2f} (`{s['best']}`) | {s['D']:.2f} | {s['any']:.2f} | {top} | {'; '.join(ab)} | {rd} |")
            print(k, u, rd, file=sys.stderr, flush=True)
    md += ["### Controls", "", "| Transcription | Glyph | n | Slip: true unit named | Slip S* mean (5th pct) | Mark D mean (5th pct) | Letter S* mean (95th pct) | Letter D mean (95th pct) | Pass |",
           "|---|---|---:|---:|---:|---:|---:|---:|---|"] + crows
    md += ["", f"Controls: {'pass' if ctl_ok else 'FAIL'}.", "", "### Voynich" + ("" if ctl_ok else " (NOT SCORED: control failed; exploratory only)"), "",
           "| Transcription | Glyph | Tokens | S* (partner) | D | Any substitute | Top partners (tokens) | A / B (descriptive) | Reading |", "|---|---|---:|---|---:|---:|---|---|---|"] + rows
    if desc:
        md += ["", "Glyphs under 10 tokens (descriptive):", "", "| Transcription | Glyph | Tokens | Words |", "|---|---|---:|---|"] + desc
    # the other transcription at the same spot, and placement
    md += ["", "### Descriptive: the other transcription at the same spot, and placement", "",
           "| Transcription | Glyph | Aligned | Same glyph there | One-glyph swap (top readings) | Other | Word-first / word-last glyph | Line-first / line-last word | Paragraph first line |",
           "|---|---|---:|---:|---|---:|---|---|---|"]
    for k, L in LS.items():
        o = "IT" if k == "ZL" else "ZL"; al = align(L, LS[o]); br = base_rates(L)
        for u in RARE:
            T = where(L, u)
            if len(T) < MINN: continue
            same = swap = other = 0; reps = collections.Counter()
            for t in T:
                wb = al.get((t["pg"], t["j"], t["k"]))
                if wb is None: continue
                w, i = t["w"], t["i"]
                if len(wb) == len(w) and wb[i] == u: same += 1
                elif len(wb) == len(w) and wb[:i] == w[:i] and wb[i + 1:] == w[i + 1:]: swap += 1; reps[wb[i]] += 1
                elif len(wb) == len(w) - 1 and wb == w[:i] + w[i + 1:]: swap += 1; reps["(none)"] += 1
                else: other += 1
            na = same + swap + other; n = len(T)
            f = lambda key: sum(t[key] for t in T) / n
            md.append(f"| {k} | `{u}` | {na} | {same / max(na, 1):.2f} | {swap / max(na, 1):.2f} (" + ", ".join(f"{c} {v}" for c, v in reps.most_common(3)) +
                      f") | {other / max(na, 1):.2f} | {f('wfirst'):.2f} / {f('wlast'):.2f} (all glyphs {br['wfirst']:.2f}) | {f('lfirst'):.2f} / {f('llast'):.2f} ({br['lfirst']:.2f} / {br['llast']:.2f}) | {f('para1'):.2f} ({br['para1']:.2f}) |")
    out = []
    for u in RARE:
        a, b = reads.get(("ZL", u)), reads.get(("IT", u))
        if a and b: out.append(f"`{u}`: {a if a == b else 'undecided'} (ZL {a}, IT2a {b})")
        elif a or b: out.append(f"`{u}`: {a or b} ({'ZL' if a else 'IT2a'} only)")
    md.append(f"\nVerdict: {'control-failed' if not ctl_ok else '; '.join(out)}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
