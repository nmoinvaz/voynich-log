"""T1792: self-test, gate and manuscript runs of the copying-plus-junction scribe; see results/t1792/plan.md.
Usage: python3.14 -B -s scripts/t1792_run.py selftest|gate|manuscript OUTDIR"""
import concurrent.futures, functools, hashlib, json, os, subprocess, sys
from pathlib import Path
ARGS = sys.argv[1:]  # copyjunction overwrites sys.argv on import
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import copyjunction as C  # noqa: E402

SENS = "s79:sens_ordre_des_mots_ecart"
HASH_SEEDS = (0, 1, 2, 3, 4)
GATE_SEED = 98
GATE = {"combined": (2, 1), "copying": (0, 1), "junction": (2, 0)}
CELLS = [(b, c) for b in C.BETAS for c in C.COPIES if (b, c) != (0, 0)]
ALL = [k for keys in C.FAMILIES.values() for k in keys]
FAMILY = {"combined": lambda b, c: b > 0 and c > 0, "copying": lambda b, c: b == 0, "junction": lambda b, c: c == 0}


@functools.cache
def modules():
    return C.setup()


@functools.cache
def section(name):
    return C.Section(modules(), name)


def tid(cell, seed):
    return f"{cell[0]},{cell[1]},{seed}"


def score_text(job):
    name, cell, seed = job
    sec = section(name)
    pages = sec.write(*cell, seed)
    return tid(cell, seed), dict(sha256=hashlib.sha256(json.dumps(pages).encode()).hexdigest(), traits=sec.traits(pages))


def sens_values(name, texts):
    """sens_ordre of each (cell, seed) under each hash seed, from child processes."""
    def child(k):
        p = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1792_sens.py")], input=json.dumps([name, texts]),
                           env={**os.environ, "PYTHONHASHSEED": str(k)}, capture_output=True, text=True)
        if p.returncode: raise RuntimeError(p.stderr[-2000:])
        return json.loads(p.stdout)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        return dict(zip(HASH_SEEDS, pool.map(child, HASH_SEEDS)))


def missed(k, v, t, sec, planted):
    if t[k] is None and (planted or not k.startswith("s79:")): return True
    return not C.match(k, v, t[k], sec, planted)


def pick(fit):
    return {m: min((cell for cell in CELLS if ok(*cell)), key=lambda cell: (fit[cell], cell)) for m, ok in FAMILY.items()}


def verdict(m):
    best = min(m["copying"], m["junction"])
    return "supported" if m["combined"] <= best - 2 else "refuted" if m["combined"] >= best else "undecided"


def rounded(x):
    if isinstance(x, float): return round(x, 9)
    if isinstance(x, dict): return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [rounded(v) for v in x]
    return x


def run_section(pool, name, targets):
    """targets: {label: (cell, seed)} for planted texts, or {"manuscript": None}."""
    planted = "manuscript" not in targets
    texts = {}

    def write(wanted):
        new = [(name, c, s) for c, s in dict.fromkeys(wanted) if tid(c, s) not in texts]
        texts.update(pool.map(score_text, new))

    write([(cell, s) for cell in CELLS for s in C.FIT_SEEDS])
    if planted:
        write(targets.values())
        values = {label: texts[tid(*text)]["traits"] for label, text in targets.items()}
    else:
        values = {"manuscript": {**{f"s79:{k}": None for k in C.INT[name]}, **C.test_traits(section(name).V)}}
    out = {}
    for label, t in values.items():
        fit = {cell: sum(sum(missed(k, texts[tid(cell, s)]["traits"][k], t, name, planted) for k in C.TUNE)
                         for s in C.FIT_SEEDS) / len(C.FIT_SEEDS) for cell in CELLS}
        out[label] = dict(fit=fit, chosen=pick(fit))
    write([(cell, s) for r in out.values() for cell in r["chosen"].values() for s in C.TEST_SEEDS])

    wanted = [(cell, s) for r in out.values() for cell in r["chosen"].values() for s in C.TEST_SEEDS]
    wanted = list(dict.fromkeys(wanted + (list(targets.values()) if planted else [])))
    sens = sens_values(name, wanted)
    if os.environ.get("PYTHONHASHSEED") == "0":
        assert all(sens[0][tid(*x)] == texts[tid(*x)]["traits"][SENS] for x in wanted), "sens replay differs"

    for label, t in values.items():
        r = out[label]
        by_seed = {}
        for k0 in HASH_SEEDS:
            tk = {**t, SENS: sens[k0][tid(*targets[label])]} if planted else t
            count = {}
            for model, cell in r["chosen"].items():
                runs = []
                for s in C.TEST_SEEDS:
                    traits = {**texts[tid(cell, s)]["traits"], SENS: sens[k0][tid(cell, s)]}
                    runs.append({k: missed(k, traits[k], tk, name, planted) for k in ALL})
                count[model] = {k: sum(x[k] for x in runs) for k in ALL}
            held = {m: sorted(k for k in C.TEST if n[k] >= 3) for m, n in count.items()}
            m = {model: len(v) for model, v in held.items()}
            by_seed[k0] = dict(held_out_missed=held, M=m, verdict=verdict(m), missed_seeds_of_5=count)
        r["by_hash_seed"] = by_seed
        r["M"], r["verdict"] = by_seed[0]["M"], by_seed[0]["verdict"]
        r["verdicts_by_hash_seed"] = [by_seed[k]["verdict"] for k in HASH_SEEDS]
        r["target"] = {**t, SENS: sens[0][tid(*targets[label])]} if planted else t
        r["undefined_target"] = [k for k in ALL if r["target"][k] is None and (planted or not k.startswith("s79:"))]
        r["fit"] = {f"{b},{c}": v for (b, c), v in r["fit"].items()}
        print(name, label, r["chosen"], r["M"], r["verdicts_by_hash_seed"], flush=True)

    for key, text in texts.items():  # the parent's own sens depends on its hash seed
        if key in sens[0]: text["traits"][SENS] = sens[0][key]
        else: del text["traits"][SENS]
    return dict(targets=out, sens_by_hash_seed=sens, texts=dict(sorted(texts.items())))


