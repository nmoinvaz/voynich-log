"""T1617: step or slope in the mid-line A-form share (ch/sh, o/qo, t/k). Rule in results/t1617/plan.md.

Usage: t1617_line_start.py DL STAGE CORPUS [OUT]
  STAGE  control | score ;  CORPUS  IT2a | ZL3b ;  OUT defaults to results/t1617 beside this script's repo root.
"""
import json
import multiprocessing
import random
import re
import sys
from pathlib import Path

PAIRS = ("ch/sh", "o/qo", "t/k")
SEED = 1617
NBOOT = 1000
DRAWS = 20
MINTOK = 100
BARS = {"step": 18, "slope": 18, "none": 15}
WANT = {"step": "step", "slope": "slope", "none": "flat"}
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)(P\w?)>\s*(.*)")


def label(pair, w):
    if not re.fullmatch(r"[a-z]+", w):
        return None
    if pair == "ch/sh":
        return "A" if w.startswith("ch") else "B" if w.startswith("sh") else None
    if pair == "o/qo":
        return "A" if w.startswith("o") else "B" if w.startswith("qo") else None
    t, k = "t" in w, "k" in w
    return "A" if t and not k else "B" if k and not t else None


def words(text):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text).replace(",", ".")
    return [x for x in re.split(r"[.\s]+", text) if x]


def load(dl, corpus):
    out = []
    for raw in open(Path(dl) / "ivtff" / f"{corpus}-n.txt", encoding="utf-8"):
        m = LOCUS.match(raw)
        if m:
            w = words(m[5])
            if len(w) >= 7:
                out.append(w)
    return out


def bins(n):
    """index (0-based) -> bin code 0 early, 1 middle, 2 late; positions are 1-based i."""
    b = {}
    for i in range(2, n):
        b[i - 1] = 0 if i in (2, 3) else 2 if i in (n - 2, n - 1) else 1
    return b


def counts(lines):
    """per line [A_e, B_e, A_m, B_m, A_l, B_l] from (labels) lists."""
    rows = []
    for lab in lines:
        c = [0] * 6
        for j, bn in bins(len(lab)).items():
            if lab[j]:
                c[2 * bn + (lab[j] == "B")] += 1
        rows.append(c)
    return rows


def shares(c):
    if min(c[0] + c[1], c[2] + c[3], c[4] + c[5]) == 0:
        return None
    return c[2] / (c[2] + c[3]) - c[0] / (c[0] + c[1]), c[4] / (c[4] + c[5]) - c[2] / (c[2] + c[3])


def classify(rows, rng):
    tot = [sum(col) for col in zip(*rows)]
    pt = shares(tot)
    cols = list(zip(*rows))
    n = len(rows)
    d1s, d2s, dropped = [], [], 0
    for _ in range(NBOOT):
        idx = rng.choices(range(n), k=n)
        c = [sum(map(col.__getitem__, idx)) for col in cols]
        s = shares(c)
        if s is None:
            dropped += 1
        else:
            d1s.append(s[0]); d2s.append(s[1])
    d1s.sort(); d2s.sort()
    ci1, ci2 = (d1s[25], d1s[-26]), (d2s[25], d2s[-26])
    ex1 = ci1[0] > 0 or ci1[1] < 0
    ex2 = ci2[0] > 0 or ci2[1] < 0
    d1, d2 = pt
    if ex1 and not ex2:
        cls = "step"
    elif ex2 and d1 != 0 and (d1 > 0) == (d2 > 0):
        cls = "slope"
    elif not ex1 and not ex2:
        cls = "flat"
    else:
        cls = "unclear"
    return {"class": cls, "d1": d1, "d2": d2, "ci1": ci1, "ci2": ci2, "dropped": dropped, "tot": tot}


def plant(lab, kind, s, rng):
    out = list(lab)
    n = len(out)
    if kind == "none":
        return out
    for j in range(1, n - 1):
        i = j + 1
        d = .06 if (kind == "step" and i >= 4) else .08 * (i - 2) / (n - 3) if kind == "slope" else 0
        if d and out[j] == "B" and rng.random() < d / (1 - s):
            out[j] = "A"
    return out


def control_job(args):
    dl, corpus, pair = args
    labs = [[label(pair, w) for w in ws] for ws in load(dl, corpus)]
    base = counts(labs)
    tot = [sum(c) for c in zip(*base)]
    s = (tot[0] + tot[2] + tot[4]) / sum(tot)
    res = {"pair": pair, "share": s, "kinds": {}}
    for kind in ("step", "slope", "none"):
        got = []
        for d in range(DRAWS):
            tag = f"{SEED}-{corpus}-{pair}-{kind}-{d}"
            r = random.Random(tag)
            cp = []
            for lab in labs:
                x = list(lab)
                r.shuffle(x)
                cp.append(plant(x, kind, s, r))
            got.append(classify(counts(cp), random.Random(tag + "-b")))
        hits = sum(g["class"] == WANT[kind] for g in got)
        res["kinds"][kind] = {
            "hits": hits, "bar": BARS[kind], "pass": hits >= BARS[kind],
            "classes": [g["class"] for g in got],
            "mean_d1": sum(g["d1"] for g in got) / DRAWS, "mean_d2": sum(g["d2"] for g in got) / DRAWS,
        }
    res["pass"] = all(v["pass"] for v in res["kinds"].values())
    return res


