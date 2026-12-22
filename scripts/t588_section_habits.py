"""T588: fit T581's scribe to each Currier section on one half of its pages, check on the other. Plan: results/t588/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t588_section_habits.py REPO BIBLES WORK DL OUTDIR SLOTDL pages|controls|grid|verdict"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t581_runon_less_lift as T81  # noqa: E402

R = T81.R
E, V, F, T448 = R.E, R.V, R.F, R.T448
SC, N = V.SC, V.N
XS, DOSES, FIT, SEEDS = (0.0, .1, .25, .5), (.025, .05), range(480, 483), range(930, 935)
RES = HERE.parent / "results"
TRAITS = T448.KEYS
IDX = {}  # section -> (half 1 page indices, half 2 page indices)


def quire_number(q): return ord(q) - ord("A") + 1


def pages():
    """Per section: every page of the layout with its quire, half (1 odd quires, 2 even) and word count."""
    from t459_hands import page_info
    info = page_info()
    out = {}
    for L in "AB":
        rows = []
        for lang, pg, ws, _, _ in SC.zl_lines(SC.vx.REPO):
            if lang != L: continue
            if not rows or rows[-1]["page"] != pg:
                q = quire_number(info[pg]["quire"])
                rows.append({"page": pg, "quire": q, "half": 1 if q % 2 else 2, "words": 0})
            rows[-1]["words"] += len(ws)
        out[L] = rows
    return out


def halves(L, rows): return tuple([i for i, r in enumerate(rows[L]) if r["half"] == h] for h in (1, 2))


def measure(T):
    """The Voynich side of t550_budget.voynich, on any list of pages."""
    lines = N.flat(T)
    m = V.R.measure(T)
    return {"t448": m["t448"], "near": m["near"], "split": V.C.joins(SC.words(T))[1], "gates": V.C.D9.gate_measures(lines),
            "mean_len": SC.mean_len(SC.words(T))}


def part(job):
    L, h = job
    T = V.U.V[L]
    return job, measure(T if h == 0 else [T[i] for i in IDX[L][h - 1]])


def rebuild(stem):
    flat = iter([tuple(tuple(s) if isinstance(s, list) else s for s in w) for w in json.loads(l)]
                for l in Path(f"{stem}.lines.jsonl").read_text().splitlines())
    out = []
    for page in json.loads(Path(f"{stem}.layout.json").read_text()):
        paras = []
        for para in page:
            lines = [next(flat) for _ in para]
            assert [len(ln) for ln in lines] == para
            paras.append(lines)
        out.append(paras)
    assert next(flat, None) is None
    return out


def run(item):
    """T580's run, then the same measures on the generated text's own half pages (size-matched, secondary)."""
    job, folder = item
    job, x = R.run(item)
    if "undecodable" not in x:
        L, seed = job[1], job[3]
        T = rebuild(E.OUT / folder / (f"{L}_seed{seed}" if folder == "." else R.name(job)))
        assert len(T) == len(V.U.V[L])
        x["sub"] = {str(h): measure([T[i] for i in IDX[L][h - 1]]) for h in (1, 2)}
    return job, x


def setup(out, idx):
    R.setup(out)
    IDX.update(idx)


def misses(x, target): return T448.misses(x["t448"], target["t448"])


def pooled(pool, jobs, folder, out, voy, half):
    """voy: section -> half -> measures; misses are against the given half."""
    (E.OUT / folder).mkdir(exist_ok=True)
    res = {}
    for job, x in pool.imap_unordered(run, [(j, folder) for j in jobs], 1):
        L = job[1]
        if "undecodable" not in x:
            x["misses"] = misses(x, voy[L][half])
            x["sub_misses"] = misses(x["sub"][half], voy[L][half])
        res[R.name(job)] = x
        R.save(out, dict(sorted(res.items())))
        print(len(res), "/", len(jobs), R.name(job), x.get("undecodable") or (round(x["recovered"], 4), round(x["split"], 3),
              round(x["t448"]["types"]), round(x["gates"]["single"], 3), round(x["gates"]["edge"], 3), x["misses"]), flush=True)
    return res


def errors(c, t):
    """Relative errors of types, edge excess, split share and singletons."""
    return tuple(abs(c[k] - v) / v for k, v in (("types", t["t448"]["types"]), ("edge", t["gates"]["edge"]),
                                                  ("split", t["split"]), ("singletons", t["gates"]["single"])))


def choose(grid, target, L, sub=False):
    """T581's cell rule against one half; sub reads the size-matched half pages of each generated text."""
    med = statistics.median
    cells = {}
    for x_ in XS:
        for ph in DOSES:
            xs = [grid[R.name((x_, L, ph, s))] for s in FIT]
            key = f"{x_}|{ph}"
            if any("undecodable" in x for x in xs):
                cells[key] = {"x": x_, "ph": ph, "undecodable": True, "eligible": False, "near_all": False}; continue
            ys = [x["sub"]["1"] for x in xs] if sub else xs
            c = {"x": x_, "ph": ph, "reader": min(x["recovered"] for x in xs),
                 "misses": med(len(x["sub_misses" if sub else "misses"]) for x in xs),
                 "edge": med(y["gates"]["edge"] for y in ys), "split": med(y["split"] for y in ys),
                 "types": med(y["t448"]["types"] for y in ys), "singletons": med(y["gates"]["single"] for y in ys)}
            c["off_types"], c["off_edge"], c["off_split"], c["off_singletons"] = errors(c, target)
            c["eligible"] = c["off_edge"] <= .2 and c["off_split"] <= .15 and c["off_singletons"] <= .15
            c["near_all"] = max(errors(c, target)) <= .25
            cells[key] = c
    order = lambda n: (cells[n]["misses"], cells[n]["off_edge"] + cells[n]["off_split"], cells[n]["ph"], cells[n]["x"])
    for tier, flag in (("eligible", "eligible"), ("near", "near_all")):
        pool = [n for n, c in cells.items() if c[flag]]
        if pool: return cells, min(pool, key=order), tier
    ran = [n for n, c in cells.items() if "misses" in c]
    return cells, min(ran, key=lambda n: (max(errors(cells[n], target)), cells[n]["ph"], cells[n]["x"])), "none"


