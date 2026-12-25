"""T1800's three checks on solver_obj (results/t1800/plan.md): T580 tune cell, mdl seed 0. No Voynich text.

Usage (env as t844_run.py, VOYNICH_ANNEAL the solver_obj binary, T1800_REF the solver_t844 binary):
  t1800_check.py REPO BIBLES WORK DL OUTDIR inputs|check1|check2|check3|report [SPEEDFILE]"""
import hashlib, json, os, statistics, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import objective_forecast as F  # noqa: E402
import t1800_run as W  # noqa: E402

R, S, O, H, L = W.R, W.S, W.O, W.H, W.L
TEXT, SEED, RESTARTS, SHORT, LONG, ROUNDS = "t580", 0, 4, 20_000, 200_000, 5
TEMPER = (8, 10000, 1.5)
CONFIGS = dict(plain=(None, None), temper=(None, TEMPER), joint=(0.1, TEMPER))  # joint share, temper
VARIANTS = ("none",) + W.NAMES
OLD, NEW = os.environ["T1800_REF"], os.environ["VOYNICH_ANNEAL"]


class Cell:
    def __init__(self):
        repo, bib, dl = H.ARGS
        tw, truth, gwords, words, self.seq, tid = R.prepare(TEXT, SEED)
        self.lm = O.lm_from(R.bible_letters(bib, "Latin", "tail"))
        self.of, self.cands = L.lattice(gwords, words, self.seq, tid, True)

    def body(self, config, variant, moves):
        S.RESTARTS, S.MOVES = RESTARTS, moves
        tail = "" if config == "nolattice" else W.with_tail(self.of, self.cands, *CONFIGS[config], None if variant == "none" else variant)
        return W.body(TEXT, SEED, self.seq, self.lm, tail)

    def close(self):
        if hasattr(self.lm, "lpf"):
            os.unlink(self.lm.lpf)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def moved(out, ntypes):
    return sum(c != 0 for c in W.parse(out, ntypes)[2])


def inputs(od, cell):
    """Hashes of what the solver reads, the letter model's temporary path replaced."""
    hashes = {}
    for config in (*CONFIGS, "nolattice"):
        body = cell.body(config, "none", LONG)
        hashes[config] = sha(body.replace(cell.lm.lpf, "LPFILE").encode())
    hashes["lpfile"] = sha(Path(cell.lm.lpf).read_bytes())
    print(json.dumps(dict(units=len(cell.seq), word_types=len(cell.cands), sha256=hashes), sort_keys=True))


def check1(od, cell):
    (od / "check1").mkdir(exist_ok=True)
    rows = []
    for config in (*CONFIGS, "nolattice"):
        old = W.run(OLD, cell.body(config, "none", SHORT))
        (od / "check1" / f"{config}.t844.out").write_bytes(old["out"])
        for variant in ("none",) if config == "nolattice" else ("none", "current"):
            got = W.run(NEW, cell.body(config, variant, SHORT))
            (od / "check1" / f"{config}.{variant}.out").write_bytes(got["out"])
            rows.append(dict(config=config, variant=variant, bytes=len(got["out"]), sha256=sha(got["out"]), t844_sha256=sha(old["out"]),
                             identical=got["out"] == old["out"], reported=got["reported"],
                             types_moved=0 if config == "nolattice" else moved(got["out"], len(cell.cands))))
            print(rows[-1], flush=True)
    ok = all(r["identical"] for r in rows)
    (od / "check1.json").write_text(json.dumps(dict(restarts=RESTARTS, moves=SHORT, passed=ok, rows=rows), indent=1) + "\n")
    return ok


def check2(od, cell):
    (od / "check2").mkdir(exist_ok=True)
    rows = []
    for config in CONFIGS:
        for name in W.NAMES:
            got = W.run(NEW, cell.body(config, name, LONG))
            (od / "check2" / f"{config}.{name}.out").write_bytes(got["out"])
            per, K, choice = W.parse(got["out"], len(cell.cands))
            t = F.terms(TEXT, SEED, K, choice)
            rep = got["reported"]
            rows.append(dict(config=config, name=name, reported=rep, term=t[name], rel=abs(rep - t[name]) / abs(t[name]),
                             per=per, per_letter=t["per_letter"], nearest_other=min(abs(rep - t[o]) / abs(t[o]) for o in W.NAMES if o != name),
                             types_moved=sum(c != 0 for c in choice), units=t["units"], windows=t["windows"]))
            print(rows[-1], flush=True)
    ok = all(r["rel"] <= 1e-6 for r in rows)
    (od / "check2.json").write_text(json.dumps(dict(restarts=RESTARTS, moves=LONG, passed=ok, rows=rows), indent=1) + "\n")
    return ok


