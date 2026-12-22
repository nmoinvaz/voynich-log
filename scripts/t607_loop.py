"""T607: which of the scribe's habits hides the text from a solver? Plan: results/t607/plan.md.
Runs T587's true arm, T597's loop from the mdl start, and the type-level true-start ceiling on each variant that t607_gen.py wrote.
Imports T587's and T597's code and edits neither.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set):
  t607_loop.py REPO BIBLES WORK DL OUTDIR WORKERS control|main|report [MOVES [RESTARTS]]"""
import collections, json, os, statistics, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t587_adapter as A  # noqa: E402
import t587_solve as TS  # noqa: E402
import t597_loop as L  # noqa: E402

S = L.S
HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
OD = RESULTS / "t607"
VARS = ("t580", "no_lift", "no_runon", "no_cap", "six_tables", "chart_off", "three_tables")
SHORT = {"t580": "as is", "no_lift": "no inner lift", "no_runon": "no run-on", "no_cap": "no cap, no run-on", "six_tables": "six tables",
         "chart_off": "chart off", "three_tables": "three tables"}
SEEDS = (0, 1, 2)
FAVORED, REFUTED, ASIS_MAX = .60, .25, .25
NAIBBE_BAR = .85
CUR = {"v": "t580"}
ORIG_LOAD = L.load_text


def load_text(text, repo):
    if text == "t580": return A.convert(A.read(OD / f"{CUR['v']}_B_units.jsonl"))
    return ORIG_LOAD(text, repo)


L.load_text = load_text
TS.RES = OD


def job(spec):
    """kind: loop (mdl start, T597's stop rule), ceil / r0 (round 0 only, true / mdl start), true (T587's token-level true arm), naibbe."""
    kind, v, seed, path = spec; CUR["v"] = v or "t580"
    if kind == "true": return TS.job((v, "true", seed, None))
    if kind == "naibbe": L.MAXROUNDS = 8; return L.job(("ctl_naibbe", "naibbe", "mdl", 0, NAIBBE_BAR, path))
    L.MAXROUNDS = 8 if kind == "loop" else 0
    run = f"ctl_r0_s{seed}" if kind == "r0" else f"{v}_{'mdl' if kind == 'loop' else 'ceil'}_s{seed}"
    return L.job((run, "t580", "true" if kind == "ceil" else "mdl", seed, None, path))


def parse_run(run):
    v, kind, s = run.rsplit("_", 2)
    return v, kind, int(s[1:])


def done_of(kind, v, seed, path, tpath):
    if kind == "true":
        return tpath.exists() and any(r["text"] == v and r["arm"] == "true" and r["seed"] == seed for r in S.load(tpath))
    run = {"naibbe": "ctl_naibbe", "r0": f"ctl_r0_s{seed}"}.get(kind) or f"{v}_{'mdl' if kind == 'loop' else 'ceil'}_s{seed}"
    return path.exists() and run in L.finals(path)


