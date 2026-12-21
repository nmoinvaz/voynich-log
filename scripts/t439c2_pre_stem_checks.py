"""T439c2 (exploratory, after T439c): what makes the word before a stem start differently in A?

T439c found the word before a stem (PRE) shifted toward the post-stem first-glyph profile in A (R .38 / .39), not in B.
Checks, chosen after seeing that result, no decision rule:
1. Position in line: PRE split by its index in the line (1 = second word, 2+), MID likewise, scored as in T439c.
2. Line-final words: does PRE start like a line's last word? s_LE = log P_LE / P_MID of the first glyph (LE = last word
   of a line that does not end a paragraph), other half of the pages; D_PRE under s_LE over D_LE, by layout. PRE, LE and
   MID are taken as residuals given the previous word's end glyph (as T439c); PG against plain MID scores.
3. Page-matched first-glyph shares of LE, PRE, MID (weighted by each page's post-stem count), A and B.
Usage: t439c2_pre_stem_checks.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402
import t439c_stem_neighbors as N  # noqa: E402

SEED, NBOOT = 4394, 1000
first = C.first


def tokens(L):
    """(page, layout, kind, word, prev end, position); kinds as T439c plus LE (line-final word of a non-final line)."""
    out = []
    for l in L:
        if not l["clean"] or l["ltype"] not in ("P0", "P1"): continue
        ws, gb, n = l["words"], l["gapb"], len(l["words"])
        for i, w in enumerate(ws):
            if i == 0: kind = None if l["pstart"] else "LS"
            elif i == n - 1: kind = None if l["pend"] or gb[i] else "LE"
            elif gb[i]: kind = "PG"
            elif i + 1 < n and gb[i + 1]: kind = "PRE"
            elif gb[i - 1] and i - 1 > 0: kind = "POST2"
            else: kind = "MID"
            if kind: out.append((l["page"], l["lang"], kind, w, N.last(ws[i - 1]) if i and not gb[i] else None, i))
    return out


def score(toks, fold, a_kind):
    fns, exp = {}, {}
    for f in (0, 1):
        tr = [t for t in toks if fold[t[0]] != f]
        fns[f] = C.score_fn([first(t[3]) for t in tr if t[2] == a_kind], [first(t[3]) for t in tr if t[2] == "MID"])
        acc = collections.defaultdict(list)
        for t in toks:
            if t[2] == "MID" and fold[t[0]] == f:
                v = fns[f].get(first(t[3]), 0.0); acc[(t[1], t[4])].append(v); acc[(t[1], None)].append(v)
        exp[f] = {k: sum(v) / len(v) for k, v in acc.items()}
    out = []
    for t in toks:
        f = fold[t[0]]; s = fns[f].get(first(t[3]), 0.0)
        r = s - exp[f].get((t[1], t[4]), exp[f].get((t[1], None), 0.0)) if t[4] is not None and t[2] in JK else s
        out.append((s, r))
    return out


JK = ("PRE", "MID", "POST2", "LE")


def dval(toks, s, kind, pages, sel=lambda t: True, msel=lambda t: True):
    by = collections.defaultdict(lambda: collections.defaultdict(list)); w = collections.Counter()
    k = 1 if kind in JK else 0
    for t, v in zip(toks, s):
        if t[2] == "PG": w[t[0]] += 1
        if t[2] == kind and sel(t): by[t[0]]["X"].append(v[k])
        if t[2] == "MID" and msel(t): by[t[0]]["M"].append(v[k])
    num = den = 0.0
    for p in pages:
        d = by.get(p)
        if not d or not d["X"] or not d["M"] or not w[p]: continue
        x = len(d["X"]); num += x * (sum(d["X"]) / x - sum(d["M"]) / len(d["M"])); den += x
    return num / den if den else float("nan")


def boot(fn, pages, rnd):
    pt = fn(pages); bs = sorted(x for x in (fn([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT)) if x == x)
    return f"{pt:+.3f} ({bs[int(.025 * len(bs))]:+.3f} to {bs[int(.975 * len(bs)) - 1]:+.3f})"


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); md = ["## T439c2 (exploratory): the word before a stem\n"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = tokens(L); fold = C.folds(toks); rnd = random.Random(SEED)
        pgp = sorted({t[0] for t in toks if t[2] == "PG"})
        s_pg = score(toks, fold, "PG"); s_le = score(toks, fold, "LE")
        md += [f"### {v}\n", "| Layout | Check | Value (95% CI) |", "|---|---|---|"]
        for lay in ("A", "B"):
            pp = [p for p in pgp if any(t[0] == p and t[1] == lay for t in toks)]
            dpg = lambda pages: dval(toks, s_pg, "PG", pages)
            for lab, sel in (("position 1 (second word)", lambda t: t[5] == 1), ("position 2+", lambda t: t[5] >= 2)):
                fn = lambda pages, sel=sel: dval(toks, s_pg, "PRE", pages, sel, sel) / dpg(pages)
                n = sum(1 for t in toks if t[2] == "PRE" and t[1] == lay and sel(t))
                md.append(f"| {lay} | R_PRE, PG profile, {lab}, MID at the same positions (n {n}) | {boot(fn, pp, rnd)} |")
            fn = lambda pages: dval(toks, s_le, "PRE", pages) / dval(toks, s_le, "LE", pages)
            md.append(f"| {lay} | PRE toward the line-final words' start profile, share of LE's own shift | {boot(fn, pp, rnd)} |")
            fn = lambda pages: dval(toks, s_pg, "LE", pages) / dpg(pages)
            md.append(f"| {lay} | LE toward the post-stem profile, share of PG's shift | {boot(fn, pp, rnd)} |")
        md += ["", "Page-matched first-glyph shares (weighted by each page's post-stem count):", "",
               "| Layout | Kind | q | t, k | o | d | y | s | ch, sh |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
        for lay in ("A", "B"):
            sub = [t for t in toks if t[1] == lay]
            for k in ("LS", "PG", "PRE", "LE", "MID"):
                row = []
                for gs in ({"q"}, {"t", "k"}, {"o"}, {"d"}, {"y"}, {"s"}, {"ch", "sh"}):
                    row.append(N.shares([t[:5] for t in sub], (k,), gs)[k])
                md.append(f"| {lay} | {k} | " + " | ".join(f"{x:.3f}" for x in row) + " |")
        md.append("")
    (outd / "t439c2.md").write_text("\n".join(md)); print("\n".join(md))
