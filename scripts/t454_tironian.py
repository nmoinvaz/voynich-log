"""T454: do the commonest Voynich words keep the neighbours of the commonest abbreviated-Latin words?
See results/t454/plan.md. Usage: t454_tironian.py REPO BIBLES WORK DL OUTDIR"""
import html, json, random, re, sys
from collections import Counter
from itertools import cycle
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t448_abbreviated_latin import abbreviate, norm, pliny  # noqa: E402

SEED, K, STARTS, RANDOM, SHUFFLES, LAM, HELD = 454, 30, 10, 1000, 300, .5, 300000
SWAPS = [(a, b) for a in range(K) for b in range(a + 1, K)]


def bible(dl, name):
    """Every word of a Bible; vx.bible stops at 60,000."""
    raw = (dl / "bible" / f"{name}.xml").read_text(encoding="utf-8")
    segs = re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S)
    return [w for seg in segs for w in re.findall(r"[^\W\d_]+", html.unescape(seg).casefold())]


def cut(words, lengths, whole=False):
    """Words as lines of the given lengths; whole: cycle the lengths until the words run out."""
    out, i = [], 0
    for n in cycle(lengths) if whole else lengths:
        if i + n > len(words): break
        out.append(words[i:i + n]); i += n
    return out


def profile(lines):
    c = Counter(w for l in lines for w in l); top = [w for w, _ in c.most_common(K)]; ix = {w: i for i, w in enumerate(top)}
    m = np.zeros((K, K))
    for l in lines:
        for a, b in zip(l, l[1:]):
            if a in ix and b in ix: m[ix[a], ix[b]] += 1
    e = np.outer(m.sum(1), m.sum(0)) / m.sum(); R = (m - e) / np.sqrt(e + 1)
    norms = np.sqrt((R ** 2).sum(1) + (R ** 2).sum(0))
    return top, R, np.where(norms == 0, 1, norms), np.log([c[w] / c.total() for w in top])


def scores(S, T, P):
    """Per matching in P (n x K): (mean cosine, objective)."""
    _, R, nr, f = S; _, Q, nq, g = T
    M = Q[P[:, :, None], P[:, None, :]]; den = nr[None, :] * nq[P]
    cos = ((R[None] * M).sum(2) + (R.T[None] * M.transpose(0, 2, 1)).sum(2)) / den
    return cos.mean(1), cos.sum(1) - LAM * np.abs(f[None] - g[P]).sum(1)


def match(S, T, seed):
    rnd = np.random.default_rng(seed); A = np.array([a for a, _ in SWAPS]); B = np.array([b for _, b in SWAPS]); rows = np.arange(len(SWAPS))
    best, objs = None, []
    for s in range(STARTS):
        p = np.arange(K) if s == 0 else rnd.permutation(K)  # both top lists are in frequency order
        obj = scores(S, T, p[None])[1][0]
        while True:
            P = np.tile(p, (len(SWAPS), 1)); P[rows, A], P[rows, B] = p[B], p[A]
            o = scores(S, T, P)[1]; i = int(o.argmax())
            if o[i] <= obj + 1e-12: break
            p, obj = P[i], o[i]
        objs.append(obj)
        if best is None or obj > best[1]: best = (p, obj)
    return best[0], float(scores(S, T, best[0][None])[0][0]), int(sum(o > best[1] - 1e-9 for o in objs))


def judge(src, T, label):
    S = profile(src); p, s, again = match(S, T, SEED)
    rnd = np.random.default_rng(SEED + 1)
    r1 = scores(S, T, np.array([rnd.permutation(K) for _ in range(RANDOM)]))[0]
    sh = random.Random(SEED + 2); r2 = []
    for _ in range(SHUFFLES):
        r2.append(match(profile([sh.sample(l, len(l)) for l in src]), T, SEED)[1])
    r = {"S": s, "random_share": float((r1 < s).mean()), "random_q99": float(np.quantile(r1, .99)), "shuffled_share": float(np.mean(np.array(r2) < s)),
         "shuffled_mean": float(np.mean(r2)), "shuffled_q99": float(np.quantile(r2, .99)), "starts_at_best": again,
         "pairs": [[" ".join(S[0][i]), " ".join(T[0][p[i]])] for i in range(K)]}
    r["beats"] = r["random_share"] >= .99 and r["shuffled_share"] >= .99
    print(label, {k: v for k, v in r.items() if k != "pairs"}, file=sys.stderr, flush=True)
    return r


