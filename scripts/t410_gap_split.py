"""T410: where a drawing (a plant stem) splits a line, did the scribe break a word around it, or write whole words on each side?
In-line adjacent pairs, split by kind: across a drawing gap (ZL/IT2a <->) or across an ordinary space. Joined = the two words written
together make a type used at least twice. Null: right words permuted among pairs of the same kind (gap pairs within the layout, space
pairs within the page), 1000 draws; excess and z per kind. Ordinary Voynich spaces join at about twice chance (T406), line breaks not
at all (T404).
Controls: Latin Bible poured into the Voynich's lines with their gaps (plain); the same with 30% of gaps moved inside the word after
them (4+ letters, cut at a random inner point).
Rule, fixed before running. Controls pass if plain Latin has |z_gap| < 3 and the cut Latin z_gap >= 5. Voynich A+B, both
transcriptions: words split at drawings if z_gap >= 3 and excess_gap >= 2x excess_space; gaps act as spaces if z_gap >= 3 and
excess_gap < 2x excess_space; gaps act as line breaks if z_gap < 2 while z_space >= 3; else undecided. Control-failed if a control
fails.
Usage: t410_gap_split.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, SEED, CUT = 1000, 410, .30


def test(L, r):
    vocab = {w for w, c in collections.Counter(tuple(w) for l in L for w in l[2]).items() if c >= 2}
    grp = collections.defaultdict(list)
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        for j in range(len(ws) - 1): grp[("gap", lg) if gaps[j + 1] else ("space", pg)].append((ws[j], ws[j + 1]))
    out = {}
    for kind in ("gap", "space"):
        keys = [k for k in grp if k[0] == kind]; n = sum(len(grp[k]) for k in keys)
        obs = sum(a + b in vocab for k in keys for a, b in grp[k]) / n; null = []
        for _ in range(NPERM if kind == "gap" else NPERM // 5):
            c = 0
            for k in keys:
                rs = [b for _, b in grp[k]]; r.shuffle(rs); c += sum(a + b in vocab for (a, _), b in zip(grp[k], rs))
            null.append(c / n)
        m, sd = statistics.mean(null), statistics.pstdev(null) or 1e-9; out[kind] = (n, obs, m, obs - m, (obs - m) / sd)
    return out


def cut(L, r):
    out = []
    for lg, pg, ws, gaps, st, en in L:
        ws, gaps = [tuple(w) for w in ws], list(gaps); k = 1
        while k < len(ws):
            if gaps[k] and len(ws[k]) >= 4 and r.random() < CUT:
                w = ws[k]; c = r.randint(2, len(w) - 2); ws[k:k + 1] = [w[:c], w[c:]]; gaps[k:k + 1] = [False, True]; k += 1
            k += 1
        out.append((lg, pg, ws, gaps, st, en))
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); lat = pour(ZL, [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w])
    texts = [("Latin in the Voynich's lines", lat), ("Latin, 30% of gaps moved inside a word", cut(lat, random.Random(SEED)))]
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = ZL if k == "ZL" else lines(repo / f"voynich_20261028/data/{f}.txt")
        texts += [(f"Voynich {k} A+B", L), (f"Voynich {k} A", [l for l in L if l[0] == "A"]), (f"Voynich {k} B", [l for l in L if l[0] == "B"])]
    md = ["## T410: words split around drawings?\n", "Joined = the two words written together make a type used at least twice. "
          f"Null: right words permuted within kind (gap pairs per layout, space pairs per page).\n",
          "| Text | Kind | Pairs | Joined | Null | Excess | z |", "|---|---|---:|---:|---:|---:|---:|"]
    res = {}
    for name, L in texts:
        o = test(L, r); res[name] = o; print(name, file=sys.stderr, flush=True)
        for kind in ("gap", "space"):
            n, obs, m, ex, z = o[kind]; md.append(f"| {name} | {kind} | {n} | {obs:.4f} | {m:.4f} | {ex:+.4f} | {z:.1f} |")
    ok = abs(res["Latin in the Voynich's lines"]["gap"][4]) < 3 and res["Latin, 30% of gaps moved inside a word"]["gap"][4] >= 5
    def ans(o):
        eg, zg, es, zs = o["gap"][3], o["gap"][4], o["space"][3], o["space"][4]
        if zg >= 3: return "split" if eg >= 2 * es else "space"
        return "break" if zg < 2 and zs >= 3 else "undecided"
    a = [ans(res["Voynich ZL A+B"]), ans(res["Voynich IT A+B"])]
    names = {"split": "words split at drawings", "space": "gaps act as spaces", "break": "gaps act as line breaks", "undecided": "undecided"}
    verdict = "control-failed" if not ok else names[a[0]] if a[0] == a[1] else "undecided"
    md += ["", f"Controls: {'pass' if ok else 'FAIL'}. Verdict: {verdict}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
