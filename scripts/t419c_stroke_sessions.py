"""T419c: do the free stroke counts (e-run, i-run length) drift with the writing session, and do e and i drift together?
Scribe's process tested: (session habit) the number of e strokes or i minims the scribe gives a word, beyond what the word itself
fixes (T412b: the word fixes only 9-17%), drifts with the sitting: a fresh pen, the day's hand, the sheet he has in front of him.
Layfield and Davis (and T292) put each sheet's two leaves in one sitting, so the partner leaves of a sheet should be alike in their
residual run length, beyond the quire, hand and illustration type they share. (one tally habit) if e and i are counted by one
habit, a page that runs long in e also runs long in i.
Tokens: T412b run units (words with exactly one run of the glyph; length 1-4+). Residual = length minus the mean length of the
token's frame (word with the run masked) over the layout. Page residual = mean residual, pages with >= 10 tokens. Sheets:
t282_sheets (complete four-page sheets of one Currier language, central sheet left out), from ZL's page headers; the same sheets
for IT2a.
S1 (session): mean squared difference of page residuals over each sheet's four cross-leaf pairs; null = page residuals permuted
among pages of the same quire, layout, hand ($H) and illustration type ($I), 5000x; z = (null mean - observed) / null SD, so
positive z means partner leaves are more alike than other pages of the same stratum.
S2 (one habit): Pearson correlation of e and i page residuals over pages with both; null = i residuals permuted within the same
strata, 5000x; z.
Controls, per layout and transcription, on tokens whose lengths are first shuffled within frame across the layout's pages (no page
structure left): negative = that shuffle alone (20 draws); positive S1 = plus, on each sheet, a direction (+1 or -1 stroke, at
random) applied to 15% of the sheet's runs (lengths kept within 1-4); positive S2 = plus, on each page, one direction applied to
15% of both its e and i runs. Controls pass if the positives reach z >= 3 in >= 80% of draws and the negatives stay below z 2 in
>= 90%.
Rule, fixed before running, per glyph (S1) or pair (S2) and layout: "tied" if z >= 3; "not tied" if z < 1; else undecided. Verdict:
the same reading in ZL and IT2a, else undecided. A control failure in a cell leaves that cell unscored.
Descriptive: per hand, mean page residual.
Usage: t419c_stroke_sessions.py REPO BIBLES WORK DL OUT.md"""
import collections, random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t282_sheets import load, sheets  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t383_hands import headers  # noqa: E402
from t412b_run_lengths import FILES, runs  # noqa: E402

SEED, NPERM, NCTL, MINT, SHIFT = 4193, 5000, 20, 10, .15


def key(pg):
    m = re.match(r"f(\d+)([rv])", pg); return (int(m[1]), m[2])


def toks(L, g):
    return [(key(t[0]), t[1], t[2]) for t in runs(L, g)]


def page_res(T):
    fm = collections.defaultdict(list)
    for p, f, l in T: fm[f].append(l)
    fm = {f: statistics.mean(v) for f, v in fm.items()}; s = collections.defaultdict(list)
    for p, f, l in T: s[p].append(l - fm[f])
    return {p: statistics.mean(v) for p, v in s.items() if len(v) >= MINT}


def strata(info, pages):
    return {p: (info[p].get("Q"), info[p].get("L"), info[p].get("H"), info[p].get("I")) for p in pages if p in info}


def permute(res, st, r):
    by = collections.defaultdict(list)
    for p in res: by[st.get(p)].append(p)
    out = {}
    for ps in by.values():
        v = [res[p] for p in ps]; r.shuffle(v); out.update(zip(ps, v))
    return out


def s1(res, sh):
    d = [(res[a] - res[b]) ** 2 for _, _, fr, fv, sr, sv in sh for a, b in ((fr, sr), (fr, sv), (fv, sr), (fv, sv)) if a in res and b in res]
    return statistics.mean(d) if d else float("nan"), len(d)


def s2(re_, ri):
    ps = [p for p in re_ if p in ri]
    if len(ps) < 5: return float("nan"), len(ps)
    return statistics.correlation([re_[p] for p in ps], [ri[p] for p in ps]), len(ps)


def z1(res, sh, st, r, n=NPERM):
    o, k = s1(res, sh); nul = [s1(permute(res, st, r), sh)[0] for _ in range(n)]
    return (statistics.mean(nul) - o) / (statistics.pstdev(nul) or 1e-9), k


def z2(re_, ri, st, r, n=NPERM):
    o, k = s2(re_, ri); nul = [s2(re_, permute(ri, st, r))[0] for _ in range(n)]
    return (o - statistics.mean(nul)) / (statistics.pstdev(nul) or 1e-9), k, o


def shuffled(T, r):
    by = collections.defaultdict(list)
    for i, t in enumerate(T): by[t[1]].append(i)
    out = list(T)
    for idx in by.values():
        v = [T[i][2] for i in idx]; r.shuffle(v)
        for i, x in zip(idx, v): out[i] = (T[i][0], T[i][1], x)
    return out


