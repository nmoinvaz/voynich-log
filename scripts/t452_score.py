"""T452 scoring: reads the cached measures of t452_mix.py and applies the rule fixed in results/t452/plan.md.
Usage: t452_score.py REPO BIBLES WORK DL OUTDIR [SEED ...]   (first SEED is primary; others are robustness runs)"""
import itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402
import t452_mix as M  # noqa: E402

FLOOR = dict(SC.FLOOR); FLOOR["drift"] = .05
KEYS = T448.KEYS
LABEL = SC.LABEL


def val(r, k): return r[k][0] if k == "drift" else r[k]


def load(out, seed):
    base = json.loads((out / "cache_452_Base.json").read_text())
    d = {"Voynich": base["Voynich"], "Voynich_bg": base["Voynich_bg"]}
    d["Latin"] = base["Bible"]; d["Pliny"] = base["Pliny"]; d["Timm"] = base["Timm"]
    for v in M.VERN:
        c = json.loads((out / f"cache_{seed}_{v}.json").read_text())
        for k, x in c.items(): d[k] = x
    return d


def targets(V):
    rows = []
    for k in KEYS:
        a, b = val(V["A"], k), val(V["B"], k); w = max(.25 * abs(a), FLOOR[k]); rows.append((k, a, b, b - a, abs(b - a) / w))
    rows.sort(key=lambda r: -r[4]); return rows


def pair_score(X, Y, top):
    hit = []
    for k, _, _, d, _ in top:
        diff = val(Y["B"], k) - val(X["A"], k)
        if diff * d > 0 and abs(diff) >= FLOOR[k]: hit.append(k)
    return hit


def run(out, seed):
    D = load(out, seed); V = D["Voynich"]; rows = targets(V); top = rows[:6]
    vj = M.jsd(D["Voynich_bg"]["A"], D["Voynich_bg"]["B"])
    names = ["Latin"] + [f"{v}_{f:g}" for v in M.VERN for f in M.FGRID if f > 0]
    def jd(x, y): return M.jsd(D[x]["bg"]["A"], D[y]["bg"]["B"])
    pairs = []
    for v in M.VERN:
        fs = [0.0] + [f for f in M.FGRID if f > 0]
        tx = lambda f: "Latin" if f == 0 else f"{v}_{f:g}"
        for f1, f2 in itertools.permutations(fs, 2): pairs.append((tx(f1), tx(f2)))
    for f in M.FGRID[1:]:
        pairs += [(f"Italian_{f:g}", f"German_{f:g}"), (f"German_{f:g}", f"Italian_{f:g}")]
    sc = [(x, y, pair_score(D[x], D[y], top), jd(x, y)) for x, y in pairs]
    base = [("Latin", "Pliny"), ("Pliny", "Latin")]
    bs = [(x, y, pair_score(D[x], D[y], top), jd(x, y)) for x, y in base]
    best_base = max(len(h) for _, _, h, _ in bs)
    timm = (("Timm", "Timm", pair_score(D["Timm"], D["Timm"], top), jd("Timm", "Timm")))
    same = [(x, x, pair_score(D[x], D[x], top), jd(x, x)) for x in names]
    best_mix = max(len(h) for _, _, h, _ in sc)
    n4 = sum(len(h) >= 4 for _, _, h, _ in sc)
    if best_mix >= 4 and best_mix > best_base: verdict = "favored"
    elif best_mix <= best_base: verdict = "refuted"
    else: verdict = "undecided"
    jb = [len(h) for _, _, h, j in sc if abs(j - vj) <= .25 * vj]
    first = len(bs[0][2]) if bs[0][0] == "Latin" else len(bs[1][2])
    specific = best_mix > len(timm[2]) and best_mix > max(len(h) for _, _, h, _ in same)
    return dict(D=D, rows=rows, top=top, vj=vj, sc=sc, bs=bs, timm=timm, same=same, best_base=best_base, best_mix=best_mix, jsd_band_best=max(jb) if jb else None, jsd_band_n=len(jb), bible_in_A=first,
                n4=n4, verdict=verdict, specific=specific)


