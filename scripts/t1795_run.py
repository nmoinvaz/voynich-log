"""T1795: self-test, gate and manuscript runs of the edge-tuned copying-plus-junction scribe; see results/t1795/plan.md.
Usage: python3.14 -B -s scripts/t1795_run.py selftest|gate|manuscript OUTDIR"""
import concurrent.futures, json, os, sys
from pathlib import Path
ARGS = sys.argv[1:]  # copyjunction overwrites sys.argv on import
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import copyjunction_edge_forecast as F  # noqa: E402
import t1792_run as P  # noqa: E402
import t1794_run as R  # noqa: E402
C, SC, SENS, HASH_SEEDS, REST = P.C, F.SC, P.SENS, P.HASH_SEEDS, F.REST

COPYING = (0, 1)
TARGETS = {"combined": (1, 1), "copying": (0, 1)}
PLANTED = {"combined": "supported", "copying": "refuted"}
PLANTED_BETA = 1
GATE_SEEDS = (98, 100)
SECTIONS = ("B", "A")


def pick(job):
    name, edge = job
    return F.pick_beta(P.section(name), edge)


def run_section(pool, name, targets):
    """targets: {label: (cell, seed)} for planted texts, or {"manuscript": None}."""
    planted = "manuscript" not in targets
    wanted = list(targets.values()) if planted else []
    texts = dict(pool.map(P.score_text, [(name, cell, s) for cell, s in wanted]))
    if planted:
        values = {label: texts[P.tid(*text)]["traits"] for label, text in targets.items()}
    else:
        values = {"manuscript": {**{f"s79:{k}": None for k in C.INT[name]}, **C.test_traits(P.section(name).V)}}
    picked = dict(zip(values, pool.map(pick, [(name, t["sc:edge"]) for t in values.values()])))

    cells = {label: {"copying": COPYING, "combined": (beta, 1)} for label, (beta, _) in picked.items()}
    runs = dict.fromkeys((cell, s) for m in cells.values() for cell in m.values() for s in C.TEST_SEEDS)
    texts.update(pool.map(P.score_text, [(name, cell, s) for cell, s in runs]))
    wanted = list(dict.fromkeys(wanted + list(runs)))
    sens = P.sens_values(name, wanted)
    hashseed = os.environ.get("PYTHONHASHSEED")
    if hashseed in {str(k) for k in HASH_SEEDS}:
        assert all(sens[int(hashseed)][P.tid(*x)] == texts[P.tid(*x)]["traits"][SENS] for x in wanted), "sens replay differs"

    out = {}
    for label, t in values.items():
        beta, edge_by_beta = picked[label]
        by_seed = {}
        for k0 in HASH_SEEDS:
            tk = {**t, SENS: sens[k0][P.tid(*targets[label])]} if planted else t
            count = {}
            for model, cell in cells[label].items():
                seen = [{**texts[P.tid(cell, s)]["traits"], SENS: sens[k0][P.tid(cell, s)]} for s in C.TEST_SEEDS]
                count[model] = {k: sum(P.missed(k, r[k], tk, name, planted) for r in seen) for k in REST}
            held = {m: R.missed_traits(n) for m, n in count.items()}
            m = {model: len(v) for model, v in held.items()}
            by_seed[k0] = dict(M=m, reading=R.reading(m), missed=held, missed_seeds_of_5=count,
                               fixed=sorted(set(held["copying"]) - set(held["combined"])),
                               broken=sorted(set(held["combined"]) - set(held["copying"])))
        target = {**t, SENS: sens[0][P.tid(*targets[label])]} if planted else t
        out[label] = dict(beta=beta, edge_target=t["sc:edge"], edge_by_beta={str(b): v for b, v in edge_by_beta.items()},
                          M=by_seed[0]["M"], reading=by_seed[0]["reading"],
                          readings_by_hash_seed=[by_seed[k]["reading"] for k in HASH_SEEDS], target=target,
                          undefined_target=[k for k in REST if target[k] is None and (planted or not k.startswith("s79:"))],
                          by_hash_seed=by_seed)
        r = out[label]
        print(name, label, "beta", r["beta"], "M", r["M"], r["reading"], "by hash seed", r["readings_by_hash_seed"],
              flush=True)

    for key, text in texts.items():  # the parent's own sens depends on its hash seed
        text["traits"][SENS] = sens[0][key]
    return dict(targets=out, sens_by_hash_seed=sens, texts=dict(sorted(texts.items())))


