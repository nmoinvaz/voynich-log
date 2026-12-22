"""T615: split share under random pages (p) and words drawn from the whole section (w). Plan: results/t615/plan.md.
Usage: python3 -I -B -u t615_local_vocab.py REPO BIBLES WORK DL OUTDIR controls|verdict"""
import json, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t459_hands  # noqa: E402

t459_hands.page_info.__defaults__ = (Path(sys.argv[1]).resolve() / "voynich_20261028/data/ZL3b-n.txt",)
import t592_split_size as S  # noqa: E402
import t588_section_habits as H  # noqa: E402
import data_graphs as dg  # noqa: E402

RES = HERE.parent / "results"
SIZES, DRAWS = (1000, 2000, 4000, 8000), 200
med = statistics.median


def draw_both(pages):
    """200 draws: (p) random pages by T592's curve, (w) the same realized word count taken from anywhere in the section."""
    flat = [w for p in pages for w in p]
    rp, rw = random.Random(615), random.Random("615 w")
    out = {"p": [], "w": []}
    for _ in range(DRAWS):
        order = list(range(len(pages)))
        rp.shuffle(order)
        c = S.curve(pages, order)
        w = {}
        for n in SIZES:
            pos = sorted(rw.sample(range(len(flat)), c[str(n)]["words"]))
            w[str(n)] = S.point([flat[i] for i in pos])
        out["p"].append(c)
        out["w"].append(w)
    return out


def summ(draws, mode, n):
    v = [d[str(n)]["split"] for d in draws[mode]]
    return {"median": med(v), "low": min(v), "high": max(v), "words": med(d[str(n)]["words"] for d in draws[mode])}


def table(draws): return {m: {str(n): summ(draws, m, n) for n in SIZES} for m in "pw"}


def planted(pages, L):
    rnd = random.Random(f"615 planted {L}")
    return [[rnd.choice(p) for _ in p] for p in pages]


def flat_shuffle(pages, L):
    rnd = random.Random(f"615 flat {L}")
    ws = [w for p in pages for w in p]
    rnd.shuffle(ws)
    out, i = [], 0
    for p in pages: out.append(ws[i:i + len(p)]); i += len(p)
    return out


def texts():
    V = H.V
    vo = {L: S.pagewords(V.U.V[L]) for L in "AB"}
    mo = {L: S.pagewords(H.rebuild(RES / "t595" / f"{L}_seed980")) for L in "AB"}
    for L in "AB": assert len(mo[L]) == len(vo[L]), L
    return vo, mo


def rel(a, b): return (a - b) / b


if __name__ == "__main__":
    out = Path(sys.argv[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    stage = sys.argv[6]
    H.R.setup(out)
    vo, mo = texts()
    if stage == "controls":
        ref, rec, md, ok = S.load("t592/t592.json"), S.load("t595/t595.json")["runs"], ["## T615 controls", ""], True
        c1 = {}
        for L in "AB":
            r = S.curves(vo[L])
            old = ref["texts"][f"Voynich {L}"]
            c1[f"Voynich {L}"] = S.same(r, old) and all(abs(r["page"][k]["split"] - old["page"][k]["split"]) < 1e-12 for k in old["page"])
            whole = S.point([w for p in mo[L] for w in p])["split"]
            c1[f"T595 {L} 980 whole"] = abs(whole - rec[f"{L}_seed980"]["split"]) < 1e-12
        ok &= all(c1.values())
        md += [f"1. T592's (p) values reproduced (Voynich, Random(592), 20 draws, 5 sizes) and T595's whole-section split share: "
               f"{'pass' if all(c1.values()) else 'FAIL'} ({c1}).", ""]
        res = {"c1": c1, "planted": {}, "flat": {}}
        rows = ["| Text | Mode | 1,000 | 4,000 | 8,000 |", "|---|---|---:|---:|---:|"]
        for key, make, test in (("planted", planted, "below"), ("flat", flat_shuffle, "within")):
            for L in "AB":
                d = draw_both({"planted": planted, "flat": flat_shuffle}[key](mo[L], L))
                t = res[key][L] = table(d)
                d4 = rel(t["w"]["4000"]["median"], t["p"]["4000"]["median"])
                t["w_vs_p_4000"] = d4
                t["pass"] = d4 < -.10 if test == "below" else abs(d4) <= .10
                ok &= t["pass"]
                for m in "pw":
                    rows.append(f"| {key} T595 {L} 980 | ({m}) | " + " | ".join(f"{t[m][str(n)]['median']:.1%}" for n in (1000, 4000, 8000)) + " |")
        for key, text in (("planted", "2. Planted page-local vocabulary: (w) more than 10% below (p) at 4,000 words in both sections"),
                          ("flat", "3. Words shuffled across the section: (p) and (w) within 10% at 4,000 words in both sections")):
            md.append(f"{text}: {'pass' if all(res[key][L]['pass'] for L in 'AB') else 'FAIL'} "
                      f"(A {res[key]['A']['w_vs_p_4000']:+.1%}, B {res[key]['B']['w_vs_p_4000']:+.1%}).")
        md += ["", *rows, "", f"Controls: {'all pass' if ok else 'FAILED, the Voynich is not scored'}."]
        (out / "controls.md").write_text("\n".join(md) + "\n")
        (out / "controls.json").write_text(json.dumps({"ok": ok, **res}, indent=1) + "\n")
        print("\n".join(md))
        sys.exit(0 if ok else "control-failed")

    if stage == "explore":
        """Exploratory, after the planted control failed. The Voynich is not scored."""
        import math
        from collections import Counter
        def strong(pages, L, k=30):
            """Each page draws k types from the model section's types (by global count) and writes its words only from those."""
            rnd = random.Random(f"615 strong {L}")
            c = Counter(w for p in pages for w in p)
            types, wts = list(c), [c[t] for t in c]
            return [[rnd.choices(sub, [c[t] for t in sub])[0] for _ in p] if p else []
                    for p in pages for sub in [rnd.choices(types, wts, k=k)]]
        res, rows = {}, ["| Text | Mode | Common types at 4,000 | One-offs | Split one-offs | Split share 1,000 | 4,000 | 8,000 |", "|---|---|---:|---:|---:|---:|---:|---:|"]
        for key, make in (("model", lambda p, L: p), ("planted", planted), ("flat", flat_shuffle), ("strong plant k30", strong)):
            for L in "AB":
                d = draw_both(make(mo[L], L))
                t = res[f"{key} {L}"] = table(d)
                for m in "pw":
                    pts = [x[str(4000)] for x in d[m]]
                    rows.append(f"| {key} T595 {L} 980 | ({m}) | {med(x['common'] for x in pts):.0f} | {med(x['oneoff'] for x in pts):.0f} | "
                                f"{med(x['splits'] for x in pts):.0f} | " + " | ".join(f"{t[m][str(n)]['median']:.1%}" for n in (1000, 4000, 8000)) + " |")
                res[f"{key} {L}"]["w_vs_p_4000"] = rel(t["w"]["4000"]["median"], t["p"]["4000"]["median"])
        md = ["## T615 exploratory (chosen after the planted control failed; the Voynich is not scored)", "", *rows, "",
              *(f"- {k}: (w) against (p) at 4,000 words {v['w_vs_p_4000']:+.1%}" for k, v in res.items())]
        (out / "explore.md").write_text("\n".join(md) + "\n")
        (out / "explore.json").write_text(json.dumps(res, indent=1) + "\n")
        print("\n".join(md))