def recover(src, T, seed):
    """Relabel src's words by a random code, match, count the words that come back to themselves."""
    rnd = random.Random(seed); vocab = sorted({w for l in src for w in l}); code = [(f"w{i}",) for i in range(len(vocab))]; rnd.shuffle(code)
    enc = dict(zip(vocab, code)); dec = {v: k for k, v in enc.items()}
    lines = [[enc[w] for w in l] for l in src]
    S = profile(lines); p, s, again = match(S, T, SEED)
    hit = sum(dec[S[0][i]] == T[0][p[i]] for i in range(K))
    return lines, {"recovered": hit / K, "in_both_lists": len({dec[w] for w in S[0]} & set(T[0])) / K, "S": s, "starts_at_best": again}


def save(lines, path):
    path.write_text("".join(json.dumps([list(w) for w in l]) + "\n" for l in lines))


def row(label, r):
    return (f"| {label} | {r['S']:.3f} | {r['random_share']:.1%} | {r['shuffled_mean']:.3f} | {r['shuffled_q99']:.3f} | "
            f"{r['shuffled_share']:.1%} | {'yes' if r['beats'] else 'no'} |")


HEAD = ["| Source vs reference | S | Random matchings below | Shuffled S, mean | Shuffled S, q99 | Shuffled below | Beats |",
        "|---|---:|---:|---:|---:|---:|---|"]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5])
    abbr = lambda ws: [abbreviate(w, True) for w in ws]
    bib = abbr([w for w in map(norm, bible(dl, "Latin")) if w]); pl = abbr(pliny(dl))
    ita = [tuple(w) for w in bible(dl, "Italian")]; timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    V = {L: [[tuple(g) for g in ws] for lang, _, ws, _, _ in zl_lines(repo) if lang == L] for L in "AB"}
    lens = {L: [len(l) for l in V[L]] for L in "AB"}
    res, ok = {}, True
    lines = ["## T454: common words as single signs", "", f"Latin Bible {len(bib):,} words, Pliny {len(pl):,}, "
             f"Voynich A {sum(lens['A']):,}, B {sum(lens['B']):,}, Timm {len(timm):,}.", "", "### Control (a): relabeled Latin Bible", "",
             "| Size | Words | Recovered of 30 | In both top lists | S |", "|---|---:|---:|---:|---:|"]
    for L in "AB":
        src = cut(bib[HELD:], lens[L]); used = sum(map(len, src))
        ref = profile(cut(bib[:HELD] + bib[HELD + used:], lens[L], True))
        code, r = recover(src, ref, SEED); save(code, out / f"control_code_{L}.lines.jsonl")
        big = cut(bib[HELD:HELD + 200000], lens[L], True)
        _, rb = recover(big, profile(cut(bib[:HELD] + bib[HELD + 200000:], lens[L], True)), SEED)
        res[f"a {L}"], res[f"a {L} 200k"] = r, rb; ok &= r["recovered"] >= .5
        for name, x, n in ((L, r, used), (f"{L} lines, 200k words (descriptive)", rb, sum(map(len, big)))):
            lines.append(f"| {name} | {n:,} | {x['recovered']:.0%} | {x['in_both_lists']:.0%} | {x['S']:.3f} |")
        print("a", L, r, rb, file=sys.stderr, flush=True)
    lines += ["", "### Control (b): Italian Bible against Latin Bible", ""] + HEAD
    for L in "AB":
        src = cut(ita[HELD:], lens[L]); save(src, out / f"control_italian_{L}.lines.jsonl")
        r = judge(src, profile(cut(bib, lens[L], True)), f"b {L}"); res[f"b {L}"] = r; ok &= r["beats"]
        lines.append(row(f"Italian, {L} size", r))
    lines += ["", f"Controls pass: {ok}", ""]
    refs = {L: {n: profile(cut(t, lens[L], True)) for n, t in (("Bible", bib), ("Pliny", pl))} for L in "AB"}
    lines += ["### Timm's generator (descriptive, B line lengths)", ""] + HEAD
    ts = cut(timm, lens["B"]); save(ts, out / "timm.lines.jsonl")
    for n, T in refs["B"].items():
        r = judge(ts, T, f"timm {n}"); res[f"timm {n}"] = r; lines.append(row(f"Timm vs {n}", r))
    if ok:
        lines += ["", "### Voynich", ""] + HEAD
        for L in "AB":
            for n, T in refs[L].items():
                r = judge(V[L], T, f"V {L} {n}"); res[f"V {L} {n}"] = r; lines.append(row(f"Voynich {L} vs {n}", r))
        rs = [res[f"V {L} {n}"] for L in "AB" for n in ("Bible", "Pliny")]
        verdict = "favored" if all(r["beats"] for r in rs) else "refuted" if all(r["shuffled_share"] < .95 for r in rs) else "undecided"
        lines += ["", f"Verdict: **{verdict}**"]
    else:
        lines += ["", "Verdict: **control-failed** (Voynich not scored)"]
    (out / "t454.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
    json.dump(res, open(out / "t454.json", "w"), indent=1)
