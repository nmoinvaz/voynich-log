"""T1827: the controls, the Mac's reference restarts and the checks. Plan: results/t1827/plan.md.

Usage: t1827_checks.py STEP   (python3.14 -B -s)
  build      both solvers into dl/t1827_stage/bin
  controls   P1, N1, N2                        -> results/t1827/controls.json
  seed       the seed of the timed restart
  reference  the timed restarts on this machine, through t1820_window.solve
  mac        this machine's part of C4
  compare    C1 to C4 and the timings          -> rates.csv, machines.csv, checks.json"""
import csv, hashlib, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results/t1827"
DL = Path.home() / "Source/voynich-log/dl"
DATA, STAGE = DL / "t1820_window", DL / "t1827_stage"
MACHINES = [f"voynich-sprite{i}" for i in range(1, 5)] + ["dh370-fedora"]
KEYS = ("one", "two")
PROBLEM, WORDS = "latin-control-B", 18746
FILES = 480


def window():
    """t1820_window; modules it pulls in read argv on import."""
    argv, sys.argv = sys.argv, sys.argv[:1]
    sys.path.insert(0, str(HERE))
    import t1820_window
    sys.argv = argv
    return t1820_window


def said(path):
    """A report or a record file as {first word of a line: the rest}."""
    return dict((ln.split(" ", 1) + [""])[:2] for ln in path.read_text(encoding="utf-8").splitlines() if ln)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def build():
    for c in ("gibbs_t1801", "gibbs_t1818"):
        subprocess.run(["nice", "-n", "10", "cargo", "build", "-q", "--release", "-j2", "--locked", "--manifest-path", str(ROOT / c / "Cargo.toml")],
                       env=dict(os.environ, CARGO_TARGET_DIR=str(STAGE / "target")), check=True)
        (STAGE / "bin").mkdir(parents=True, exist_ok=True)
        shutil.copy2(STAGE / "target/release" / c, STAGE / "bin" / c)
        print(c, sha(STAGE / "bin" / c), flush=True)


def controls():
    w = window()
    with open(ROOT / "results/t1820/dry.csv", encoding="utf-8", newline="") as f:
        dry = {r["key"]: r["joint"] for r in csv.DictReader(f) if r["kind"] == "control"}
    stage2 = " ".join(map(str, w.DRY["stage2"]))
    joints = {k: [] for k in KEYS}
    for r in range(w.DRY["restarts"]):
        out = STAGE / f"p1/restart{r}"
        subprocess.run(["bash", str(HERE / "t1827_timing.sh"), str(out), str(DATA / "dry/problems" / f"{PROBLEM}.txt"),
                        str(STAGE / "bin"), str(w.G.restart_seed(PROBLEM, w.SEED, r)), stage2], check=True)
        for k in KEYS:
            joints[k].append(float(said(out / f"{k}.report")["joint"]))
    p1 = {k: dict(joints=joints[k], best=str(max(joints[k])), dry_csv=dry[k], equal=str(max(joints[k])) == dry[k]) for k in KEYS}
    n2 = {k: dict(restart0=str(joints[k][0]), restart1=str(joints[k][1]), unequal=str(joints[k][0]) != str(joints[k][1])) for k in KEYS}
    # N1: one byte of one staged file changed
    n1 = STAGE / "n1"
    n1.mkdir(parents=True, exist_ok=True)
    line = (ROOT / "results/t1820/problems.sha256").read_text().splitlines()[0]
    name = line.split("  ")[1]
    body = bytearray((DATA / "problems" / name).read_bytes())
    body[0] ^= 1
    (n1 / name).write_bytes(bytes(body))
    got = subprocess.run(["shasum", "-a", "256", "-c", "-"], input=line + "\n", cwd=n1, capture_output=True, text=True)
    named = f"{name}: FAILED" in got.stdout
    out = dict(P1=dict(passed=all(v["equal"] for v in p1.values()), keys=p1),
               N1=dict(passed=got.returncode != 0 and named, file=name, exit=got.returncode, named=named),
               N2=dict(passed=all(v["unequal"] for v in n2.values()), keys=n2))
    (RESULTS / "controls.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v["passed"] for k, v in out.items()}))
    if not all(v["passed"] for v in out.values()):
        raise SystemExit("control-failed")


def reference():
    w = window()
    a = SimpleNamespace(gibbs1=STAGE / "bin/gibbs_t1801", gibbs2=STAGE / "bin/gibbs_t1818")
    body = (DATA / "problems" / f"{PROBLEM}.txt").read_text(encoding="utf-8")
    out = STAGE / "ref"
    out.mkdir(parents=True, exist_ok=True)

    def one(key):
        report, joints, seconds = w.solve(a, body, PROBLEM, key, 1, w.STAGE2)
        (out / f"{key}.report").write_text(report, encoding="utf-8")
        print(f"{key}: joint {joints[0]} in {seconds:.0f} s wall", flush=True)

    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, KEYS))


