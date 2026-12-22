"""T582: do B's paragraphs change vocabulary like new chapters do? Plan: results/t582/plan.md.
Usage: t582_vocab.py REPO BIBLES WORK DL OUTDIR (count|check|run|final)
count: eligible pair counts. check: seed-0 pairs of both arms. run: arms a and b, 20 seeds, 4 processes.
final: controls, Voynich B and A, section split, verdict."""
import json, multiprocessing, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import t575_topic as T5  # noqa: E402
import t459_hands as H  # noqa: E402
from t453_disk import test  # noqa: E402

W, DRAWS = 40, 2000
ARMS = {"a": T5.stream_a, "b": T5.stream_b}


def toks(lines):
    return [w for ln in lines for w in ln]


def jac(x, y):
    a, b = set(x), set(y)
    return len(a & b) / len(a | b)


def pairs(T):
    """[(page, "across"/"within", 1 - Jaccard of word types)]. Windows of W tokens one line apart:
    across = last W tokens of the previous paragraph (line 0 left out) vs the first W tokens after
    this paragraph's line 0; within = the W tokens before line a+1 vs the W tokens after it, line 0
    left out. Paragraphs of 3 or more lines only."""
    out = []
    def add(pg, kind, left, right):
        if len(left) >= W and len(right) >= W:
            out.append((pg, kind, 1 - jac(left[-W:], right[:W])))
    for pg, paras in enumerate(T):
        for i, p in enumerate(paras):
            if len(p) < 3: continue
            if i and len(paras[i - 1]) >= 3:
                add(pg, "across", toks(paras[i - 1][1:]), toks(p[1:]))
            for a in range(1, len(p) - 2):
                add(pg, "within", toks(p[1:a + 1]), toks(p[a + 2:]))
    return out


def score(R):
    r = test(R, lambda g: g == "across", draws=DRAWS)
    return {"across": r["marked"], "within": r["starts"] - r["marked"], "d_across": r["m"], "d_within": r["o"],
            "drop": r["diff"], "p": r["p"]}


def job(x):
    arm, s = x
    st, info = ARMS[arm](CTX, s)
    r = score(pairs(T5.layout(CTX, st))); r.update(info); r["seed"] = s; r["arm"] = arm
    return r


def row(label, r):
    return (f"| {label} | {r['across']} | {r['within']} | {1 - r['d_across']:.4f} | {1 - r['d_within']:.4f} "
            f"| {r['drop']:+.4f} | {r['p']:.4f} |")


HEAD = ["| Text | Across pairs | Within pairs | Jaccard across | Jaccard within | Drop (within - across) | p |",
        "|---|---:|---:|---:|---:|---:|---:|"]
SECT = {"H": "herbal", "S": "stars", "B": "biological", "T": "text", "C": "other (C)"}