def checks(xs, target, L, sub=False):
    """The verdict conditions on five texts against half 2."""
    med = statistics.median
    ys = [x["sub"]["2"] for x in xs] if sub else xs
    ms = [x["sub_misses" if sub else "misses"] for x in xs]
    c = {"edge_trait": sum("edge" not in m for m in ms), "R_trait": sum("R" not in m for m in ms),
         "types": med(y["t448"]["types"] for y in ys), "singletons": med(y["gates"]["single"] for y in ys),
         "split": med(y["split"] for y in ys), "edge": med(y["gates"]["edge"] for y in ys),
         "misses": med(map(len, ms)), "reader": min(x["recovered"] for x in xs)}
    types, single, split = target["t448"]["types"], target["gates"]["single"], target["split"]
    c["holds"] = {"edge": c["edge_trait"] >= 4, "R": c["R_trait"] >= 4, "types": abs(c["types"] - types) <= .10 * types,
                  "singletons": abs(c["singletons"] - single) <= .10 * single,
                  "split": abs(c["split"] - split) <= .25 * split, "misses": c["misses"] <= {"B": 1, "A": 2}[L]}
    return c


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    (out / "grid").mkdir(parents=True, exist_ok=True)
    R.setup(out)
    rows = pages()
    idx = {L: halves(L, rows) for L in "AB"}

    if stage == "pages":
        R.save("pages.json", rows)
        for L in "AB":
            for h in (1, 2):
                got = [rows[L][i] for i in idx[L][h - 1]]
                print(f"- {L} half {h}: {len(got)} pages, {sum(r['words'] for r in got):,} words, quires "
                      f"{' '.join(map(str, sorted({r['quire'] for r in got})))}: {' '.join(r['page'] for r in got)}")
        sys.exit()

    pool = multiprocessing.get_context("spawn").Pool(2, setup, (out, idx))

    if stage == "controls":
        was = json.loads((RES / "t581/verdict.json").read_text())["x050_h025_B_seed910"]["recovered"]
        _, x = pool.apply(R.control, ((.5, .025, 910, str(RES / "t581/B_seed910"), was),))
        same = (all(x["identical"]) and x["recovered"] == was
                and not (x["shared"] or x["edges_changed"] or x["over_cap"]))
        md = ["## T588 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "",
              f"1. T581 B seed 910 (x .5, p_h .025): lines {'byte-identical' if x['identical'][0] else 'DIFFER'}, layout "
              f"{'byte-identical' if x['identical'][1] else 'DIFFERS'}; reader {x['recovered']:.4%}, recorded {was:.4%}; shared "
              f"{x['shared']}, edges changed {x['edges_changed']}, over limit {x['over_cap']} ({'pass' if same else 'FAIL'})."]
        voy = {L: {} for L in "AB"}
        for (L, h), m in pool.map(part, [(L, h) for L in "AB" for h in (0, 1, 2)], 1): voy[L][str(h)] = m
        old = json.loads((RES / "t581/t581.json").read_text())["voynich"]
        agree = all(misses(voy[L]["0"], old[L]) == [] and abs(voy[L]["0"]["split"] - old[L]["split"]) < 1e-9
                    and abs(voy[L]["0"]["gates"]["edge"] - old[L]["gates"]["edge"]) < 1e-9 for L in "AB")
        R.save("voynich.json", voy)
        differ, table = {}, ["", "2. Voynich halves. A trait differs when half 2 is outside the harness band around half 1. "
                             f"Whole-section values agree with T581's: {'yes' if agree else 'NO'}.", ""]
        for L in "AB":
            h1, h2 = voy[L]["1"]["t448"], voy[L]["2"]["t448"]
            differ[L] = misses(voy[L]["2"], voy[L]["1"])
            table += [f"### Section {L}", "", "| Trait | Whole | Half 1 | Half 2 | Band around half 1 | Differs |", "|---|---:|---:|---:|---:|---|"]
            for k in TRAITS:
                band = "drifts or not" if k == "drift" else f"{max(.25 * abs(h1[k]), SC.FLOOR[k]):.3f}" if k != "types" else f"{max(.25 * h1[k], SC.FLOOR[k]):,.0f}"
                table.append(f"| {SC.LABEL[k]} | {T448.fmt(k, voy[L]['0']['t448'][k])} | {T448.fmt(k, h1[k])} | {T448.fmt(k, h2[k])} | "
                             f"{band} | {'yes' if k in differ[L] else ''} |")
            for name, get, fm in (("Edge excess (gates)", lambda m: m["gates"]["edge"], "{:+.3f}"),
                                  ("Singletons", lambda m: m["gates"]["single"], "{:.1%}"), ("Split share", lambda m: m["split"], "{:.1%}"),
                                  ("h2 chars", lambda m: m["gates"]["h2c"], "{:.3f}"), ("h2 glyphs", lambda m: m["gates"]["h2g"], "{:.3f}"),
                                  ("Words", lambda m: m["gates"]["tokens"], "{:,}")):
                table.append(f"| {name} | " + " | ".join(fm.format(get(voy[L][h])) for h in "012") + " | - | |")
            table += ["", f"Section {L}: {len(differ[L])} of 12 traits differ ({', '.join(differ[L]) or 'none'}); "
                      f"the other direction (half 1 around half 2) gives {len(misses(voy[L]['1'], voy[L]['2']))}.", ""]
        stable = all(len(d) < 3 for d in differ.values())
        reader = x["recovered"] >= E.BAR
        md += table + [f"Halves agree (fewer than 3 traits differ in each section): {'pass' if stable else 'FAIL'}.", "",
                       f"3. Reader {x['recovered']:.4%} against the 98.5% bar ({'pass' if reader else 'FAIL'}).", "",
                       f"Controls pass: {same and stable and reader and agree}."]
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        R.save("controls.json", {"pass": same and stable and reader and agree, "reproduced": same, "halves_agree": stable,
                                 "reader_pass": reader, "whole_agrees": agree, "differ": differ, "control": x})
        if not (same and stable and reader and agree): print("control-failed")

    elif stage == "grid":
        assert R.load("controls.json")["pass"]
        voy = R.load("voynich.json")
        res = pooled(pool, [(x, L, ph, s) for L in "BA" for x in XS for ph in DOSES for s in FIT], "grid", "grid.json", voy, "1")
        bad = [n for n, x in res.items() if not E.sound(x)]
        print("unsound:", bad)
        if bad: sys.exit("control-failed")

    elif stage == "verdict":
        grid, voy = R.load("grid.json"), R.load("voynich.json")
        assert R.load("controls.json")["pass"] and all(map(E.sound, grid.values()))
        res = {"voynich": voy, "cells": {}, "sub_cells": {}, "chosen": {}, "sub_chosen": {}}
        for L in "BA":
            res["cells"][L], pick, tier = choose(grid, voy[L]["1"], L)
            res["chosen"][L] = {"x": res["cells"][L][pick]["x"], "ph": res["cells"][L][pick]["ph"], "tier": tier}
            res["sub_cells"][L], pick, tier = choose(grid, voy[L]["1"], L, sub=True)
            res["sub_chosen"][L] = {"x": res["sub_cells"][L][pick]["x"], "ph": res["sub_cells"][L][pick]["ph"], "tier": tier}
        print("chosen", res["chosen"], "size-matched", res["sub_chosen"], flush=True)
        jobs = [(res["chosen"][L]["x"], L, res["chosen"][L]["ph"], s) for L in "BA" for s in SEEDS]
        ver = pooled(pool, jobs, ".", "verdict.json", voy, "2")
        meds, sub = {}, {}
        for L in "BA":
            xs = [ver[R.name(j)] for j in jobs if j[1] == L]
            if any("undecodable" in x for x in xs): meds[L] = sub[L] = {"undecodable": True}; continue
            meds[L], sub[L] = checks(xs, voy[L]["2"], L), checks(xs, voy[L]["2"], L, sub=True)
        res["medians"], res["sub_medians"] = meds, sub
        res["misses"] = {n: x.get("misses") for n, x in sorted({**grid, **ver}.items())}
        res["sub_misses"] = {n: x.get("sub_misses") for n, x in sorted({**grid, **ver}.items())}
        low = not all(map(E.sound, ver.values()))
        favored = all("holds" in m and all(m["holds"].values()) for m in meds.values())
        refuted = "edge_trait" in meds["A"] and 5 - meds["A"]["edge_trait"] >= 4
        res["verdict"] = "control-failed" if low else "favored" if favored else "refuted" if refuted else "undecided"
        R.save("t588.json", res)
        print("verdict:", res["verdict"], meds, flush=True)

    pool.close(); pool.join()
