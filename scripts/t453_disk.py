"""T453: do glyph counts change more at line starts opened by a rare glyph (a disk turned at an index sign)?
See results/t453/plan.md. Usage: t453_disk.py REPO BIBLES WORK DL OUTDIR"""
import json, math, random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t448_abbreviated_latin import norm  # noqa: E402
from t459_hands import page_info, jsd  # noqa: E402

SEED, N, NULL, RARE = 453, 30, 10000, .05
GALLOWS = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}
ABC = "abcdefghiklmnopqrstuxyz"
INDEX = [f"I{i}" for i in range(8)]


def voynich(repo, L):
    """[(page, [(words, paragraph_first)])]"""
    pages = []
    for lang, pg, ws, st, _ in zl_lines(repo):
        if lang != L: continue
        new = not pages or pages[-1][0] != pg
        if new: pages.append((pg, []))
        pages[-1][1].append(([tuple(w) for w in ws], st or new))
    return pages


def openers(pages):
    return Counter(ws[0][0] for _, ls in pages for ws, first in ls if not first)


def rare(pages):
    c = openers(pages); n = sum(c.values())
    return lambda g: c[g] / n < RARE


def starts(pages, with_first=False):
    """[(page, first glyph, JSD)] for every eligible line start."""
    out = []
    for pg, ls in pages:
        stream = [g for ws, _ in ls for w in ws for g in w]; o = 0
        for i, (ws, first) in enumerate(ls):
            after = o + len(ws[0])
            if (with_first or not first) and o >= N and after + N <= len(stream):
                out.append((pg, ws[0][0], jsd(Counter(stream[o - N:o]), Counter(stream[after:after + N]))))
            o += sum(map(len, ws))
    return out


def test(rows, marked, group=lambda pg: pg, draws=NULL, seed=SEED):
    """rows from starts(); marked: predicate on the first glyph."""
    flags = [marked(g) for _, g, _ in rows]; vals = [d for _, _, d in rows]
    k, n = sum(flags), len(rows)
    if not 0 < k < n: return {"starts": n, "marked": k, "p": float("nan"), "diff": float("nan"), "m": float("nan"), "o": float("nan")}
    groups = {}
    for i, (pg, _, _) in enumerate(rows): groups.setdefault(group(pg), []).append(i)
    mixed = [([vals[i] for i in g], sum(flags[i] for i in g)) for g in groups.values()]
    fixed = sum(sum(v) for v, c in mixed if c == len(v))
    mixed = [(v, c) for v, c in mixed if 0 < c < len(v)]
    total = sum(vals); diff = lambda s: s / k - (total - s) / (n - k)
    obs = sum(d for d, f in zip(vals, flags) if f); rnd = random.Random(seed)
    hit = sum(fixed + sum(sum(rnd.sample(v, c)) for v, c in mixed) >= obs - 1e-12 for _ in range(draws))
    return {"starts": n, "marked": k, "m": obs / k, "o": (total - obs) / (n - k), "diff": diff(obs), "p": (1 + hit) / (draws + 1)}


def latin_layout(repo, L, latin):
    T = SC.structure(L); vm = SC.mean_len(SC.words(T))
    stream = latin[30000:] if L == "B" else latin
    W = SC.wrap_into(stream, SC.skeleton(T), SC.mean_len(latin[:20000]) / vm)
    return [(f"p{i}", [(ln, j == 0) for para in pg for j, ln in enumerate(para)]) for i, pg in enumerate(W)]


def encipher(pages, k, share, seed):
    """Sign k random body lines; a share of the signed lines turn the disk."""
    rnd = random.Random(seed)
    body = [(i, j) for i, (_, ls) in enumerate(pages) for j, (_, first) in enumerate(ls) if not first]
    signed = rnd.sample(body, k); turn = set(rnd.sample(signed, round(k * share))); signed = set(signed)
    off, out = 0, []
    for i, (pg, ls) in enumerate(pages):
        new = []
        for j, (ws, first) in enumerate(ls):
            if (i, j) in turn: off = (off + rnd.randrange(1, len(ABC))) % len(ABC)
            ws = [tuple(ABC[(ABC.index(c) + off) % len(ABC)] for c in w if c in ABC) for w in ws]
            if (i, j) in signed: ws[0] = (rnd.choice(INDEX),) + ws[0]
            new.append((ws, first))
        out.append((pg, new))
    return out


