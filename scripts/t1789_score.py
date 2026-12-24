"""T1789: generate every model at seeds 1 to 5, score all texts and apply the rule.
Usage: PYTHONHASHSEED=K python3.14 -B -s scripts/t1789_score.py WORKDIR"""
import concurrent.futures, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1789_lib as T  # noqa: E402

FIELDS = ("model", "section", "seed", "exit", "words", "section_words", "sha256", "error")


def shuffles(lines):
    return {str(s): T.score(lines, s) for s in T.SHUFFLES}


def model_run(job):
    path, = job
    return shuffles([json.loads(x) for x in Path(path).read_text().splitlines()])


def ran(run):
    return not run["exit"] and run["words"] >= T.NTOK


def main():
    gate = json.loads((T.OUT / "gate.json").read_text()); assert gate["passed"]
    T.self_test(); T.check_copy()
    work, hashseed = Path(sys.argv[1]).resolve(), int(os.environ["PYTHONHASHSEED"])
    work.mkdir(parents=True, exist_ok=True)
    runs = T.pool([(work, m, s, seed, hashseed) for m in T.MODELS for s in "AB" for seed in T.SEEDS])
    good = [r for r in runs if ran(r)]
    paths = [(str(work / f"{r['model']}_{r['section']}_{r['seed']}_h{hashseed}.jsonl"),) for r in good]
    others = {n: T.eva_lines(*v) for n, v in T.TEXTS.items()}
    voynich = T.L.voynich()
    with concurrent.futures.ProcessPoolExecutor(2) as p:
        scored = list(p.map(model_run, paths))
        other = dict(zip(others, p.map(shuffles, others.values())))
        zl = {lg: p.submit(T.score, voynich[f"ZL {lg}"]) for lg in "AB"}
        zl = {lg: f.result() for lg, f in zl.items()}
    for r, x in zip(good, scored): r["scores"] = x

    missing = [f"{m} {s}" for m in T.MODELS for s in "AB" if sum(ran(r) for r in runs if (r["model"], r["section"]) == (m, s)) < 5]
    other_med = {n: T.median_of(list(x.values())) for n, x in other.items()}
    timm = {s: T.matches(other_med["Timm"], s) for s in "AB"}

    def judge(shuffle):
        rows, model = [], {}
        for m in T.MODELS:
            for s in "AB":
                x = [r["scores"][str(shuffle)] for r in good if (r["model"], r["section"]) == (m, s)]
                if len(x) < 5:
                    model.setdefault(m, {})[s] = False
                    continue
                med = T.median_of(x)
                model.setdefault(m, {})[s] = T.matches(med, s)
                gs = [v["G"] for v in x if v["G"] is not None]
                rows.append(dict(med, model=m, section=s, matched=model[m][s], defined=len(gs),
                                 G_range=[min(gs), max(gs)] if gs else None,
                                 removed_range=[min(v["removed"] for v in x), max(v["removed"] for v in x)],
                                 beside=T.beside(med, s)))
        return rows, model, T.verdict(model, timm, bool(missing))

    rows, model, verdict = judge(T.SHUFFLE)
    by_shuffle = {}
    for seed in T.SHUFFLES:
        r_s, _, v_s = judge(seed)
        by_shuffle[str(seed)] = dict(verdict=v_s, matched=[f"{r['model']} {r['section']}" for r in r_s if r["matched"]])
    saved = json.loads((T.ROOT / "results/t1776/score.json").read_text())["voynich"]
    zl_same = {lg: zl[lg]["G"] == saved[f"ZL {lg}"]["G"] and zl[lg]["types"] == saved[f"ZL {lg}"]["types_before"]
                   and zl[lg]["types_after"] == saved[f"ZL {lg}"]["types_after"] for lg in "AB"}

    def cells(v, s):
        g = "undefined" if v["G"] is None else f"{v['G']:.3f}"
        in_g = v["G"] is not None and T.near(v["G"], T.IT2A[s]["G"], .25)
        in_r = abs(v["removed"] - T.IT2A[s]["removed"]) <= .10 + 1e-12
        return f"{g}{'' if in_g else ' ✗'} | {v['removed']:.1%}{'' if in_r else ' ✗'}"

    md = ["# T1789 scores", "", "Medians. ✗ marks a value outside its section's band. Bands: A G 1.4445 to 2.4075, "
          "removed 53.2% to 73.2%; B G 1.23075 to 2.05125, removed 50.0% to 70.0%.", "",
          "| text | section | G | removed | matches | G range over 5 |", "|---|---|---:|---:|---|---|"]
    for r in rows:
        rng = "-" if r["G_range"] is None else f"{r['G_range'][0]:.3f} to {r['G_range'][1]:.3f}"
        md.append(f"| {r['model']} | {r['section']} | {cells(r, r['section'])} | {'yes' if r['matched'] else 'no'} | {rng} |")
    for n, v in other_med.items():
        gs = [x["G"] for x in other[n].values() if x["G"] is not None]
        rng = f"{min(gs):.3f} to {max(gs):.3f}" if gs else "-"
        for s in "AB":
            md.append(f"| {n}{' (beside)' if n == 'Naibbe' else ''} | against {s} | {cells(v, s)} | {'yes' if T.matches(v, s) else 'no'} | {rng} |")
    for s in "AB":
        md.append(f"| ZL3b (beside) | {s} | {cells(zl[s], s)} | {'yes' if T.matches(zl[s], s) else 'no'} | - |")
    md += ["", "## Beside: types, one-off share and link", "",
           "✓ inside T1787's band around the section's IT2a value: types 10%, one-off share .03, link 25%.", "",
           "| text | section | types | one-off | link before | link after |", "|---|---|---:|---:|---:|---:|"]
    for s in "AB":
        ref = T.T1787[s]
        md.append(f"| IT2a (T1787) | {s} | {ref['types']:,} | {ref['one']:.4f} | {ref['link']:.4f} | - |")

    def line(name, s, v):
        ok = T.beside(v, s)
        tick = lambda k: " ✓" if ok[k] else ""
        return (f"| {name} | {s} | {v['types']:,.0f}{tick('types')} | {v['one']:.4f}{tick('one')} | "
                f"{v['link']:.4f}{tick('link')} | {v['after']:.4f} |")

    md += [line(r["model"], r["section"], r) for r in rows]
    md += [line(n, s, v) for n, v in other_med.items() for s in "AB"]
    md += [line("ZL3b", s, zl[s]) for s in "AB"]
    md += ["", "## Verdict", "",
           f"Model sections not run: {', '.join(missing) or 'none'}.",
           f"ZL3b equals T1776's G and type counts: A {'yes' if zl_same['A'] else 'NO'}, B {'yes' if zl_same['B'] else 'NO'}.", "",
           "| shuffle seed | verdict | model sections matched |", "|---:|---|---|"]
    md += [f"| {s} | {x['verdict']} | {', '.join(x['matched']) or 'none'} |" for s, x in by_shuffle.items()]
    md += ["", f"Verdict: **{verdict}**."]
    res = dict(verdict=verdict, missing=missing, matched=model, timm=timm, rows=rows, other=other, other_median=other_med,
               zl=zl, zl_same_as_t1776=zl_same, by_shuffle=by_shuffle,
               runs=[{k: r[k] for k in (*FIELDS, "scores") if k in r} for r in runs])
    T.write("score", res, md)
    print("\n".join(md))


if __name__ == "__main__":
    main()