def shift(T, unit, r):
    """unit: page -> direction (+1/-1); moves SHIFT of the runs on those pages by one stroke."""
    return [(p, f, min(4, max(1, l + unit[p])) if p in unit and r.random() < SHIFT else l) for p, f, l in T]


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    words, info, order, pos = load(repo); langs = {k: info[k].get("L", "?") for k in words}; SH = sheets(words, info, pos, langs)
    md = ["## T419c: do the stroke counts drift with the writing session?\n",
          f"Page residual = mean (run length - frame mean), pages with >= {MINT} tokens. S1: sheet partners' squared residual difference, z > 0 = more alike than pages of the same quire, layout, hand and illustration type ({NPERM} permutations). S2: e-i page correlation, same null. Sheets: {len(SH)} ({collections.Counter(s[1] for s in SH)}).\n",
          "### Controls (lengths shuffled within frame; plants move 15% of runs by one stroke per sheet or page)\n",
          "| Transcription | Layout | Test | Negative: share z < 2 (mean z) | Positive: share z >= 3 (mean z) | Pass |", "|---|---|---|---|---|---|"]
    res, rows, ok_cell, hand_rows = {}, [], {}, []
    for k, f in FILES.items():
        L = lines(repo / f); hd = headers(repo / f)
        for lg in "AB":
            S = [l for l in L if l[0] == lg]; sh = [s for s in SH if s[1] == lg]
            T = {g: toks(S, g) for g in "ei"}; R = {g: page_res(T[g]) for g in "ei"}
            st = strata(info, set(R["e"]) | set(R["i"])); ok = True
            for g in "ei":
                neg, posz = [], []
                for _ in range(NCTL):
                    X = shuffled(T[g], r); neg.append(z1(page_res(X), sh, st, r, 500)[0])
                    unit = {}
                    for s in sh:
                        d = r.choice((1, -1)); unit.update({p: d for p in s[2:]})
                    posz.append(z1(page_res(shift(X, unit, r)), sh, st, r, 500)[0])
                a, b = sum(x < 2 for x in neg) / NCTL, sum(x >= 3 for x in posz) / NCTL; c = a >= .9 and b >= .8; ok_cell[(k, lg, g)] = c
                md.append(f"| {k} | {lg} | S1 {g} | {a:.2f} ({statistics.mean(neg):+.1f}) | {b:.2f} ({statistics.mean(posz):+.1f}) | {'pass' if c else 'FAIL'} |")
                z, n = z1(R[g], sh, st, r); res[(k, lg, f"S1 {g}")] = z
                rows.append(f"| {k} | {lg} | S1 {g}: sheet partners | {n} pairs | {s1(R[g], sh)[0]:.4f} | {z:+.2f} |")
                print(k, lg, g, file=sys.stderr, flush=True)
            neg, posz = [], []
            for _ in range(NCTL):
                Xe, Xi = shuffled(T["e"], r), shuffled(T["i"], r); neg.append(z2(page_res(Xe), page_res(Xi), st, r, 500)[0])
                unit = {p: r.choice((1, -1)) for p in set(R["e"]) | set(R["i"])}
                posz.append(z2(page_res(shift(Xe, unit, r)), page_res(shift(Xi, unit, r)), st, r, 500)[0])
            a, b = sum(x < 2 for x in neg) / NCTL, sum(x >= 3 for x in posz) / NCTL; c = a >= .9 and b >= .8; ok_cell[(k, lg, "ei")] = c
            md.append(f"| {k} | {lg} | S2 e-i | {a:.2f} ({statistics.mean(neg):+.1f}) | {b:.2f} ({statistics.mean(posz):+.1f}) | {'pass' if c else 'FAIL'} |")
            z, n, o = z2(R["e"], R["i"], st, r); res[(k, lg, "S2 e-i")] = z
            rows.append(f"| {k} | {lg} | S2: e and i on the same page | {n} pages | r = {o:+.3f} | {z:+.2f} |")
            for g in "ei":
                hh = collections.defaultdict(list)
                for p, v in R[g].items():
                    pg = next((x for x in hd if key(x) == p), None)
                    if pg: hh[hd[pg].get("H")].append(v)
                hand_rows.append(f"| {k} | {lg} | {g} | " + ", ".join(f"hand {h}: {statistics.mean(v):+.3f} ({len(v)})" for h, v in sorted(hh.items()) if len(v) >= 3) + " |")
    md += ["", "### Voynich", "", "| Transcription | Layout | Test | Units | Statistic | z |", "|---|---|---|---|---:|---:|"] + rows
    md += ["", "### Descriptive: mean page residual by hand (pages)", "", "| Transcription | Layout | Glyph | Hands |", "|---|---|---|---|"] + hand_rows
    out = []
    for lg in "AB":
        for t, cells in (("S1 e", "e"), ("S1 i", "i"), ("S2 e-i", "ei")):
            if not (ok_cell[("ZL", lg, cells)] and ok_cell[("IT", lg, cells)]): out.append(f"{lg} {t}: control-failed"); continue
            rd = {k: "tied" if res[(k, lg, t)] >= 3 else "not tied" if res[(k, lg, t)] < 1 else "undecided" for k in FILES}
            out.append(f"{lg} {t}: " + (rd["ZL"] if rd["ZL"] == rd["IT"] else f"undecided (ZL {rd['ZL']}, IT2a {rd['IT']})"))
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
