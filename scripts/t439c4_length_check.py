"""T439c4 (exploratory, after T439c2 and T439d): is the line-final start profile only a matter of word length?

T439c2 saw the word before a stem (PRE) start like a line's last word (LE), and T439d saw the word before a drawing sized
to the room. If both follow from fitting a short word into the room, the start shift of LE and PRE should vanish once
word length is held fixed. Score s = log P_LE / P_MID of the first glyph (other half of the pages). Residuals against
mid-line words: (a) given the previous word's end glyph (as T439c2); (b) given the word's length in glyphs (1-7+) and
layout. D_X = page-weighted mean residual of X minus that of MID, pages with post-stem words, weighted by X count.
Also the mean length in glyphs of LE, PRE and MID words on those pages. 95% CIs from 1,000 page bootstraps. No rule.
Usage: t439c4_length_check.py REPO BIBLES WORK DL OUT_DIR
"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402
import t439c2_pre_stem_checks as C2  # noqa: E402

SEED, NBOOT = 4398, 1000


def glen(w): return min(len(C.G1.findall(w)), 7)


def resid(toks, fold, key):
    fns, exp = {}, {}
    for f in (0, 1):
        tr = [t for t in toks if fold[t[0]] != f]
        fns[f] = C.score_fn([C.first(t[3]) for t in tr if t[2] == "LE"], [C.first(t[3]) for t in tr if t[2] == "MID"])
        acc = collections.defaultdict(list)
        for t in toks:
            if t[2] == "MID" and fold[t[0]] == f: acc[key(t)].append(fns[f].get(C.first(t[3]), 0.0))
        exp[f] = {k: sum(v) / len(v) for k, v in acc.items()}
    return [fns[fold[t[0]]].get(C.first(t[3]), 0.0) - exp[fold[t[0]]].get(key(t), 0.0) for t in toks]


def dval(toks, vals, kind, pages):
    by = collections.defaultdict(lambda: collections.defaultdict(list)); w = collections.Counter(t[0] for t in toks if t[2] == "PG")
    for t, v in zip(toks, vals):
        if t[2] in (kind, "MID"): by[t[0]][t[2]].append(v)
    num = den = 0.0
    for p in pages:
        d = by.get(p)
        if not d or not d[kind] or not d["MID"] or not w[p]: continue
        x = len(d[kind]); num += x * (sum(d[kind]) / x - sum(d["MID"]) / len(d["MID"])); den += x
    return num / den if den else float("nan")


def boot(fn, pages, rnd):
    pt = fn(pages); bs = sorted(x for x in (fn([pages[rnd.randrange(len(pages))] for _ in pages]) for _ in range(NBOOT)) if x == x)
    return f"{pt:+.3f} ({bs[int(.025 * len(bs))]:+.3f} to {bs[int(.975 * len(bs)) - 1]:+.3f})"


if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    md = ["## T439c4 (exploratory): line-final start profile and word length\n",
          "D = shift toward the line-final words' first-glyph profile (log P_LE / P_MID), page-weighted, against mid-line words. 95% CIs from 1,000 page bootstraps.\n"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); toks = C2.tokens(L); fold = C.folds(toks); rnd = random.Random(SEED)
        pgp = sorted({t[0] for t in toks if t[2] == "PG"})
        ra = resid(toks, fold, lambda t: (t[1], t[4])); rb = resid(toks, fold, lambda t: (t[1], glen(t[3])))
        ln = [float(glen(t[3])) for t in toks]
        md += [f"### {v}\n", "| Layout | Kind | D given previous end glyph | D given word length | Mean length minus mid-line (glyphs) |", "|---|---|---|---|---|"]
        for lay in ("A", "B"):
            pp = [p for p in pgp if any(t[0] == p and t[1] == lay for t in toks)]
            for k in ("LE", "PRE"):
                md.append(f"| {lay} | {k} | {boot(lambda pg: dval(toks, ra, k, pg), pp, rnd)} | {boot(lambda pg: dval(toks, rb, k, pg), pp, rnd)} | "
                          f"{boot(lambda pg: dval(toks, ln, k, pg), pp, rnd)} |")
        md.append("")
    (outd / "t439c4.md").write_text("\n".join(md)); print("\n".join(md))
