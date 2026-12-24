"""T1794: self-test, gate and manuscript runs of the untuned copying-plus-junction scribe; see results/t1794/plan.md.
Usage: python3.14 -B -s scripts/t1794_run.py selftest|gate|manuscript OUTDIR"""
import concurrent.futures, json, os, sys
from pathlib import Path
ARGS = sys.argv[1:]  # copyjunction overwrites sys.argv on import
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1792_run as P  # noqa: E402
C, SENS, HASH_SEEDS = P.C, P.SENS, P.HASH_SEEDS

MODELS = {"copying": (0, 1), "combined": (2, 1), "junction": (2, 0)}
TARGETS = {"combined": (2, 1), "copying": (0, 1)}
PLANTED = {"combined": "supported", "copying": "refuted"}
GATE_SEEDS = (98, 100)
SECTIONS = ("B", "A")
ALL = P.ALL


def reading(m):
    if m["combined"] <= m["copying"] - 2: return "supported"
    return "refuted" if m["combined"] >= m["copying"] else "undecided"


def overall(readings):
    return readings[0] if len(set(readings)) == 1 else "undecided"


def missed_traits(count):
    return sorted(k for k, n in count.items() if n >= 3)


def run_section(pool, name, targets):
    """targets: {label: (cell, seed)} for planted texts, or {"manuscript": None}."""
    planted = "manuscript" not in targets
    wanted = [(cell, s) for cell in MODELS.values() for s in C.TEST_SEEDS] + (list(targets.values()) if planted else [])
    texts = dict(pool.map(P.score_text, [(name, cell, s) for cell, s in wanted]))
    sens = P.sens_values(name, wanted)
    hashseed = os.environ.get("PYTHONHASHSEED")
    if hashseed in {str(k) for k in HASH_SEEDS}:
        assert all(sens[int(hashseed)][P.tid(*x)] == texts[P.tid(*x)]["traits"][SENS] for x in wanted), "sens replay differs"

    out = {}
    for label, text in targets.items():
        t = (texts[P.tid(*text)]["traits"] if planted else
             {**{f"s79:{k}": None for k in C.INT[name]}, **C.test_traits(P.section(name).V)})
        by_seed = {}
        for k0 in HASH_SEEDS:
            tk = {**t, SENS: sens[k0][P.tid(*text)]} if planted else t
            count = {}
            for model, cell in MODELS.items():
                runs = [{**texts[P.tid(cell, s)]["traits"], SENS: sens[k0][P.tid(cell, s)]} for s in C.TEST_SEEDS]
                count[model] = {k: sum(P.missed(k, r[k], tk, name, planted) for r in runs) for k in ALL}
            held = {m: missed_traits(n) for m, n in count.items()}
            m = {model: len(v) for model, v in held.items()}
            by_seed[k0] = dict(M=m, reading=reading(m), missed=held, missed_seeds_of_5=count,
                               fixed=sorted(set(held["copying"]) - set(held["combined"])),
                               broken=sorted(set(held["combined"]) - set(held["copying"])))
        target = {**t, SENS: sens[0][P.tid(*text)]} if planted else t
        out[label] = dict(M=by_seed[0]["M"], reading=by_seed[0]["reading"],
                          readings_by_hash_seed=[by_seed[k]["reading"] for k in HASH_SEEDS], target=target,
                          undefined_target=[k for k in ALL if target[k] is None and (planted or not k.startswith("s79:"))],
                          by_hash_seed=by_seed)
        r = out[label]
        print(name, label, "M", r["M"], r["reading"], "by hash seed", r["readings_by_hash_seed"], flush=True)

    for key, text in texts.items():  # the parent's own sens depends on its hash seed
        text["traits"][SENS] = sens[0][key]
    return dict(targets=out, sens_by_hash_seed=sens, texts=dict(sorted(texts.items())))


def gate(pool):
    targets = {f"{label},{seed}": (cell, seed) for label, cell in TARGETS.items() for seed in GATE_SEEDS}
    sections = {name: run_section(pool, name, targets) for name in SECTIONS}
    bars = {f"{name},{key}": all(v == PLANTED[key.split(",")[0]] for v in r["readings_by_hash_seed"])
            for name in SECTIONS for key, r in sections[name]["targets"].items()}
    assert len(bars) == 8
    return dict(passed=all(bars.values()), bars=bars, sections=sections)


def manuscript(pool):
    sections = {name: run_section(pool, name, {"manuscript": None}) for name in SECTIONS}
    seen = [overall([sections[n]["targets"]["manuscript"]["readings_by_hash_seed"][i] for n in SECTIONS])
            for i in range(len(HASH_SEEDS))]
    return dict(verdict=overall(seen), verdicts_by_hash_seed=seen, sections=sections)


def self_test():
    assert len(ALL) == 26 == len(set(ALL)) and sorted(C.TUNE + C.TEST) == sorted(ALL)
    assert reading(dict(combined=1, copying=3)) == "supported"
    assert reading(dict(combined=3, copying=3)) == "refuted"
    assert reading(dict(combined=4, copying=3)) == "refuted"
    assert reading(dict(combined=2, copying=3)) == "undecided"
    assert overall(["supported", "supported"]) == "supported" and overall(["refuted", "refuted"]) == "refuted"
    assert overall(["supported", "refuted"]) == "undecided"
    assert missed_traits({"a": 3, "b": 2, "c": 5}) == ["a", "c"]
    assert P.missed("G", 1, dict(G=None), "B", True) and P.missed("G", None, dict(G=1), "B", False)
    assert not P.missed("S", .25, dict(S=.9), "B", False) and P.missed("S", .24, dict(S=.1), "B", False)
    k = "s79:longueur_moyenne"
    a, b = C.INT["B"]["longueur_moyenne"]
    assert not P.missed(k, a, {k: None}, "B", False) and P.missed(k, b + 1, {k: None}, "B", False)
    assert not P.missed(k, 9, {k: 9}, "B", True) and P.missed(k, a, {k: 9}, "B", True)
    for name in ("A", "B"):
        C.self_test(P.section(name))
        print("copyjunction.self_test", name, "passed")
    print("rule checks passed")


def main():
    step, out = ARGS[0], Path(ARGS[1])
    out.mkdir(parents=True, exist_ok=True)
    if step == "selftest": return self_test()
    if step == "manuscript":
        if not json.loads((HERE.parent / "results/t1794/gate.json").read_text())["passed"]:
            sys.exit("gate not passed: no model is held against the manuscript")
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        result = {"gate": gate, "manuscript": manuscript}[step](pool)
    (out / f"{step}.json").write_text(json.dumps(P.rounded(result), indent=1) + "\n")
    print({k: result[k] for k in ("passed", "bars", "verdict", "verdicts_by_hash_seed") if k in result})


if __name__ == "__main__":
    main()
