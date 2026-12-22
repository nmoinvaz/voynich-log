"""T556: paragraph-start sign changes at the size both layouts can see (4 signs), with a register
control. See results/t556/plan.md.
Usage: t556_swaps4.py REPO BIBLES WORK DL OUTDIR (A|B|final)
A and B run the Latin controls for one layout; final reads both and scores the Voynich if they pass."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t492_swaps as S  # noqa: E402
from t448_abbreviated_latin import norm  # noqa: E402
from t453_disk import latin_layout, test  # noqa: E402
from t459_hands import jsd  # noqa: E402
from collections import Counter  # noqa: E402

SEED, SEEDS, K, NR = 556, 20, 4, 15


def reg_rows(T):
    """[(page, "final"/"second"/"ref", JSD)]: last NR glyphs of line i vs first NR of line i+1"""
    out = []
    def add(pg, kind, a, b):
        ga, gb = [g for w in a for g in w], [g for w in b for g in w]
        if len(ga) >= NR and len(gb) >= NR:
            out.append((pg, kind, jsd(Counter(ga[-NR:]), Counter(gb[:NR]))))
    for pg, paras in enumerate(T):
        for p in paras:
            n = len(p)
            if n >= 3: add(pg, "final", p[n - 2], p[n - 1])
            if n >= 4: add(pg, "second", p[1], p[2])
            if n >= 5:
                for i in range(2, n - 2): add(pg, "ref", p[i], p[i + 1])
    return out


def reg_score(T):
    R = reg_rows(T); out = {}
    for kind in ("final", "second"):
        sub = [r for r in R if r[1] in (kind, "ref")]
        r = test(sub, lambda g: g == kind)
        out[kind] = {"n": r["marked"], "ref": r["starts"] - r["marked"], "m": r["m"], "o": r["o"], "diff": r["diff"], "p": r["p"]}
    return out


def plant(T, where, seed):
    """4 signs (2 exchanges, new pick per paragraph) change on one line of each paragraph only"""
    rnd = random.Random(seed); out = []
    for pg in T:
        new = []
        for para in pg:
            idx = len(para) - 1 if where == "final" else 1
            pick = rnd.sample(S.SIGNS, K); tab = {c: c for c in S.SIGNS}
            for a, b in (pick[0:2], pick[2:4]): tab[a], tab[b] = b, a
            new.append([[tuple(tab[c] for c in w) for w in ln] if i == idx and len(para) >= 3 else ln
                        for i, ln in enumerate(para)])
        out.append(new)
    return out


def allscores(T):
    return {"across": S.score(T), "reg": reg_score(T)}


def share(rs, f):
    return sum(f(r) < .01 for r in rs) / len(rs)


def rrow(label, r):
    return " | ".join([f"| {label}"] + [f"{r['reg'][k]['n']}/{r['reg'][k]['ref']} | {r['reg'][k]['diff']:+.4f} | {r['reg'][k]['p']:.4f}" for k in ("final", "second")]) + " |"


def arow(label, r):
    return S.row(label, r["across"])


def controls(L, repo, latin, out):
    P = S.regroup(latin_layout(repo, L, latin)); res = {}
    A = [S.HEAD[0], S.HEAD[1]]; Rg = ["| Text | Final pairs/ref | Final effect | Final p | Second pairs/ref | Second effect | Second p |", "|---|---:|---:|---:|---:|---:|---:|"]
    lines = [f"### Layout {L}", "", "Across measure (T492's, window 30)", ""] + A
    tabs = []
    for label, T in [("no swap", S.encipher(P, 0, True, SEED)), ("4 signs (2 exchanges)", S.encipher(P, K, True, SEED))]:
        r = allscores(T); res[label] = r; lines.append(arow(f"Latin {L}, {label}", r)); tabs.append(rrow(f"Latin {L}, {label}", r))
        S.save(T, out / f"control_{L}_{'swap0' if 'no' in label else 'swap4'}.lines.jsonl")
    for where in ("final", "second"):
        T = plant(P, where, SEED); r = allscores(T); res[f"planted {where}"] = r
        lines.append(arow(f"Latin {L}, planted {where}-line register", r)); tabs.append(rrow(f"Latin {L}, planted {where}-line register", r))
        S.save(T, out / f"control_{L}_plant_{where}.lines.jsonl")
    lines += ["", "Register comparisons (window 15)", ""] + Rg + tabs
    pw = {}
    for name, mk in [("4 signs", lambda s: S.encipher(P, K, True, SEED + s)), ("planted final", lambda s: plant(P, "final", SEED + s)),
                     ("planted second", lambda s: plant(P, "second", SEED + s))]:
        R = [allscores(mk(s)) for s in range(SEEDS)]
        pw[name] = {"across": share(R, lambda x: x["across"]["p"]), "final": share(R, lambda x: x["reg"]["final"]["p"]),
                    "second": share(R, lambda x: x["reg"]["second"]["p"]), "mean_diff": sum(x["across"]["diff"] for x in R) / SEEDS,
                    "across_p": [x["across"]["p"] for x in R]}
        print(L, name, "power done", file=sys.stderr, flush=True)
    lines += ["", f"Power over {SEEDS} seeds (share with p < .01)", "", "| Text | Across mean effect | Across | Final register | Second register |", "|---|---:|---:|---:|---:|"]
    lines += [f"| Latin {L}, {k} | {v['mean_diff']:+.4f} | {v['across']:.0%} | {v['final']:.0%} | {v['second']:.0%} |" for k, v in pw.items()]
    c = {"nosplit_p": res["no swap"]["across"]["p"], "swap_p": res["4 signs (2 exchanges)"]["across"]["p"], "swap_power": pw["4 signs"]["across"],
         "reg_nosplit_ok": all(res["no swap"]["reg"][k]["p"] > .05 for k in ("final", "second")),
         "reg_final_power": pw["planted final"]["final"], "reg_second_power": pw["planted second"]["second"]}
    c["across_ok"] = c["nosplit_p"] > .05 and c["swap_p"] < .01 and c["swap_power"] >= .9
    return {"res": res, "power": pw, "gate": c}, lines


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, out, mode = Path(sys.argv[1]), Path(sys.argv[5]), sys.argv[6]
    if mode in ("A", "B"):
        latin = [tuple(w) for w in (norm(x).translate(S.MERGE) for x in vx.bible("Latin")[:60000]) if w]
        d, lines = controls(mode, repo, latin, out)
        (out / f"controls_{mode}.md").write_text("\n".join(lines) + "\n"); json.dump(d, open(out / f"controls_{mode}.json", "w"), indent=1)
        print("\n".join(lines)); print(d["gate"])
    else:
        C = {L: json.load(open(out / f"controls_{L}.json")) for L in "AB"}
        g = {L: C[L]["gate"] for L in "AB"}
        ok = all(g[L]["across_ok"] for L in "AB")
        lines = ["## T556: 4 changed signs at paragraph starts, with register control", "",
                 *(Path(out / f"controls_{L}.md").read_text() for L in "AB"), "",
                 f"Across control passes (no swap p > .05, 4 signs p < .01 at seed 556, power >= 90%, both layouts): {ok}"]
        for L in "AB":
            lines.append(f"- {L}: no swap p {g[L]['nosplit_p']:.4f}, 4-sign p {g[L]['swap_p']:.4f}, power {g[L]['swap_power']:.0%}; register no-swap clean {g[L]['reg_nosplit_ok']}; "
                         f"planted-register power final {g[L]['reg_final_power']:.0%}, second {g[L]['reg_second_power']:.0%}")
        res = {"gate": g}
        if ok:
            V = {L: SC.structure(L) for L in "AB"}
            lines += ["", "### Voynich (ZL)", "", "Across measure", ""] + S.HEAD
            reg = {}
            for L in "AB":
                r = allscores(V[L]); res[L] = r; reg[L] = r; lines.append(arow(f"Voynich {L}", r))
            lines += ["", "Register comparisons (window 15)", "", "| Text | Final pairs/ref | Final effect | Final p | Second pairs/ref | Second effect | Second p |", "|---|---:|---:|---:|---:|---:|---:|"]
            lines += [rrow(f"Voynich {L}", reg[L]) for L in "AB"]
            ps = [reg[L]["across"]["p"] for L in "AB"]
            regp = [reg[L]["reg"][k]["p"] for L in "AB" for k in ("final", "second")]
            readable = all(g[L]["reg_nosplit_ok"] and g[L]["reg_final_power"] >= .8 and g[L]["reg_second_power"] >= .8 for L in "AB")
            if all(p < .01 for p in ps):
                verdict = "favored" if all(p > .05 for p in regp) and readable else "undecided"
                why = ("register comparisons all p > .05" if verdict == "favored" else
                       "across p < .01 but a register comparison p <= .05" if not all(p > .05 for p in regp) else
                       "across p < .01 but the register comparison cannot detect a planted register in some layout")
            elif all(p > .2 for p in ps): verdict, why = "refuted", "across p > .2 in both"
            else: verdict, why = "undecided", "across between"
            lines += ["", f"Verdict: **{verdict}** ({why})"]
        else:
            lines += ["", "Verdict: **control-failed** (Voynich not scored)"]
        (out / "t556.md").write_text("\n".join(lines) + "\n"); json.dump(res, open(out / "t556.json", "w"), indent=1); print("\n".join(lines))