def control_passes(label, r):
    ok = all(v == PLANTED[label] for v in r["readings_by_hash_seed"])
    return ok and (label != "combined" or r["beta"] == PLANTED_BETA)


def gate(pool):
    targets = {f"{label},{seed}": (cell, seed) for label, cell in TARGETS.items() for seed in GATE_SEEDS}
    sections = {name: run_section(pool, name, targets) for name in SECTIONS}
    bars = {f"{name},{key}": control_passes(key.split(",")[0], r)
            for name in SECTIONS for key, r in sections[name]["targets"].items()}
    assert len(bars) == 8
    return dict(passed=all(bars.values()), bars=bars, sections=sections)


def manuscript(pool):
    sections = {name: run_section(pool, name, {"manuscript": None}) for name in SECTIONS}
    seen = [R.overall([sections[n]["targets"]["manuscript"]["readings_by_hash_seed"][i] for n in SECTIONS])
            for i in range(len(HASH_SEEDS))]
    return dict(verdict=R.overall(seen), verdicts_by_hash_seed=seen, sections=sections)


def pick_rule_test():
    """pick_beta on stub texts whose edge excess is a chosen function of beta."""
    class Stub:
        def __init__(self, edge): self.edge = edge
        def write(self, beta, c, seed): return self.edge(beta) + (seed - 2) * .01
    real = SC.edge, F.C.glyph_pages
    SC.edge, F.C.glyph_pages = lambda x: x, lambda x: x
    try:
        assert F.pick_beta(Stub(lambda b: b), 1.1)[0] == 1
        assert F.pick_beta(Stub(lambda b: b), 1.125)[0] == 1
        assert F.pick_beta(Stub(lambda b: b), 9)[0] == 2
        assert F.pick_beta(Stub(lambda b: b), 1.1)[1][1] == 1
    finally:
        SC.edge, F.C.glyph_pages = real


def self_test():
    assert F.BETAS == (.25, .5, .75, 1, 1.25, 1.5, 2) and C.FIT_SEEDS == (1, 2, 3) and C.TEST_SEEDS == (11, 12, 13, 14, 15)
    assert len(REST) == 25 == len(set(REST)) and sorted(REST + ["sc:edge"]) == sorted(C.TUNE + C.TEST)
    assert R.reading(dict(combined=1, copying=3)) == "supported"
    assert R.reading(dict(combined=3, copying=3)) == "refuted"
    assert R.reading(dict(combined=2, copying=3)) == "undecided"
    assert R.overall(["supported", "supported"]) == "supported" and R.overall(["supported", "refuted"]) == "undecided"
    assert R.missed_traits({"a": 3, "b": 2, "c": 5}) == ["a", "c"]
    good = dict(readings_by_hash_seed=["supported"] * 5, beta=1)
    assert control_passes("combined", good) and not control_passes("combined", {**good, "beta": 1.25})
    assert not control_passes("combined", {**good, "readings_by_hash_seed": ["supported"] * 4 + ["undecided"]})
    assert control_passes("copying", dict(readings_by_hash_seed=["refuted"] * 5, beta=.25))
    pick_rule_test()
    for name in ("A", "B"):
        C.self_test(P.section(name))
        print("copyjunction.self_test", name, "passed")
    print("rule checks passed")


def main():
    step, out = ARGS[0], Path(ARGS[1])
    out.mkdir(parents=True, exist_ok=True)
    if step == "selftest": return self_test()
    if step == "manuscript":
        if not json.loads((HERE.parent / "results/t1795/gate.json").read_text())["passed"]:
            sys.exit("gate not passed: no model is held against the manuscript")
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        result = {"gate": gate, "manuscript": manuscript}[step](pool)
    (out / f"{step}.json").write_text(json.dumps(P.rounded(result), indent=1) + "\n")
    print({k: result[k] for k in ("passed", "bars", "verdict", "verdicts_by_hash_seed") if k in result})


if __name__ == "__main__":
    main()