def score_job(args):
    dl, corpus, pair = args
    labs = [[label(pair, w) for w in ws] for ws in load(dl, corpus)]
    rows = counts(labs)
    r = classify(rows, random.Random(SEED))
    r["pair"] = pair
    r["lines"] = len(rows)
    t = r["tot"]
    r["abstain_small"] = min(t[0] + t[1], t[2] + t[3], t[4] + t[5]) < MINTOK
    return r


def f(x):
    return f"{x:+.4f}"


def main():
    dl, stage, corpus = sys.argv[1:4]
    root = Path(__file__).resolve().parent.parent
    out = Path(sys.argv[4]) if len(sys.argv) > 4 else root / "results" / "t1617"
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(dl, corpus, p) for p in PAIRS]
    with multiprocessing.Pool(3) as pool:
        if stage == "control":
            res = pool.map(control_job, jobs)
            (out / f"control_{corpus}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
            L = [f"# T1617 positive control, {corpus}", "",
                 f"{DRAWS} draws per kind; shuffled within lines; bars: step >= {BARS['step']}, slope >= {BARS['slope']}, none(flat) >= {BARS['none']}", "",
                 "| Pair | A share | Kind | Classed as wanted | Bar | Pass | Mean d1 | Mean d2 | Classes (counts) |", "|---|---:|---|---:|---:|---|---:|---:|---|"]
            for r in res:
                for k, v in r["kinds"].items():
                    cl = {c: v["classes"].count(c) for c in ("step", "slope", "flat", "unclear")}
                    L.append(f"| {r['pair']} | {r['share']:.4f} | {k} | {v['hits']}/{DRAWS} | {v['bar']} | {'yes' if v['pass'] else 'NO'} | {f(v['mean_d1'])} | {f(v['mean_d2'])} | {cl} |")
            L += ["", "Pairs passing all three: " + (", ".join(r["pair"] for r in res if r["pass"]) or "none")]
            (out / f"control_{corpus}.md").write_text("\n".join(L) + "\n")
        else:
            ctl = {r["pair"]: r["pass"] for r in json.loads((out / f"control_{corpus}.json").read_text())}
            ok = [j for j in jobs if ctl.get(j[2])]
            got = dict(zip([j[2] for j in ok], pool.map(score_job, ok)))
            res = []
            for p in PAIRS:
                if p not in got:
                    res.append({"pair": p, "class": "undecided (control failed)"})
                else:
                    r = got[p]
                    if r["abstain_small"]:
                        r["class"] = "undecided (small bin)"
                    res.append(r)
            (out / f"score_{corpus}.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
            n = {c: sum(r["class"] == c for r in res) for c in ("step", "slope")}
            und = any(r["class"].startswith("undecided") for r in res)
            if all(r["class"] == "undecided (control failed)" for r in res):
                verdict = "control-failed"
            elif n["step"] >= 2:
                verdict = "supported"
            elif n["slope"] >= 2:
                verdict = "refuted"
            else:
                verdict = "undecided" if und else "mixed"
            L = [f"# T1617 scored values, {corpus}" + (" (exploratory)" if corpus != "IT2a" else " (deciding)"), "",
                 "| Pair | Lines | A+B early | A+B mid | A+B late | Share early | Share mid | Share late | d1 | d1 95% | d2 | d2 95% | Class |",
                 "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---|---|"]
            for r in res:
                if "tot" not in r:
                    L.append(f"| {r['pair']} | | | | | | | | | | | | {r['class']} |")
                    continue
                t = r["tot"]
                sh = [t[2 * i] / (t[2 * i] + t[2 * i + 1]) for i in range(3)]
                L.append(f"| {r['pair']} | {r['lines']} | {t[0]+t[1]} | {t[2]+t[3]} | {t[4]+t[5]} | {sh[0]:.4f} | {sh[1]:.4f} | {sh[2]:.4f} | {f(r['d1'])} | "
                         f"[{f(r['ci1'][0])}, {f(r['ci1'][1])}] | {f(r['d2'])} | [{f(r['ci2'][0])}, {f(r['ci2'][1])}] | {r['class']} |")
            L += ["", f"Pairs step: {n['step']}, slope: {n['slope']}. Verdict ({corpus}): {verdict}"]
            (out / f"score_{corpus}.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