def check3(od, cell, name):
    """Raw timings only; report() applies the plan's bars."""
    with open(od / name, "w") as f:
        for round_ in range(1, ROUNDS + 1):
            for config in CONFIGS:
                order = VARIANTS if round_ % 2 else VARIANTS[::-1]
                for variant in ("ref", *order, "ref2"):
                    old = variant in ("ref", "ref2")
                    for moves in (0, LONG):
                        got = W.run(OLD if old else NEW, cell.body(config, "none" if old else variant, moves))
                        row = dict(round=round_, config=config, variant=variant, moves=moves, cpu=got["cpu"], wall=got["wall"], sha256=sha(got["out"]))
                        f.write(json.dumps(row) + "\n")
                        f.flush()
                    print(round_, config, variant, f"cpu {got['cpu']:.2f} wall {got['wall']:.2f}", flush=True)
    return True


def speeds(path):
    """Median ratios over rounds per config: each variant against the round's two reference runs, and ref2 against ref."""
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    at = {(r["round"], r["config"], r["variant"], r["moves"]): r for r in rows}
    rounds = sorted({r["round"] for r in rows})
    out = []
    for config in CONFIGS:
        attempts = RESTARTS * LONG * (CONFIGS[config][1][0] if CONFIGS[config][1] else 1)
        start = {v: statistics.median(at[k, config, v, 0]["cpu"] for k in rounds) for v in ("ref", "ref2", *VARIANTS)}
        speed = dict(cpu=lambda k, v: attempts / (at[k, config, v, LONG]["cpu"] - start[v]),
                     with_startup=lambda k, v: attempts / at[k, config, v, LONG]["cpu"],
                     wall=lambda k, v: attempts / at[k, config, v, LONG]["wall"])
        aa = {m: statistics.median(s(k, "ref2") / s(k, "ref") for k in rounds) for m, s in speed.items()}
        ref_speed = statistics.median(speed["cpu"](k, v) for k in rounds for v in ("ref", "ref2"))
        for v in VARIANTS:
            each = {m: [s(k, v) / ((s(k, "ref") + s(k, "ref2")) / 2) for k in rounds] for m, s in speed.items()}
            out.append(dict(config=config, variant=v, ratio=statistics.median(each["cpu"]), low=min(each["cpu"]), high=max(each["cpu"]),
                            with_startup=statistics.median(each["with_startup"]), wall=statistics.median(each["wall"]), rounds=each["cpu"],
                            moves_per_s=statistics.median(speed["cpu"](k, v) for k in rounds), ref_moves_per_s=ref_speed,
                            start_cpu=start[v], aa=aa["cpu"], aa_with_startup=aa["with_startup"], aa_wall=aa["wall"]))
    return out


def report(od, name):
    rows = speeds(od / name)
    quiet = all(.95 <= r["aa"] <= 1.05 for r in rows)
    ok = quiet and all(.85 <= r["ratio"] <= 1.15 for r in rows)
    (od / name.replace(".jsonl", ".json")).write_text(json.dumps(dict(restarts=RESTARTS, moves=LONG, rounds=ROUNDS, aa_within=quiet, passed=ok, rows=rows), indent=1) + "\n")
    print("| config | variant | ratio | low | high | with startup | wall | A/A | moves/s |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        print(f"| {r['config']} | {r['variant']} | {r['ratio']:.3f} | {r['low']:.3f} | {r['high']:.3f} | {r['with_startup']:.3f} | {r['wall']:.3f} | {r['aa']:.3f} | {r['moves_per_s']:,.0f} |")
    print("A/A within [0.95, 1.05]:", quiet, " check 3 passed:", ok)
    return ok


if __name__ == "__main__":
    a = sys.argv[1:]
    repo, bib, dl, od = (Path(a[i]).resolve() for i in (0, 1, 3, 4))
    H.ARGS = O.ARGS = (repo, bib, dl)
    mx.setup(str(repo), str(dl))
    od.mkdir(parents=True, exist_ok=True)
    phase = a[5]
    name = a[6] if len(a) > 6 else "check3.jsonl"
    if phase == "report":
        sys.exit(0 if report(od, name) else 3)
    cell = Cell()
    try:
        if phase == "inputs":
            inputs(od, cell)
            ok = True
        elif phase == "check3":
            ok = check3(od, cell, name)
        else:
            ok = dict(check1=check1, check2=check2)[phase](od, cell)
    finally:
        cell.close()
    sys.exit(0 if ok else 3)
