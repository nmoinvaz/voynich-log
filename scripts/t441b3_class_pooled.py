"""T441b3: T441b with a pooled measure. Does the start of a word's core keep the word's page information, as a class code's genus does?

Scribe's process tested: as T441b (Friedman, Tiltman, D'Imperio: class symbol, subclass, species, then ending). Reason for this
variant: T441b failed its control because its mean pair correlation rests on rare-type pairs and is noisy (Roget-coded KJV D
+.012 inside the natural spread -.026 to +.029). Pooling every token by its first core symbols uses all tokens at once.
In a class code, words that share a genus share subject matter, so pooling them by the genus keeps much of their page
information; pooling them by the last core symbol (a species digit shared across classes) keeps little. In a natural language or a
letter cipher of one, pooling by a single letter keeps little at either end.
Core = word minus first and last symbol (all texts), cores of 2+ symbols. EMI(X) = MI(X; page) - mean MI with page labels shuffled
across tokens (10 shuffles). Retention A_k = EMI(first k core symbols) / EMI(core), Z_k = EMI(last k core symbols) / EMI(core).
D = (A_1 + A_2) - (Z_1 + Z_2): above 0 when the core's start carries the topic, below 0 when its end does.
Texts, sizes and stretches as T441b: Roget-coded KJV (positive), the same with the core backwards (mirror), the Beck-style
dictionary code (descriptive); negatives: the 16 natural Bible languages of T441c, Naibbe's verbose cipher, Timm & Schinner's text.
Rule, fixed before running (as T441b). Controls (phase "controls"): at each size the lowest positive D must exceed the highest
negative D (D_neg) and the highest mirror D must lie below the lowest negative D (D_negmin); else control-failed. Voynich (phase
"score"; ZL, IT2a x A, B; real pages): "genus-first" if D >= (D_neg + D_pos)/2 in all four cells; "genus-last" if
D <= (D_negmin + D_mir)/2 in all four; "not a class code" if D_negmin <= D <= D_neg in all four; otherwise undecided.
Usage: t441b3_class_pooled.py REPO BIBLES WORK DL OUT.md {controls|score}"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u, norm  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t441b_taxonomy import SIZES, beck_code, pages_of, roget_code, stretches  # noqa: E402
from t441c_invented_roots import NATURAL  # noqa: E402

NSH, SEED = 10, 4413


def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values() if v)


def mi(xs, ys): return H(collections.Counter(xs)) + H(collections.Counter(ys)) - H(collections.Counter(zip(xs, ys)))


def dstat(pages, rnd):
    toks = [(p, w[1:-1]) for p, pg in enumerate(pages) for w in pg if len(w) >= 4]
    P = [p for p, _ in toks]; C = [c for _, c in toks]; nulls = [rnd.sample(P, len(P)) for _ in range(NSH)]
    emi = lambda X: mi(X, P) - statistics.mean(mi(X, q) for q in nulls)
    full = emi(C)
    A = [emi([c[:k] for c in C]) / full for k in (1, 2)]; Z = [emi([c[-k:] for c in C]) / full for k in (1, 2)]
    return sum(A) - sum(Z), A, Z, full


if __name__ == "__main__":
    repo, bib, dl, outp, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), sys.argv[6]
    rnd = random.Random(SEED); eng = bible_u(bib, "English"); syms = lambda ws: [tuple(w) for w in ws]
    texts = {"Roget-coded KJV (positive)": roget_code(eng, dl)[0], "Roget-coded KJV, core backwards (mirror)": roget_code(eng, dl, mirror=True)[0],
             "Beck-style dictionary code of the KJV": beck_code(eng)}
    texts.update({n: syms(norm(bible_u(bib, n)) if n == "Latin" else bible_u(bib, n)) for n in NATURAL})
    texts["Naibbe verbose cipher"] = [tuple(mx.vx.glyphs(w)) for w in (repo / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split() if w.isalpha()]
    texts["Timm & Schinner generator"] = [tuple(mx.vx.glyphs(w)) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split() if w.isalpha()]
    role = {"Roget-coded KJV (positive)": "pos", "Roget-coded KJV, core backwards (mirror)": "mir", "Beck-style dictionary code of the KJV": "desc"}
    md = ["## T441b3: pooled page information at the start and end of the core\n",
          "| Text | Size | Stretches | D mean | D range | A_1 | A_2 | Z_1 | Z_2 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    bounds = {}
    for size, (n, psz) in SIZES.items():
        vals = collections.defaultdict(list)
        for name, ws in texts.items():
            res = [dstat(pages_of(s, psz), rnd) for s in stretches(ws, n)]
            if not res: continue
            Ds = [r[0] for r in res]; vals[role.get(name, "neg")] += Ds
            mean = lambda f: statistics.mean(f(r) for r in res)
            md.append(f"| {name} | {size} | {len(res)} | {statistics.mean(Ds):+.3f} | {min(Ds):+.3f} to {max(Ds):+.3f} | {mean(lambda r: r[1][0]):.3f} | "
                      f"{mean(lambda r: r[1][1]):.3f} | {mean(lambda r: r[2][0]):.3f} | {mean(lambda r: r[2][1]):.3f} |")
            print(name, size, file=sys.stderr, flush=True)
        bounds[size] = dict(neg=max(vals["neg"]), negmin=min(vals["neg"]), pos=min(vals["pos"]), mir=max(vals["mir"]))
    ok = all(b["pos"] > b["neg"] and b["mir"] < b["negmin"] for b in bounds.values())
    md.append("")
    for size, b in bounds.items():
        md.append(f"Size {size}: negatives {b['negmin']:+.3f} to {b['neg']:+.3f}; lowest positive {b['pos']:+.3f}; highest mirror {b['mir']:+.3f}.")
    md.append(f"\nControls: {'pass' if ok else 'FAIL'}.\n")
    if phase == "score" and ok:
        md += ["| Voynich | Pages | D | A_1 | A_2 | Z_1 | Z_2 | Cell |", "|---|---:|---:|---:|---:|---:|---:|---|"]; cells = []
        for k, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
            L = lines(repo / f"voynich_20261028/data/{f}.txt")
            for lg in "AB":
                pg = collections.OrderedDict()
                for l in L:
                    if l[0] == lg: pg.setdefault(l[1], []).extend(tuple(w) for w in l[2])
                D, A, Z, _ = dstat(list(pg.values()), rnd); b = bounds[lg]
                cell = ("genus-first" if D >= (b["neg"] + b["pos"]) / 2 else "genus-last" if D <= (b["negmin"] + b["mir"]) / 2
                        else "not a class code" if b["negmin"] <= D <= b["neg"] else "between")
                cells.append(cell)
                md.append(f"| {k} {lg} | {len(pg)} | {D:+.3f} | {A[0]:.3f} | {A[1]:.3f} | {Z[0]:.3f} | {Z[1]:.3f} | {cell} |")
        verdict = cells[0] if len(set(cells)) == 1 and cells[0] != "between" else "undecided"
        md.append(f"\nVerdict: {verdict}.")
    elif phase == "score":
        md.append("Verdict: control-failed; the Voynich was not scored.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