def by_section(T, L, info):
    names = T5.pagenames(L); assert len(names) == len(T)
    sec = {i: info[p]["section"] for i, p in enumerate(names)}
    R = pairs(T); out = {}
    for k in "HBSTC":
        sub = [r for r in R if sec[r[0]] == k]; npg = sum(1 for x in sec.values() if x == k)
        if npg and any(r[1] == "across" for r in sub) and any(r[1] == "within" for r in sub):
            out[k] = dict(score(sub), pages=npg)
        elif npg: out[k] = {"pages": npg, "across": sum(r[1] == "across" for r in sub), "within": sum(r[1] == "within" for r in sub)}
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); out, mode = Path(sys.argv[5]), sys.argv[6]
    T5.XML = Path(sys.argv[2]) / "Latin.xml"
    H.page_info.__defaults__ = (Path(sys.argv[4]) / "ivtff/ZL3b-n.txt",)
    CTX = T5.Ctx(); c = CTX
    if mode == "count":
        for L in "AB":
            T = SC.structure(L); R = pairs(T)
            print("Voynich", L, "pages", len(T), "paras", sum(map(len, T)), "across", sum(r[1] == "across" for r in R), "within", sum(r[1] == "within" for r in R))
        for arm in ARMS:
            R = pairs(T5.layout(c, ARMS[arm](c, 0)[0])); print(arm, "seed0 across", sum(r[1] == "across" for r in R), "within", sum(r[1] == "within" for r in R))
    elif mode == "check":
        print("parse ok:", c.parse_ok)
        for arm in ARMS: print(arm, job((arm, 0)))
    elif mode == "run":
        with multiprocessing.Pool(4) as pool:
            res = {a: pool.map(job, [(a, s) for s in range(T5.SEEDS)]) for a in ARMS}
        json.dump({"arms": res, "parse_ok": c.parse_ok}, open(out / "arms.json", "w"), indent=1)
        for a, rs in res.items(): print(a, T5.summ([{"diff": r["drop"], "p": r["p"]} for r in rs]))
    else:
        d = json.load(open(out / "arms.json")); R = d["arms"]
        sm = {a: T5.summ([{"diff": r["drop"], "p": r["p"]} for r in R[a]]) for a in R}
        ca = sm["a"]["n_p05"] <= 2; cb = sm["b"]["n_p05"] >= 10
        lines = ["## T582: vocabulary change at paragraph starts, Latin in B's layout", "",
                 f"Parse: {len(c.C)} chapters; first 60,000 words equal vx.bible: {d['parse_ok']}.", "",
                 f"### Drop distributions ({T5.SEEDS} seeds; drop = Jaccard within minus Jaccard across, windows of {W} tokens)", "",
                 "| Arm | Mean | P5 | Median | P95 | Min | Max | p < .05 | p < .01 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        names = {"a": "(a) running text", "b": "(b) new chapter per paragraph"}
        for a in R:
            s = sm[a]; lines.append(f"| {names[a]} | {s['mean']:+.4f} | {s['p5']:+.4f} | {s['p50']:+.4f} | {s['p95']:+.4f} | {s['min']:+.4f} | {s['max']:+.4f} | {s['n_p05']}/20 | {s['n_p01']}/20 |")
        lines += ["", f"Control (a) clean (p < .05 on at most 2 of 20): {ca} ({sm['a']['n_p05']}/20 with p < .05)",
                  f"Control (b) shows a drop (p < .05 on at least 10 of 20): {cb} ({sm['b']['n_p05']}/20)", ""]
        res = {"sm": sm, "ctrl_a": ca, "ctrl_b": cb}
        if ca and cb:
            info = H.page_info(); V = {}
            lines += ["### Voynich (ZL)", ""] + HEAD
            for L in "BA":
                T = SC.structure(L); V[L] = score(pairs(T)); lines.append(row(f"Voynich {L}", V[L]))
            res["voynich"] = V; e = V["B"]["drop"]
            ta, tb = (sm["a"]["p5"], sm["a"]["p95"]), (sm["b"]["p5"], sm["b"]["p95"])
            ina, inb = ta[0] <= e <= ta[1], tb[0] <= e <= tb[1]
            if inb and not ina: verdict = "topic-like"
            elif ina and not inb: verdict = "running-like"
            else: verdict = "undecided"
            lines += ["", f"Voynich B drop {e:+.4f}; chapter arm P5-P95 [{tb[0]:+.4f}, {tb[1]:+.4f}] (inside: {inb}); running arm P5-P95 [{ta[0]:+.4f}, {ta[1]:+.4f}] (inside: {ina}).",
                      f"Verdict: **{verdict}**", "", "### By section (descriptive)", ""] + ["| Layout | Section | Pages | Across pairs | Within pairs | Drop | p |", "|---|---|---:|---:|---:|---:|---:|"]
            res["verdict"] = verdict; res["sections"] = {}
            for L in "BA":
                S_ = by_section(SC.structure(L), L, info); res["sections"][L] = S_
                for k, r in S_.items():
                    lines.append(f"| {L} | {SECT[k]} ({k}) | {r['pages']} | {r['across']} | {r['within']} | " + (f"{r['drop']:+.4f} | {r['p']:.4f} |" if "drop" in r else "n/a | n/a |"))
        else:
            lines.append("Verdict: **control-failed** (Voynich not scored)"); res["verdict"] = "control-failed"
        (out / "t582.md").write_text("\n".join(lines) + "\n"); json.dump(res, open(out / "t582.json", "w"), indent=1, default=str)
        print("\n".join(lines))
