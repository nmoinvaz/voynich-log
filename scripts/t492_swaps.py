"""T492: does the glyph mix change more across paragraph starts than inside paragraphs (a few sign
values swapped per paragraph)? See results/t492/plan.md.
Usage: t492_swaps.py REPO BIBLES WORK DL OUTDIR"""
import json, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
from t448_abbreviated_latin import norm  # noqa: E402
from t453_disk import latin_layout, test  # noqa: E402
from t459_hands import jsd  # noqa: E402

SEED, N, SEEDS = 492, 30, 20
SIGNS = "abcdefghilmnopqrstux"
MERGE = str.maketrans("kyz", "cis")


def regroup(pages):
    """latin_layout's [(page, [(words, paragraph_first)])] -> pages of paragraphs of lines"""
    out = []
    for _, ls in pages:
        pg = []
        for ws, first in ls:
            if first: pg.append([])
            pg[-1].append(ws)
        out.append(pg)
    return out


def glyphs(lines):
    return [g for ln in lines for w in ln for g in w]


def pairs(T):
    """[(page, "across"/"within", JSD)]"""
    out = []
    def add(pg, kind, left, right):
        if len(left) >= N and len(right) >= N:
            out.append((pg, kind, jsd(Counter(left[-N:]), Counter(right[:N]))))
    for pg, paras in enumerate(T):
        for i, p in enumerate(paras):
            if len(p) < 3: continue
            if i and len(paras[i - 1]) >= 3:
                add(pg, "across", glyphs(paras[i - 1][1:]), glyphs(p[1:]))
            for a in range(1, len(p) - 2):
                add(pg, "within", glyphs(p[1:a + 1]), glyphs(p[a + 2:]))
    return out


def encipher(T, k, pairwise, seed):
    """20-sign table; at each paragraph start k values change (rotation, or k/2 exchanges)."""
    rnd = random.Random(seed); table = {c: c for c in SIGNS}; out = []
    for pg in T:
        new = []
        for para in pg:
            if k:
                pick = rnd.sample(SIGNS, k)
                for c in ([pick[i:i + 2] for i in range(0, k, 2)] if pairwise else [pick]):
                    vals = [table[x] for x in c]
                    table.update(zip(c, vals[1:] + vals[:1]))
            new.append([[tuple(table[c] for c in w) for w in ln] for ln in para])
        out.append(new)
    return out


def score(T):
    R = pairs(T); r = test(R, lambda g: g == "across")
    return {"across": r["marked"], "within": r["starts"] - r["marked"], "m": r["m"], "o": r["o"],
            "diff": r["diff"], "p": r["p"]}


def save(T, path):
    path.write_text("".join(json.dumps([list(w) for w in ln]) + "\n" for pg in T for para in pg for ln in para))


def row(label, r):
    return (f"| {label} | {r['across']} | {r['within']} | {r['m']:.4f} | {r['o']:.4f} "
            f"| {r['diff']:+.4f} | {r['p']:.4f} |")


HEAD = ["| Text | Across pairs | Within pairs | JSD across | JSD within | Effect | p |",
        "|---|---:|---:|---:|---:|---:|---:|"]
CONDS = [("no swap", 0, False), ("2 signs (1 exchange)", 2, True), ("3 signs (rule)", 3, False),
         ("4 signs (2 exchanges)", 4, True), ("6 signs (3 exchanges)", 6, True)]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, out = Path(sys.argv[1]), Path(sys.argv[5])
    latin = [tuple(w) for w in (norm(x).translate(MERGE) for x in vx.bible("Latin")[:60000]) if w]
    V = {L: SC.structure(L) for L in "AB"}
    res, lines, power = {}, ["## T492: sign values swapped at paragraph starts", "", "### Controls (Latin, seed 492)", ""] + HEAD, []
    ok, strong = True, True
    for L in "AB":
        P = regroup(latin_layout(repo, L, latin))
        print(L, "pages", len(P), "of", len(V[L]), "paragraphs", sum(map(len, P)), "of", sum(map(len, V[L])), file=sys.stderr)
        for label, k, pw in CONDS:
            C = encipher(P, k, pw, SEED); save(C, out / f"control_{L}_swap{k}.lines.jsonl")
            r = score(C); res[f"{L} control {k}"] = r; lines.append(row(f"Latin {L}, {label}", r))
            if k == 0: ok &= r["p"] > .05; continue
            if k == 3: ok &= r["p"] < .01
            R = [score(encipher(P, k, pw, SEED + s)) for s in range(SEEDS)]
            share = sum(x["p"] < .01 for x in R) / SEEDS; diff = sum(x["diff"] for x in R) / SEEDS
            res[f"{L} power {k}"] = {"share": share, "mean_diff": diff, "diffs": [x["diff"] for x in R]}
            power.append(f"| {L} | {label} | {diff:+.4f} | {share:.0%} |")
            if k == 3: strong &= share >= .8
            print(L, label, "done", file=sys.stderr, flush=True)
    lines += ["", f"### Power over {SEEDS} seeds", "", "| Layout | Signs changed | Mean effect | Share with p < .01 |",
              "|---|---|---:|---:|"] + power + ["", f"Control passes: {ok}. 3-sign power at least 80% in both: {strong}.", ""]
    if ok:
        lines += ["### Voynich (ZL)", ""] + HEAD
        for L in "AB":
            r = score(V[L]); res[L] = r; lines.append(row(f"Voynich {L}", r))
        ps = [res[L]["p"] for L in "AB"]
        verdict = ("favored" if all(p < .01 for p in ps) else
                   "refuted" if all(p > .2 for p in ps) and strong else "undecided")
        lines += ["", f"Verdict: **{verdict}**"]
    else:
        lines.append("Verdict: **control-failed** (Voynich not scored)")
    (out / "t492.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
    json.dump(res, open(out / "t492.json", "w"), indent=1)
