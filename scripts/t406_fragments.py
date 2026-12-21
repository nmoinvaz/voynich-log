"""T406: are the few Voynich words that do not end in a closing glyph really fragments, cut from the next word by a space?
Uncertain spaces follow words ending in o 5x as often as words ending in a closer (35% vs 6.5%, T402 notes). If the scribe's words
always close, a non-closing word plus the next word should make an ordinary word.
Classes by the left word's last symbol: N = symbols that end under 20% of the 2+ symbol words they occur in (in that text), C = the
rest. In-line adjacent pairs, no drawing gap between. Joined = the concatenation is a type used at least twice. Null: right words
permuted among the pairs of the same page and class, 500 draws; excess = joined share - null mean; z.
Controls: Latin Bible poured into the Voynich's lines (plain); the same with 5% of words of 4+ letters cut at a random inner point
into two words before pouring.
Rule, fixed before running. Controls pass if plain Latin has z_N < 3 and cut Latin has z_N >= 5 with excess_N >= 3x max(excess_C,
.001). Voynich A+B: fragments if z_N >= 5 and excess_N >= 3x max(excess_C, .001) in ZL and IT2a; not fragments if z_N < 3 in both;
else undecided. Control-failed if a control fails. A and B rows are exploratory.
Usage: t406_fragments.py REPO BIBLES WORK DL OUT.md"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t227_228 import bible_u  # noqa: E402
from t231_naibbe_hybrid import clean  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t356_vertical_word import pour  # noqa: E402

NPERM, SEED, CUT = 500, 406, .05


def test(L, r):
    W = [tuple(w) for l in L for w in l[2]]; vocab = {w for w, c in collections.Counter(W).items() if c >= 2}
    w2 = [w for w in W if len(w) >= 2]; tot = collections.Counter(s for w in w2 for s in w); fin = collections.Counter(w[-1] for w in w2)
    N = {s for s in tot if fin[s] / tot[s] < .20}
    grp = collections.defaultdict(list)
    for lg, pg, ws, gaps, st, en in L:
        ws = [tuple(w) for w in ws]
        for j in range(len(ws) - 1):
            if not gaps[j + 1]: grp[(pg, "N" if ws[j][-1] in N else "C")].append((ws[j], ws[j + 1]))
    out = {}
    for cls in "NC":
        keys = [k for k in grp if k[1] == cls]; n = sum(len(grp[k]) for k in keys)
        obs = sum(a + b in vocab for k in keys for a, b in grp[k]) / n; null = []
        for _ in range(NPERM):
            k2 = 0
            for k in keys:
                rs = [b for _, b in grp[k]]; r.shuffle(rs); k2 += sum(a + b in vocab for (a, _), b in zip(grp[k], rs))
            null.append(k2 / n)
        m, sd = statistics.mean(null), statistics.pstdev(null) or 1e-9; out[cls] = (n, obs, m, obs - m, (obs - m) / sd)
    return out, "".join(sorted(N))[:40]


def cut(ws, r):
    out = []
    for w in ws:
        if len(w) >= 4 and r.random() < CUT: k = r.randint(2, len(w) - 2); out += [w[:k], w[k:]]
        else: out.append(w)
    return out


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    ZL = lines(repo / "voynich_20261028/data/ZL3b-n.txt"); lat = [w for w in (clean(x) for x in bible_u(bib, "Latin")) if w]
    texts = [("Latin in the Voynich's lines", pour(ZL, lat)), ("Latin, 5% of words cut in two", pour(ZL, cut(lat, random.Random(SEED))))]
    for k, f in (("ZL", "ZL3b-n"), ("IT", "IT2a-n")):
        L = ZL if k == "ZL" else lines(repo / f"voynich_20261028/data/{f}.txt")
        texts += [(f"Voynich {k} A+B", L), (f"Voynich {k} A", [l for l in L if l[0] == "A"]), (f"Voynich {k} B", [l for l in L if l[0] == "B"])]
    md = ["## T406: are non-closing words fragments of the next word?\n",
          "N = left word ends in a symbol that ends under 20% of its words; C = the rest. Joined = the two words written together make a type "
          f"used at least twice. Null: right words permuted within page and class, {NPERM} draws.\n",
          "| Text | N symbols | Class | Pairs | Joined | Null | Excess | z |", "|---|---|---|---:|---:|---:|---:|---:|"]
    res = {}
    for name, L in texts:
        o, ns = test(L, r); res[name] = o; print(name, file=sys.stderr, flush=True)
        for cls in "NC":
            n, obs, m, ex, z = o[cls]; md.append(f"| {name} | {ns if cls == 'N' else ''} | {cls} | {n} | {obs:.4f} | {m:.4f} | {ex:+.4f} | {z:.1f} |")
    frag = lambda o: o["N"][4] >= 5 and o["N"][3] >= 3 * max(o["C"][3], .001)
    ok = res["Latin in the Voynich's lines"]["N"][4] < 3 and frag(res["Latin, 5% of words cut in two"])
    v = [res["Voynich ZL A+B"], res["Voynich IT A+B"]]
    verdict = "control-failed" if not ok else "fragments" if all(frag(o) for o in v) else "not fragments" if all(o["N"][4] < 3 for o in v) else "undecided"
    md += ["", f"Controls: {'pass' if ok else 'FAIL'}. Verdict: {verdict}."]
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