def run_specs(specs, workers, od, name):
    path, tpath = od / f"{name}.jsonl", od / "true.jsonl"
    todo = [s for s in specs if not done_of(*s, path, tpath)]
    if path.exists() and todo:  # drop partial rows of unfinished runs
        fin = set(L.finals(path)); keep = [ln for ln in path.read_text().splitlines() if json.loads(ln)["run"] in fin]
        path.write_text("".join(ln + "\n" for ln in keep))
    print(f"{len(specs) - len(todo)} already done, {len(todo)} to run", file=sys.stderr, flush=True)
    with ProcessPoolExecutor(workers, initializer=L.init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex:
        futs = {ex.submit(job, s + (str(path),)): s for s in todo}
        for fut in as_completed(futs):
            r = fut.result(); k = futs[fut]
            if k[0] == "true":
                with open(tpath, "a") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
                print(f"{k[1]} true seed {k[2]}: acc {r['acc']:.3f} split {r['split_match']:.3f}", file=sys.stderr, flush=True)


def gen_control():
    lines = []; ok = True
    g = json.loads((OD / "t580_B_gen.json").read_text())
    same = g["identical_to_stored"] == [True, True]; ok &= same
    lines.append(f"as is regenerates results/t580/B_seed900 (lines, layout): {'pass' if same else 'FAIL'}")
    same = (OD / "t580_B_units.jsonl").read_bytes() == (RESULTS / "t587" / "t580_B_units.jsonl").read_bytes(); ok &= same
    lines.append(f"as is unit records equal results/t587/t580_B_units.jsonl byte for byte: {'pass' if same else 'FAIL'}")
    same = all((OD / f"no_cap_B.{e}").read_bytes() == (OD / f"t572_ref.{e}").read_bytes() for e in ("lines.jsonl", "layout.json")); ok &= same
    lines.append(f"no cap, no run-on equals T572's own make((4, B, .05, 900)) (lines, layout): {'pass' if same else 'FAIL'}")
    return ok, lines


def control_verdict(od):
    ok, lines = gen_control(); cp = od / "control.jsonl"
    fin = L.finals(cp) if cp.exists() else {}
    old = {r["seed"]: r for r in S.load(RESULTS / "t587" / "solve.jsonl") if r["text"] == "t580" and r["arm"] == "mdl"}
    for s in SEEDS:
        rs = fin.get(f"ctl_r0_s{s}")
        if not rs: ok = False; lines.append(f"as is round 0, seed {s}: missing"); continue
        r = rs[-1]; good = abs(r["acc"] - old[s]["acc"]) < 1e-9 and abs(r["split_match"] - old[s]["split_match"]) < 1e-9; ok &= good
        lines.append(f"as is round 0, seed {s}: accuracy {r['acc']:.3f} and split match {r['split_match']:.3f}; T587 mdl arm {old[s]['acc']:.3f} and {old[s]['split_match']:.3f}: {'pass' if good else 'FAIL'}")
    rs = fin.get("ctl_naibbe")
    if not rs: ok = False; lines.append("Naibbe loop control: missing")
    else:
        r = rs[-1]; good = r["acc"] >= NAIBBE_BAR and r["stop"] == "rule"; ok &= good
        lines.append(f"Naibbe loop control (seed 0): {rs[0]['acc']:.3f} at round 0 to {r['acc']:.3f} at round {r['round']}, stop {r['stop']} (bar {NAIBBE_BAR:.2f}): {'pass' if good else 'FAIL'}")
    return ok, lines


def med(xs):
    xs = list(xs); return statistics.median(xs) if xs else float("nan")


def collect(od):
    loops, ceil, true = {}, {}, {}
    mp = od / "main.jsonl"
    if mp.exists():
        for run, rs in L.finals(mp).items():
            v, kind, s = parse_run(run); (loops if kind == "mdl" else ceil)[v, s] = rs
    tp = od / "true.jsonl"
    if tp.exists():
        for r in S.load(tp): true[r["text"], r["seed"]] = r
    return loops, ceil, true


def verdict(loops):
    m = {v: med(loops[v, s][-1]["acc"] for s in SEEDS if (v, s) in loops) for v in VARS if any((v, s) in loops for s in SEEDS)}
    asis = m.get("t580", float("nan")); mods = {v: a for v, a in m.items() if v != "t580"}
    if any(a >= FAVORED for a in mods.values()) and asis <= ASIS_MAX: return "Favored", m
    if all(a <= REFUTED for a in m.values()): return "Refuted", m
    return "Undecided", m


def report(od):
    loops, ceil, true = collect(od)
    ok, clines = control_verdict(od)
    md = ["# T607: which of the scribe's habits hides the text from a solver?\n",
          f"Solver: T347 Rust, {S.RESTARTS} restarts x {S.MOVES:,} moves, units seen {S.MINCOUNT}+ times, letter model order {S.ORDER}, Latin Bible model, init noise {os.environ.get('VOYNICH_INIT_NOISE')}.",
          "Every variant: Genesis Latin, B layout, seed 900, T587's 23,000-word cut. Plan: `plan.md`. The Voynich was not read.\n",
          "Accuracy: letters right in correctly split words over all true letters. Split match: word tokens split as the cipher did. Medians are over seeds 0, 1, 2.\n",
          "## Controls\n"] + [f"- {ln}" for ln in clines] + [""]
    cp = od / "control.jsonl"
    md += ["## Variant by arm, medians\n", "| Variant | True splits | mdl (loop round 0) | Loop final | True-start ceiling | Loop final / ceiling |", "|---|---:|---:|---:|---:|---:|"]
    for v in VARS:
        ss = [s for s in SEEDS if (v, s) in loops]
        if not ss: continue
        t = med(true[v, s]["acc"] for s in SEEDS if (v, s) in true); m0 = med(loops[v, s][0]["acc"] for s in ss)
        lf = med(loops[v, s][-1]["acc"] for s in ss); c = med(ceil[v, s][0]["acc"] for s in SEEDS if (v, s) in ceil)
        md.append(f"| {SHORT[v]} | {t:.3f} | {m0:.3f} | {lf:.3f} | {c:.3f} | {lf / c:.0%} |")
    md += ["\n## Every variant, arm and seed\n", "| Variant | Seed | True | mdl | mdl split match | Loop final | Rounds | Stop | Final split match | Ceiling | Ceiling split match |", "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|"]
    for v in VARS:
        for s in SEEDS:
            if (v, s) not in loops: continue
            lp, c, t = loops[v, s], ceil.get((v, s)), true.get((v, s))
            md.append(f"| {SHORT[v]} | {s} | {t['acc']:.3f} | {lp[0]['acc']:.3f} | {lp[0]['split_match']:.3f} | {lp[-1]['acc']:.3f} | {lp[-1]['round']} | {lp[-1]['stop']} | {lp[-1]['split_match']:.3f}"
                      f" | {c[0]['acc']:.3f} | {c[0]['split_match']:.3f} |" if t and c else f"| {SHORT[v]} | {s} | missing |")
    md += ["\n## Every round\n", "| Variant | Seed | Round | Types re-split | Word types | Split match | Accuracy |", "|---|---:|---:|---:|---:|---:|---:|"]
    for v in VARS:
        for s in SEEDS:
            for r in loops.get((v, s), []):
                md.append(f"| {SHORT[v]} | {s} | {r['round']} | {'-' if r['resplit'] is None else r['resplit']} | {r['word_types']} | {r['split_match']:.3f} | {r['acc']:.3f} |")
    md += ["\n## What each scribe wrote\n", "Words by number of cipher units, and entries (one plaintext unit: a whole glyph string, or a prefix with its suffix) whose prefix and suffix sit in two written words.\n",
           "| Variant | Words | 1 unit | 2 units | 3+ units | Entries split over two words | Pair entries split over two words |", "|---|---:|---:|---:|---:|---:|---:|"]
    for v in VARS:
        gp = od / f"{v}_B_gen.json"
        if not gp.exists(): continue
        g = json.loads(gp.read_text())
        md.append(f"| {SHORT[v]} | {g['words']:,} | {g['words_1_unit']:.1%} | {g['words_2_units']:.1%} | {g['words_3plus_units']:.1%} | {g['split_share_of_entries']:.1%} | {g['split_share_of_pair_entries']:.1%} |")
    gens = {v: json.loads((od / f"{v}_B_gen.json").read_text()) for v in VARS if (od / f"{v}_B_gen.json").exists()}
    md += ["\nGenerator calls:\n"] + [f"- {SHORT[v]}: `{g['call']}`" for v, g in gens.items()]
    verd, m = verdict(loops)
    md += ["\n## Verdict (the rule fixed in plan.md)\n", "| Verdict | Condition |", "|---|---|", f"| Favored (one habit hides it) | removing one habit lifts the loop median to >= {FAVORED:.2f} while as is stays <= {ASIS_MAX:.2f} |",
           f"| Refuted | no variant's loop median exceeds {REFUTED:.2f} |", "| Undecided | otherwise |", "",
           "Loop medians: " + ", ".join(f"{SHORT[v]} {a:.3f}" for v, a in m.items()) + f". Verdict: **{verd}**.\n"]
    if cp.exists() and "ctl_naibbe" in L.finals(cp): md.append(f"Naibbe reference (control, seed 0): {L.finals(cp)['ctl_naibbe'][-1]['acc']:.3f}.\n")
    capped = sum(1 for r in loops.values() if r[-1]["stop"] == "cap")
    cs = sorted(ceil[v, s][0]["acc"] for (v, s) in ceil if v == "no_cap")
    md += ["## Notes\n", f"- {capped} of {len(loops)} loops ended at the round-8 cap, {len(loops) - capped} by the stop rule.",
           f"- The no-cap ceiling is solver-limited: the same start gave {', '.join(f'{a:.3f}' for a in cs)} on its three seeds, and its type-level start splits only {ceil['no_cap', 0][0]['split_match']:.3f} of the word tokens as the cipher did"
           f" (token-level true arm {med(true['no_cap', s]['acc'] for s in SEEDS):.3f}). Its share of ceiling is not a measure of the loop.", ""] if "no_cap" in {v for v, _ in ceil} else []
    (od / "t607.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    (od / "summary.json").write_text(json.dumps(dict(verdict=verd, loop_medians=m, controls_ok=ok), indent=1) + "\n")


if __name__ == "__main__":
    repo, bib, dl, od, workers, ph = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else 1000000
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 128
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert od == OD, "units are read from results/t607"
    assert S.RUST, "set VOYNICH_ANNEAL"
    if ph == "control":
        run_specs([("naibbe", None, 0)] + [("r0", "t580", s) for s in SEEDS], workers, od, "control")
        ok, lines = control_verdict(od); (od / "control.md").write_text("\n".join(f"- {ln}" for ln in lines) + "\n"); print("\n".join(lines)); sys.exit(0 if ok else 3)
    elif ph == "main":
        ok, lines = control_verdict(od)
        if not ok: print("stop: a control failed\n" + "\n".join(lines), file=sys.stderr); sys.exit(3)
        specs = [("loop", v, s) for v in VARS for s in SEEDS] + [("ceil", v, s) for v in VARS for s in SEEDS] + [("true", v, s) for v in VARS for s in SEEDS]
        run_specs(specs, workers, od, "main")
    else: report(od)