def mac():
    ps = subprocess.run(["ps", "-eo", "args="], capture_output=True, text=True, check=True).stdout
    jobs = sum("t1820_window.py run" in ln for ln in ps.splitlines())
    STAGE.mkdir(parents=True, exist_ok=True)
    (STAGE / "mac.txt").write_text(f"runs_dir {int((DATA / 'runs').exists())}\nwindow_runs {jobs}\n")
    print((STAGE / "mac.txt").read_text(), end="")


def machine(m, ref):
    """One machine's record, its timed restarts and its checks; a check is None when it cannot be computed."""
    at = STAGE / "machines" / m
    rec, rates = dict(machine=m), []
    checks = dict(C1=None, C2=None, C3=None, C4=None)
    if (at / "bins.sha256").exists():
        bins = {Path(p).name: h for h, p in (ln.split() for ln in (at / "bins.sha256").read_text().splitlines())}
        checks["C1"] = sorted(bins) == ["gibbs_t1801", "gibbs_t1818"]
        rec.update(rustc=(at / "rustc.txt").read_text().strip(), gibbs_t1801_sha256=bins.get("gibbs_t1801", ""),
                   gibbs_t1818_sha256=bins.get("gibbs_t1818", ""))
    if (at / "hash.txt").exists():
        h = said(at / "hash.txt")
        checks["C2"] = h["exit"] == "0" and int(h["ok"]) == FILES and int(h["files"]) == FILES
        rec.update(hash_tool=h["tool"], hash_exit=h["exit"], hash_ok=h["ok"], files=h["files"].strip())
    if (at / "out/machine.txt").exists() and (at / "after.txt").exists():
        before, after = said(at / "out/machine.txt"), said(at / "after.txt")
        checks["C4"] = (before["solvers_before"] == "0" and after["runs_dirs"].strip() == "0"
                        and after["reports"].split() == ["./out/one.report", "./out/two.report"])
        rec.update(nproc=before["nproc"], load1=before["load1"], solvers_before=before["solvers_before"],
                   runs_dirs=after["runs_dirs"].strip())
    for key in KEYS:
        report, time = at / f"out/{key}.report", at / f"out/{key}.time"
        if not (report.exists() and time.exists() and time.read_text().split() and "joint" in said(report)):
            continue
        user, system, wall = map(float, time.read_text().split())
        joint, want = str(float(said(report)["joint"])), str(float(said(ref / f"{key}.report")["joint"]))
        rates.append(dict(machine=m, key=key, run_id=f"control-latin-{key}-B", problem=PROBLEM, words=WORDS,
                          cpu_s=round(user + system, 3), wall_s=wall, joint=joint, mac_joint=want,
                          joint_match=int(joint == want), report_identical=int(sha(report) == sha(ref / f"{key}.report")),
                          report_sha256=sha(report)))
    if len(rates) == len(KEYS):
        checks["C3"] = all(r["joint_match"] for r in rates)
    return rec, rates, checks


def compare():
    ref = STAGE / "ref"
    got = {m: machine(m, ref) for m in MACHINES}
    table(RESULTS / "rates.csv", [r for m in MACHINES for r in got[m][1]])
    cols = ("machine", "nproc", "load1", "rustc", "gibbs_t1801_sha256", "gibbs_t1818_sha256", "hash_tool", "hash_exit", "hash_ok",
            "files", "solvers_before", "runs_dirs")
    table(RESULTS / "machines.csv", [{c: got[m][0].get(c, "") for c in cols} for m in MACHINES])
    here = said(STAGE / "mac.txt")
    per = {m: got[m][2] for m in MACHINES}
    passes = {m: [per[m][c] for c in ("C1", "C2", "C3")] for m in MACHINES}
    c4 = [here["runs_dir"] == "0" and here["window_runs"] == "0"] + [per[m]["C4"] for m in MACHINES]
    control = json.loads((RESULTS / "controls.json").read_text())
    good = [m for m in MACHINES if all(passes[m])]
    failed = [m for m in MACHINES if False in passes[m]]
    if not all(v["passed"] for v in control.values()):
        verdict = "control-failed"
    elif False in c4:
        verdict = "refuted"
    elif len(good) == len(MACHINES) and all(c4):
        verdict = "supported"
    elif any(None in passes[m] for m in MACHINES) and not failed or None in c4:
        verdict = "undecided"
    else:
        verdict = "mixed" if good else "refuted"
    out = dict(verdict=verdict, machines=per, mac_C4=c4[0], passing=good,
               mac_report_sha256={k: sha(ref / f"{k}.report") for k in KEYS})
    (RESULTS / "checks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "seed":
        w = window()
        print(w.G.restart_seed(PROBLEM, w.SEED, 0))
    else:
        dict(build=build, controls=controls, reference=reference, mac=mac, compare=compare)[step]()
