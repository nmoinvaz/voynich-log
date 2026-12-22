"""T590: T588 with halves by alternate leaves in each quire, scored on matching pages. Plan: results/t590/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t590_section_leaves.py REPO BIBLES WORK DL OUTDIR SLOTDL pages|controls|grid|verdict"""
import json, multiprocessing, os, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t588_section_habits as H  # noqa: E402

R, E, V, SC = H.R, H.E, H.V, H.SC
RES, TRAITS = H.RES, H.TRAITS
SEEDS = range(950, 955)


def pages():
    """T588's page rows with the half set by leaf: 1st, 3rd, ... leaf of a section's quire is half 1."""
    out = H.pages()
    for rows in out.values():
        leaves = {}
        for r in rows:
            r["leaf"] = int(re.match(r"f(\d+)", r["page"])[1])
            seen = leaves.setdefault(r["quire"], [])
            if r["leaf"] not in seen: seen.append(r["leaf"])
            r["half"] = 1 + seen.index(r["leaf"]) % 2
    assert not {r["leaf"] for r in out["A"]} & {r["leaf"] for r in out["B"]}
    return out


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    (out / "grid").mkdir(parents=True, exist_ok=True)
    R.setup(out)
    rows = pages()
    idx = {L: H.halves(L, rows) for L in "AB"}
    for L in "AB":  # page indices must point at the same pages in the layout that is measured and filled
        assert [len(SC.words([pg])) for pg in V.U.V[L]] == [r["words"] for r in rows[L]], L

    if stage == "pages":
        R.save("pages.json", rows)
        md = ["| Section | Quire | Half 1 leaves | Half 1 words | Half 2 leaves | Half 2 words |", "|---|---:|---|---:|---|---:|"]
        for L in "AB":
            for q in sorted({r["quire"] for r in rows[L]}):
                cells = []
                for h in (1, 2):
                    got = [r for r in rows[L] if r["quire"] == q and r["half"] == h]
                    cells += [" ".join(f"f{n}" for n in dict.fromkeys(r["leaf"] for r in got)) or "-", f"{sum(r['words'] for r in got):,}"]
                md.append(f"| {L} | {q} | " + " | ".join(cells) + " |")
            tot = [sum(r["words"] for r in rows[L] if r["half"] == h) for h in (1, 2)]
            md.append(f"| {L} | all | {len(idx[L][0])} pages | {tot[0]:,} | {len(idx[L][1])} pages | {tot[1]:,} |")
        print("\n".join(md))
        sys.exit()

    pool = multiprocessing.get_context("spawn").Pool(2, H.setup, (out, idx))

    if stage == "controls":
        was = json.loads((RES / "t581/verdict.json").read_text())["x050_h025_B_seed910"]["recovered"]
        _, x = pool.apply(R.control, ((.5, .025, 910, str(RES / "t581/B_seed910"), was),))
        same = (all(x["identical"]) and x["recovered"] == was
                and not (x["shared"] or x["edges_changed"] or x["over_cap"]))
        md = ["## T590 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              f"1. T581 B seed 910 (x .5, p_h .025): lines {'byte-identical' if x['identical'][0] else 'DIFFER'}, layout "
              f"{'byte-identical' if x['identical'][1] else 'DIFFERS'}; reader {x['recovered']:.4%}, recorded {was:.4%}; shared "
              f"{x['shared']}, edges changed {x['edges_changed']}, over limit {x['over_cap']} ({'pass' if same else 'FAIL'})."]
        voy = {L: {} for L in "AB"}
        for (L, h), m in pool.map(H.part, [(L, h) for L in "AB" for h in (0, 1, 2)], 1): voy[L][str(h)] = m
        old = json.loads((RES / "t581/t581.json").read_text())["voynich"]
        agree = all(H.misses(voy[L]["0"], old[L]) == [] and abs(voy[L]["0"]["split"] - old[L]["split"]) < 1e-9
                    and abs(voy[L]["0"]["gates"]["edge"] - old[L]["gates"]["edge"]) < 1e-9 for L in "AB")
        R.save("voynich.json", voy)
        differ, table = {}, ["", "2. Voynich halves. A trait differs when half 2 is outside the harness band around half 1. "
                             f"Whole-section values agree with T581's: {'yes' if agree else 'NO'}.", ""]
        for L in "AB":
            h1, h2 = voy[L]["1"]["t448"], voy[L]["2"]["t448"]
            differ[L] = H.misses(voy[L]["2"], voy[L]["1"])
            table += [f"### Section {L}", "", "| Trait | Whole | Half 1 | Half 2 | Band around half 1 | Differs |", "|---|---:|---:|---:|---:|---|"]
            for k in TRAITS:
                band = "drifts or not" if k == "drift" else f"{max(.25 * abs(h1[k]), SC.FLOOR[k]):.3f}" if k != "types" else f"{max(.25 * h1[k], SC.FLOOR[k]):,.0f}"
                table.append(f"| {SC.LABEL[k]} | {H.T448.fmt(k, voy[L]['0']['t448'][k])} | {H.T448.fmt(k, h1[k])} | {H.T448.fmt(k, h2[k])} | "
                             f"{band} | {'yes' if k in differ[L] else ''} |")
            for name, get, fm in (("Edge excess (gates)", lambda m: m["gates"]["edge"], "{:+.3f}"),
                                  ("Singletons", lambda m: m["gates"]["single"], "{:.1%}"), ("Split share", lambda m: m["split"], "{:.1%}"),
                                  ("h2 chars", lambda m: m["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda m: m["gates"]["h2g"], "{:.3f}"),
                                  ("Words", lambda m: m["gates"]["tokens"], "{:,}")):
                table.append(f"| {name} | " + " | ".join(fm.format(get(voy[L][h])) for h in "012") + " | - | |")
            table += ["", f"Section {L}: {len(differ[L])} of 12 traits differ ({', '.join(differ[L]) or 'none'}); "
                      f"the other direction (half 1 around half 2) gives {len(H.misses(voy[L]['1'], voy[L]['2']))}.", ""]
        stable = all(len(d) < 3 for d in differ.values())
        reader = x["recovered"] >= E.BAR
        ok = same and stable and reader and agree
        md += table + [f"Halves agree (fewer than 3 traits differ in each section): {'pass' if stable else 'FAIL'}.", "",
                       f"3. Reader {x['recovered']:.4%} against the 98.5% bar ({'pass' if reader else 'FAIL'}).", "",
                       f"Controls pass: {ok}."]
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        R.save("controls.json", {"pass": ok, "reproduced": same, "halves_agree": stable, "reader_pass": reader,
                                 "whole_agrees": agree, "differ": differ, "control": x})
        if not ok: print("control-failed")

    elif stage == "grid":
        assert R.load("controls.json")["pass"]
        voy = R.load("voynich.json")
        res = H.pooled(pool, [(x, L, ph, s) for L in "BA" for x in H.XS for ph in H.DOSES for s in H.FIT], "grid", "grid.json", voy, "1")
        bad = [n for n, x in res.items() if not E.sound(x)]
        print("unsound:", bad)
        if bad: sys.exit("control-failed")

    elif stage == "verdict":
        grid, voy = R.load("grid.json"), R.load("voynich.json")
        assert R.load("controls.json")["pass"] and all(map(E.sound, grid.values()))
        res = {"voynich": voy, "cells": {}, "chosen": {}}
        for L in "BA":
            res["cells"][L], pick, tier = H.choose(grid, voy[L]["1"], L, sub=True)
            res["chosen"][L] = {"x": res["cells"][L][pick]["x"], "ph": res["cells"][L][pick]["ph"], "tier": tier}
        print("chosen", res["chosen"], flush=True)
        jobs = [(res["chosen"][L]["x"], L, res["chosen"][L]["ph"], s) for L in "BA" for s in SEEDS]
        ver = H.pooled(pool, jobs, ".", "verdict.json", voy, "2")
        meds = {}
        for L in "BA":
            xs = [ver[R.name(j)] for j in jobs if j[1] == L]
            meds[L] = {"undecodable": True} if any("undecodable" in x for x in xs) else H.checks(xs, voy[L]["2"], L, sub=True)
        res["medians"] = meds
        res["misses"] = {n: x.get("sub_misses") for n, x in sorted({**grid, **ver}.items())}
        low = not all(map(E.sound, ver.values()))
        favored = all("holds" in m and all(m["holds"].values()) for m in meds.values())
        refuted = "edge_trait" in meds["A"] and 5 - meds["A"]["edge_trait"] >= 4
        res["verdict"] = "control-failed" if low else "favored" if favored else "refuted" if refuted else "undecided"
        R.save("t590.json", res)
        print("verdict:", res["verdict"], meds, flush=True)

    pool.close(); pool.join()