def save(pages, path):
    path.write_text("".join(json.dumps([list(w) for w in ws]) + "\n" for _, ls in pages for ws, _ in ls))


def row(label, r):
    return f"| {label} | {r['starts']} | {r['marked']} | {r['m']:.4f} | {r['o']:.4f} | {r['diff']:+.4f} | {r['p']:.4f} |"


HEAD = ["| Text | Starts | Marked | JSD marked | JSD ordinary | Difference | p |", "|---|---:|---:|---:|---:|---:|---:|"]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, out = Path(sys.argv[1]), Path(sys.argv[5])
    latin = [tuple(w) for w in map(norm, vx.bible("Latin")) if w]
    V = {L: voynich(repo, L) for L in "AB"}
    res, lines = {}, ["## T453: disk turned at a marked line start", "", "### Positive control (Latin, turning disk)", ""] + HEAD
    ok = True
    for L in "AB":
        rv = rare(V[L]); k = sum(rv(g) for _, g, _ in starts(V[L]))
        P = latin_layout(repo, L, latin)
        for share in (1, .5, .25):
            for s in range(5 if share == 1 else 1):
                C = encipher(P, k, share, SEED + s)
                if s == 0: save(C, out / f"control_{L}_turn{int(share * 100)}.lines.jsonl")
                R = starts(C); r = test(R, lambda g: g in INDEX); res[f"{L} control {share} seed {s}"] = r
                lines.append(row(f"{L}, {share:.0%} of signed lines turn, seed {s}", r))
                if share == 1:
                    ok &= r["p"] < .01
                    if s == 0:
                        b = test(R, rare(C)); res[f"{L} control blind"] = b; lines.append(row(f"{L}, blind 5% rule, seed 0 (descriptive)", b))
        print(L, "control done", file=sys.stderr, flush=True)
    lines += ["", f"Control passes: {ok}", ""]
    if ok:
        lines += ["### Voynich", ""] + HEAD
        ps = {}
        for L in "AB":
            r = test(starts(V[L]), rare(V[L])); ps[L] = r["p"]; res[L] = r; lines.append(row(f"Voynich {L}", r))
            c = openers(V[L]); n = sum(c.values()); f = rare(V[L])
            res[f"{L} rare glyphs"] = {g: c[g] for g in c if f(g)}
        lines += [""] + [f"- Marked glyphs in {L} (openers, of {sum(openers(V[L]).values())} body lines): " +
                         ", ".join(f"{g} {c}" for g, c in Counter(res[f"{L} rare glyphs"]).most_common()) for L in "AB"]
        verdict = "favored" if all(p < .01 for p in ps.values()) else "refuted" if all(p > .2 for p in ps.values()) else "undecided"
        lines += ["", f"Verdict: **{verdict}**", "", "### Exploratory", ""] + HEAD
        info = page_info()
        for L in "AB":
            R = starts(V[L]); f = rare(V[L])
            E = {"null within section": test(R, f, group=lambda pg: info[pg]["section"]),
                 "with paragraph-first lines": test(starts(V[L], True), f),
                 "marked = gallows opener": test(R, lambda g: g in GALLOWS)}
            for h in sorted({info[pg]["hand"] or "?" for pg, _, _ in R}):
                E[f"hand {h}"] = test([x for x in R if (info[x[0]]["hand"] or "?") == h], f)
            for k, r in E.items(): res[f"{L} {k}"] = r; lines.append(row(f"{L}, {k}", r))
    else:
        lines.append("Verdict: **control-failed** (Voynich not scored)")
    (out / "t453.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
    json.dump(res, open(out / "t453.json", "w"), indent=1)