def fmtv(k, v):
    if k == "drift": return f"{v:+.2f}"
    return T448.fmt(k, v) if k in T448.EXTRA else SC.fmt(k, v)


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); seeds = [int(x) for x in sys.argv[6:]] or [452]
    R = {s: run(out, s) for s in seeds}; P = R[seeds[0]]; D = P["D"]
    L = ["## T452: mixed Latin and vernacular against the Voynich A-B split", ""]
    L += ["### Voynich A-B trait differences (B - A), ranked by |diff| / band", "",
          "| Rank | Trait | A | B | B - A | |diff|/band | Target |", "|---:|---|---:|---:|---:|---:|---|"]
    topk = [r[0] for r in P["top"]]
    for i, (k, a, b, d, s) in enumerate(P["rows"], 1):
        L.append(f"| {i} | {LABEL[k]} | {fmtv(k, a)} | {fmtv(k, b)} | {d:+.3f} | {s:.2f} | {'yes' if k in topk else ''} |")
    L += ["", f"Glyph-bigram JSD between Voynich A and B: {P['vj']:.4f} bits", ""]
    L += ["### Pair scores (seed %d): directions of the 6 target traits reproduced" % seeds[0], "",
          "| A layout | B layout | Score | Reproduced | JSD A-B (bits) |", "|---|---|---:|---|---:|"]
    for x, y, h, j in sorted(P["bs"], key=lambda r: -len(r[2])): L.append(f"| {x} (baseline) | {y} | {len(h)} | {', '.join(h) or '-'} | {j:.4f} |")
    x, y, h, j = P["timm"]; L.append(f"| Timm (A-vs-B of one text) | Timm | {len(h)} | {', '.join(h) or '-'} | {j:.4f} |")
    for x, y, h, j in sorted(P["same"], key=lambda r: -len(r[2])): L.append(f"| {x} (same text) | {y} | {len(h)} | {', '.join(h) or '-'} | {j:.4f} |")
    for x, y, h, j in sorted(P["sc"], key=lambda r: (-len(r[2]), r[0], r[1])): L.append(f"| {x} | {y} | {len(h)} | {', '.join(h) or '-'} | {j:.4f} |")
    L += ["", "### Verdict", "", "| Quantity | Value |", "|---|---:|", f"| Best Bible-vs-Pliny score (better order) | {P['best_base']} |",
          f"| Best mix-pair score of 48 | {P['best_mix']} |", f"| Mix pairs scoring >= 4 | {P['n4']} |",
          f"| Timm A-vs-B score | {len(P['timm'][2])} |", f"| Best same-text score | {max(len(h) for _, _, h, _ in P['same'])} |",
          f"| Baseline with Bible in A, Pliny in B only (not the fixed rule) | {P['bible_in_A']} |",
          f"| Exploratory: mix pairs with JSD within 25% of the Voynich's (n) / best score among them | {P['jsd_band_n']} / {P['jsd_band_best']} |"]
    for s in seeds[1:]: L.append(f"| Seed {s}: best mix / pairs >= 4 / verdict | {R[s]['best_mix']} / {R[s]['n4']} / {R[s]['verdict']} |")
    L += ["", f"Verdict: {P['verdict']}", f"Specific to mixing (beats Timm A-vs-B and every same-text pair): {P['specific']}"]
    L += ["", "### Traits per text and layout (primary seed)", "", "| Trait | " + " | ".join(f"{n} {l}" for n in P["D"] if n not in ("Voynich", "Voynich_bg") for l in "AB") + " |",
          "|---|" + "---:|" * (2 * (len(P["D"]) - 2))]
    names = [n for n in P["D"] if n not in ("Voynich", "Voynich_bg")]
    for k in KEYS:
        L.append(f"| {LABEL[k]} (Voynich {fmtv(k, val(D['Voynich']['A'], k))} / {fmtv(k, val(D['Voynich']['B'], k))}) | " +
                 " | ".join(fmtv(k, val(D[n][l], k)) for n in names for l in "AB") + " |")
    L.append("| Tokens poured | " + " | ".join(str(D[n]["n"][l]) for n in names for l in "AB") + " |")
    (out / "t452.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
    json.dump({s: {k: v for k, v in R[s].items() if k != "D"} for s in seeds}, open(out / "t452_scores.json", "w"), indent=1, default=str)
