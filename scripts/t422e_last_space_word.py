"""T422e (exploratory): is ZL's doubtful space before a line's last word a narrow space whatever the word, or a join doubt about short
line-end forms?
Scribe's process, two versions. Squeeze: the scribe narrows the space before the last word, whatever word it is, to fit it in.
Join doubt: the last word is often a short line-end form (m for r, item 8; `am`, `dam`), written close to the word before like a
detached ending, so ZL doubts the space only before such words.
Falsifier of the squeeze: the k1 excess is confined to last words of 1-2 glyph units or ending in m or g; long last words (5+ units)
and last words not ending in m or g show no excess.
Exploratory: every line here was seen in aggregate (T418d2: lines without gaps; T422b: lines with gaps); only the split by the last
word is new. ZL only (IT2a marks no uncertain spaces).
Spaces: k1 = the space before the last word of a non-final paragraph line (T418d's k1 in lines without gaps, T422b's k1m in gap
lines); reference = T422b's mid-line spaces. OR = Mantel-Haenszel against the reference, strata page x left word's last glyph class x
right word length (T422b); CIs: pages resampled (1000). Splits of k1 by the last word: ends in m or g / ends otherwise; length 1-2 /
3-4 / 5+ glyph units.
Controls (10 runs, marks shuffled within page and context): negative: each split reads CI above 1 in at most 1 of 10; plant: k1 rate
doubled in every split, CI above 1 in at least 8 of 10 for the two splits the rule uses (not m/g, 5+).
Rule, fixed before running: squeeze if the not-m/g split and the 5+ split both have CI above 1; join doubt if either has its CI's upper
end below 1.2 while the m/g or the 1-2 split has CI above 1; else undecided. Control-failed if a control misses its bar.
Usage: t422e_last_space_word.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t418c_short_line_end import full_lines  # noqa: E402
from t418d_margin_squeeze import OR, lb, shuffled  # noqa: E402
from t422b_stem_squeeze import ci, cls, records  # noqa: E402

NRUN, SEED = 10, 4225
SPLITS = (("ends in m or g", lambda w: w[-1] in ("m", "g")), ("ends otherwise", lambda w: w[-1] not in ("m", "g")),
          ("length 1-2", lambda w: len(w) <= 2), ("length 3-4", lambda w: 3 <= len(w) <= 4), ("length 5+", lambda w: len(w) >= 5))
RULE = ("ends otherwise", "length 5+")


def k1s(L):
    """k1 records [page, 'k1m', '-', context, uncertain, last word] of non-final lines, with and without gaps."""
    med = collections.defaultdict(list)
    for l in L:
        if not l["plast"]: med[l["page"]].append(1)
    out = []
    for l in L:
        if l["plast"] or l["lg"] not in ("A", "B") or l["page"] not in med: continue
        t = l["toks"]; n = len(t); j = n - 1
        if j < 2: continue
        (_, a), (s, b) = t[j - 1], t[j]
        if a is None or b is None or s not in (".", ","): continue
        out.append([l["page"], "k1m", "-", (l["page"], cls(a[-1]), lb(len(b))), s == ",", tuple(b)])
    return out


def split_sets(mid, K):
    return {nm: mid + [g[:5] for g in K if f(g[5])] for nm, f in SPLITS}


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = full_lines(repo / "voynich_20261028/data/ZL3b-n.txt")
    mid = [g for g in records(ZL, lead=True) if g[1] == "mid"]; K = k1s(ZL)
    md = ["## T422e (exploratory): doubtful last spaces by the last word (ZL only)\n",
          "k1 = space before the last word of non-final lines (with and without drawing gaps); reference = mid-line spaces of the same page "
          "(T422b). Mantel-Haenszel OR, strata page x left last glyph class x right length; CI: pages resampled.\n",
          "### Controls (marks shuffled within page and context; 10 runs)\n", "| Split | Negative: CI above 1 | Doubled k1 rate: CI above 1 |", "|---|---:|---:|"]
    tally = collections.Counter()
    for kind in ("negative", "doubled"):
        for k in range(NRUN):
            rr = random.Random(SEED + 41 * k + len(kind)); allg = mid + [g[:5] + [i] for i, g in enumerate(K)]
            X = shuffled([g[:5] for g in allg], rr); Xk = [x + [K[allg[i][5]][5]] for i, x in enumerate(X) if x[1] == "k1m"]; Xm = [x for x in X if x[1] == "mid"]
            if kind == "doubled":
                r0 = sum(x[4] for x in Xk) / len(Xk); p = r0 / (1 - r0)
                for x in Xk:
                    if not x[4] and rr.random() < p: x[4] = True
            S = split_sets(Xm, Xk)
            for nm, G in S.items(): tally[(kind, nm)] += ci(G, rr, "k1m", 500)[0] > 1
            print(kind, k, file=sys.stderr, flush=True)
    for nm, _ in SPLITS: md.append(f"| {nm} | {tally[('negative', nm)]}/10 | {tally[('doubled', nm)]}/10 |")
    ctl = all(tally[("negative", nm)] <= 1 for nm, _ in SPLITS) and all(tally[("doubled", nm)] >= 8 for nm in RULE)
    md += ["", f"Controls: {'pass' if ctl else 'FAIL'} (negative at most 1 of 10 in every split; doubled rate at least 8 of 10 in the "
           "not-m/g and 5+ splits).\n", "### Voynich ZL\n", "| Split of k1 by the last word | k1 rate (n) | Reference rate | OR | 95% CI |",
           "|---|---|---:|---:|---|"]
    S = split_sets(mid, K); rm = sum(g[4] for g in mid) / len(mid); res = {}
    for nm, G in S.items():
        kk = [g for g in G if g[1] == "k1m"]; o = OR(G, "k1m"); lo, hi = ci(G, r, "k1m"); res[nm] = (o, lo, hi)
        md.append(f"| {nm} | {sum(g[4] for g in kk) / len(kk):.3f} ({len(kk)}) | {rm:.3f} | {o:.2f} | {lo:.2f} to {hi:.2f} |")
        print(md[-1], file=sys.stderr, flush=True)
    sq = all(res[nm][1] > 1 for nm in RULE)
    jd = any(res[nm][2] < 1.2 for nm in RULE) and (res["ends in m or g"][1] > 1 or res["length 1-2"][1] > 1)
    v = "control-failed" if not ctl else "squeeze (narrow space whatever the last word)" if sq else "join doubt (short line-end forms)" if jd else "undecided"
    md += ["", f"- Not m/g OR {res['ends otherwise'][0]:.2f} ({res['ends otherwise'][1]:.2f} to {res['ends otherwise'][2]:.2f}); 5+ OR "
           f"{res['length 5+'][0]:.2f} ({res['length 5+'][1]:.2f} to {res['length 5+'][2]:.2f}): {v} (exploratory)."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