def gate_passes(targets):
    ok = {"combined": lambda v: v == "supported", "copying": lambda v: v != "supported",
          "junction": lambda v: v != "supported"}
    return {label: all(f(v) for v in targets[label]["verdicts_by_hash_seed"]) for label, f in ok.items()}


def self_test():
    assert len(CELLS) == 20 and len(ALL) == 26 and sorted(C.TUNE + C.TEST) == sorted(ALL) and len(C.TEST) == 13
    assert SENS in C.TEST
    assert verdict(dict(combined=1, copying=3, junction=5)) == "supported"
    assert verdict(dict(combined=3, copying=3, junction=5)) == "refuted"
    assert verdict(dict(combined=2, copying=3, junction=5)) == "undecided"
    flat = pick({cell: 0 for cell in CELLS})
    assert flat == {"combined": (.5, .5), "copying": (0, .5), "junction": (.5, 0)}
    assert missed("G", 1, dict(G=None), "B", True) and missed("G", None, dict(G=1), "B", False)
    assert not missed("G", 1, dict(G=1), "B", False)
    k = "s79:longueur_moyenne"
    a, b = C.INT["B"]["longueur_moyenne"]
    assert not missed(k, a, {k: None}, "B", False) and missed(k, b + 1, {k: None}, "B", False)
    assert not missed(k, 9, {k: 9}, "B", True) and missed(k, a, {k: 9}, "B", True)
    for name in ("A", "B"):
        C.self_test(section(name))
        print("copyjunction.self_test", name, "passed")
    print("rule checks passed")


def main():
    step, out = ARGS[0], Path(ARGS[1])
    out.mkdir(parents=True, exist_ok=True)
    if step == "selftest": return self_test()
    if step == "manuscript":
        gate = json.loads((HERE.parent / "results/t1792/gate.json").read_text())
        if not gate["passed"]: sys.exit("gate not passed: no model is held against the manuscript")
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        if step == "gate":
            planted = {label: (cell, GATE_SEED) for label, cell in GATE.items()}
            sections = {name: run_section(pool, name, planted) for name in ("B", "A")}
            bars = gate_passes(sections["B"]["targets"])
            result = dict(passed=all(bars.values()), bars=bars, bars_A=gate_passes(sections["A"]["targets"]))
        elif step == "manuscript":
            sections = {name: run_section(pool, name, {"manuscript": None}) for name in ("B", "A")}
            seen = sections["B"]["targets"]["manuscript"]["verdicts_by_hash_seed"]
            result = dict(verdict=seen[0] if len(set(seen)) == 1 else "undecided")
        else:
            sys.exit(f"unknown step {step}")
    result.update(tune=C.TUNE, test=C.TEST, sections=sections)
    (out / f"{step}.json").write_text(json.dumps(rounded(result), indent=1) + "\n")
    print({k: result[k] for k in ("passed", "bars", "bars_A", "verdict") if k in result})


if __name__ == "__main__":
    main()
