"""T628: share of split one-offs with a part that is common in the sample but rare across the section.
Plan: results/t628/plan.md.
Usage: python3 -I -B -u t628_local_parts.py REPO BIBLES WORK DL OUTDIR controls|verdict"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t615_local_vocab as T  # noqa: E402
import t592_split_size as S  # noqa: E402
import t588_section_habits as H  # noqa: E402
import data_graphs as dg  # noqa: E402

SIZE, DRAWS = 4000, 200
med = statistics.median


def orders(n):
    rnd = random.Random(628)
    out = []
    for _ in range(DRAWS):
        o = list(range(n))
        rnd.shuffle(o)
        out.append(o)
    return out


def take(pages, order):
    ws = []
    for i in order:
        ws += pages[i]
        if len(ws) >= SIZE: break
    return ws


def analyse(ws, sec, nsec):
    """Split one-offs of the sample, and those with a local part (any cut, either side)."""
    c = Counter(ws)
    common = {w for w, n in c.items() if n >= 5}
    hap = [w for w, n in c.items() if n == 1]
    f = len(ws) / nsec
    local = lambda p: sec[p] * f < 5
    splits = anyl = bothl = 0
    for w in hap:
        cuts = [i for i in range(1, len(w)) if w[:i] in common and w[i:] in common]
        if not cuts: continue
        splits += 1
        anyl += any(local(w[:i]) or local(w[i:]) for i in cuts)
        bothl += any(local(w[:i]) and local(w[i:]) for i in cuts)
    return {"words": len(ws), "oneoff": len(hap), "splits": splits, "local": anyl, "both": bothl}


def run(pages):
    sec = Counter(w for p in pages for w in p)
    nsec = sum(sec.values())
    rows, bad = [], 0
    for o in orders(len(pages)):
        ws = take(pages, o)
        r = analyse(ws, sec, nsec)
        pt = S.point(ws)
        bad += not (pt["splits"] == r["splits"] and pt["oneoff"] == r["oneoff"] and pt["words"] == r["words"])
        rows.append(r)
    ok = [r for r in rows if r["splits"]]
    sh = [r["local"] / r["splits"] for r in ok]
    sh2 = [r["both"] / r["splits"] for r in ok]
    return {"share": med(sh), "low": min(sh), "high": max(sh), "share_both": med(sh2), "empty_draws": len(rows) - len(ok),
            "count_mismatch": bad, "section_words": nsec, "words": med(r["words"] for r in rows),
            "splits": med(r["splits"] for r in rows), "local": med(r["local"] for r in rows),
            "oneoff": med(r["oneoff"] for r in rows)}


def graph(res, out):
    svg = dg.Svg(1000)
    dg.caption(svg, 16, 24, "Split one-offs with a part that is common here but rare across the section",
               "4,000-word samples of whole pages, 200 draws; bars are the median share, ticks the lowest and highest draw.")
    names = ("Voynich", "T595 model", "planted page-local (control)", "words shuffled (control)")
    cols = (dg.SERIES[0], dg.SERIES[1], dg.SERIES[2], dg.SERIES[9])
    keys = ("voynich", "model", "planted", "flat")
    top = max(res[L][k]["high"] for L in "AB" for k in keys if k in res[L]) * 100
    ph = 150
    for i, L in enumerate("AB"):
        y0 = 80 + i * (ph + 70)
        svg.text(70, y0 - 8, f"section {L}", 12, dg.INK, weight="bold")
        X, Y = dg.axes(svg, 230, y0, 700, ph, (0, 10 * int(top / 10 + 1)), (0, 4), "split one-offs with a local part (%)",
                       "text", xfmt=lambda v: f"{v:.0f}", yfmt=lambda v: "")
        for j, (n, c, k) in enumerate(zip(names, cols, keys)):
            if k not in res[L]: continue
            v = res[L][k]
            yy = Y(j + .5)
            h = 22
            svg.add(f'<path d="{dg.bar_path(X(0), yy - h / 2, X(100 * v["share"]) - X(0), h)}" fill="{c}">'
                    f'<title>{n} {L}: {v["share"]:.1%} ({v["low"]:.1%} to {v["high"]:.1%}); {v["local"]:.0f} of {v["splits"]:.0f} split one-offs</title></path>')
            svg.line(X(100 * v["low"]), yy, X(100 * v["high"]), yy, dg.INK)
            for e in ("low", "high"): svg.line(X(100 * v[e]), yy - 4, X(100 * v[e]), yy + 4, dg.INK)
            svg.text(224, yy + 4, n, 11, dg.INK, anchor="end")
            svg.text(X(100 * v["high"]) + 6, yy + 4, f"{v['share']:.1%}", 11, dg.INK, tabular=True)
    warn = [] if "voynich" in res["A"] else ["Voynich not scored: a control failed"]
    height = dg.footnote(svg, ["scripts/t628_local_parts.py", "ZL3b", "T595 seed 980"], dg.host_specs(), warn,
                         80 + 2 * (ph + 70) - 10, "github.com/nmoinvaz/voynich-log")
    (out / "t628.svg").write_text(svg.finish(height))


if __name__ == "__main__":
    out = Path(sys.argv[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    stage = sys.argv[6]
    H.R.setup(out)
    vo, mo = T.texts()
    res = {L: {} for L in "AB"}
    if stage == "explore":
        """Exploratory, after the registered planted control failed. The Voynich is not scored. The strong plant is T615's
        (explore stage, not importable), rewritten here: each page draws 30 types by global count and writes only those."""
        def strong(pages, L):
            rnd = random.Random(f"615 strong {L}")
            c = Counter(w for p in pages for w in p)
            types, wts = list(c), [c[t] for t in c]
            return [[rnd.choices(sub, [c[t] for t in sub])[0] for _ in p] if p else []
                    for p in pages for sub in [rnd.choices(types, wts, k=30)]]
        md = ["## T628 exploratory (after the planted control failed; the Voynich is not scored)", "",
              "| Text | Section | Share with a local part | Lowest | Highest | Split one-offs | With local part | Ratio to model |", "|---|---|---:|---:|---:|---:|---:|---:|"]
        for L in "AB":
            m = run(mo[L])
            for k, pg in (("model", mo[L]), ("strong plant k30", strong(mo[L], L))):
                v = m if k == "model" else run(pg)
                md.append(f"| {k} | {L} | {v['share']:.1%} | {v['low']:.1%} | {v['high']:.1%} | {v['splits']:.0f} | {v['local']:.0f} | {v['share'] / m['share']:.2f} |")
        (out / "explore.md").write_text("\n".join(md) + "\n")
        print("\n".join(md))
        sys.exit(0)
    for L in "AB":
        res[L]["model"] = run(mo[L])
        res[L]["planted"] = run(T.planted(mo[L], L))
        res[L]["flat"] = run(T.flat_shuffle(mo[L], L))
    c1 = all(res[L][k]["count_mismatch"] == 0 for L in "AB" for k in res[L])
    p = {L: res[L]["planted"]["share"] / res[L]["model"]["share"] if res[L]["model"]["share"] else float("inf") for L in "AB"}
    f = {L: (res[L]["flat"]["share"] - res[L]["model"]["share"]) / res[L]["model"]["share"] if res[L]["model"]["share"] else float("inf") for L in "AB"}
    c2 = all(p[L] >= 1.5 for L in "AB")
    c3 = all(abs(f[L]) <= .10 for L in "AB")
    ok = c1 and c2 and c3
    md = ["## T628 controls", "",
          f"1. Split one-off counts equal T592's `point` in every draw of every text: {'pass' if c1 else 'FAIL'}.",
          f"2. Planted page-local text: share >= 1.5 x the model's in both sections: {'pass' if c2 else 'FAIL'} "
          f"(A {p['A']:.2f}x, B {p['B']:.2f}x).",
          f"3. Words shuffled across the section: within 10% of the model's: {'pass' if c3 else 'FAIL'} "
          f"(A {f['A']:+.1%}, B {f['B']:+.1%}).", "",
          "| Text | Section | Share with a local part | Lowest | Highest | Split one-offs | With local part | One-offs | Empty draws |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k in ("model", "planted", "flat"):
        for L in "AB":
            v = res[L][k]
            md.append(f"| {k} | {L} | {v['share']:.1%} | {v['low']:.1%} | {v['high']:.1%} | {v['splits']:.0f} | {v['local']:.0f} | {v['oneoff']:.0f} | {v['empty_draws']} |")
    md += ["", f"Controls: {'all pass' if ok else 'FAILED, the Voynich is not scored'}."]
    (out / "controls.md").write_text("\n".join(md) + "\n")
    (out / "controls.json").write_text(json.dumps({"ok": ok, "c1": c1, "c2": c2, "c3": c3, "planted_ratio": p, "flat_rel": f, **res}, indent=1) + "\n")
    print("\n".join(md), flush=True)
    if not ok:
        graph(res, out)
        sys.exit("control-failed" if stage == "verdict" else 0)
    if stage == "controls": sys.exit(0)

    for L in "AB": res[L]["voynich"] = run(vo[L])
    V = {L: res[L]["voynich"] for L in "AB"}; M = {L: res[L]["model"] for L in "AB"}
    fav = all(V[L]["share"] >= 2 * M[L]["share"] and V[L]["share"] >= .20 for L in "AB")
    ref = all(abs(V[L]["share"] - M[L]["share"]) <= .25 * M[L]["share"] for L in "AB")
    verdict = "favored" if fav else "refuted" if ref else "undecided"
    ex = {}
    for L in "AB":
        e = V[L]["splits"] - M[L]["splits"]
        el = V[L]["local"] - M[L]["local"]
        ex[L] = {"excess_splits": e, "excess_local": el, "ratio": el / e if e else None}
    md = ["## T628 verdict", "", f"**{verdict}**", "",
          "| Section | Voynich share | Model share | Ratio | Voynich split one-offs | Model split one-offs | Voynich with local part | Model with local part | Voynich both parts local (exploratory) |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for L in "AB":
        md.append(f"| {L} | {V[L]['share']:.1%} ({V[L]['low']:.1%}-{V[L]['high']:.1%}) | {M[L]['share']:.1%} ({M[L]['low']:.1%}-{M[L]['high']:.1%}) | "
                  f"{V[L]['share'] / M[L]['share']:.2f} | {V[L]['splits']:.0f} | {M[L]['splits']:.0f} | {V[L]['local']:.0f} | {M[L]['local']:.0f} | {V[L]['share_both']:.1%} |")
    md += ["", "Excess split one-offs (Voynich minus model, medians):", "", "| Section | Excess split one-offs | Excess with a local part | Share of the excess |", "|---|---:|---:|---:|"]
    for L in "AB":
        x = ex[L]
        md.append(f"| {L} | {x['excess_splits']:.0f} | {x['excess_local']:.0f} | {x['ratio']:.1%} |" if x["ratio"] is not None else f"| {L} | {x['excess_splits']:.0f} | {x['excess_local']:.0f} | n/a |")
    (out / "verdict.md").write_text("\n".join(md) + "\n")
    (out / "verdict.json").write_text(json.dumps({"verdict": verdict, "excess": ex, **res}, indent=1) + "\n")
    graph(res, out)
    print("\n".join(md))
