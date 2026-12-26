"""T1828: the controls on the Mac, the checks on the sprites, and the verdict. Plan: results/t1828/plan.md.

Usage (python3.14 -B -s):
  t1828_checks.py controls SCRATCH BIN     P1 and N1 to N4 -> results/t1828/controls.json (BIN holds Mac solver builds)
  t1828_checks.py sprite MACHINE...        C1 to C3, C5 to C7 -> dl/t1828_runs/checks/MACHINE.json
  t1828_checks.py match SCRATCH BIN MACHINE...   C4: each sprite's first finished dry run again on the Mac
  t1828_checks.py summary                  -> results/t1828/checks.json
SCRATCH is a new directory outside the repo."""
import csv, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1828_run as R  # noqa: E402
import t1828_fleet as F  # noqa: E402

RESULTS = HERE.parent / "results/t1828"
RAW = F.OUT / "checks"
SHARDS = range(1, 16)
MODE = ["--dry", "--only", "control"]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, sort_keys=True) + "\n")


def job(run_id):
    return next(r for r in R.table(R.RESULTS / "jobs.csv") if r["run_id"] == run_id)


def mac_dry(root, binaries, run_id):
    """One dry run on this Mac; returns its done file and what the runner said."""
    got = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1828_run.py"), "run", "--dry", "--shard", job(run_id)["shard"],
                          "--ids", run_id, "--root", str(root), "--dl", str(F.DL), "--problems", str(F.DL / "t1820_window/problems"),
                          "--bin", str(binaries)], capture_output=True, text=True, env=dict(os.environ, PYTHONHASHSEED="0"))
    assert got.returncode == 0, got.stdout + got.stderr
    return root / "dry/runs" / f"{run_id}.json", got.stdout


def stamp(path):
    return R.sha(path), path.stat().st_mtime_ns


def controls(scratch, binaries):
    with open(HERE.parent / "results/t1820/dry.csv", encoding="utf-8", newline="") as f:
        want = {r["key"]: r for r in csv.DictReader(f) if r["kind"] == "control"}
    out = {}

    p1, first = [], {}
    for key in ("one", "two"):
        run_id = f"control-latin-{key}-B"
        done, _ = mac_dry(scratch / "mac", binaries, run_id)
        again, _ = mac_dry(scratch / "mac-again", binaries, run_id)
        got = json.loads(done.read_text())
        first[key] = got
        for field in ("joint", "share", "accuracy"):
            p1.append(dict(run_id=run_id, value=field, got=str(got[field]), want=want[key][field], equal=str(got[field]) == want[key][field]))
        same = all(done.with_suffix(s).read_bytes() == again.with_suffix(s).read_bytes() for s in (".json", ".report"))
        p1.append(dict(run_id=run_id, value="second run byte-identical", equal=same))
    out["P1"] = dict(values=p1, passed=all(v["equal"] for v in p1))

    run_id = "control-latin-one-B"
    done = scratch / "mac/dry/runs" / f"{run_id}.json"
    before = stamp(done)
    _, said = mac_dry(scratch / "mac", binaries, run_id)
    kept = stamp(done) == before and f"skip {run_id}" in said

    whole = done.read_bytes()
    done.write_bytes(whole[:len(whole) // 2])
    _, said = mac_dry(scratch / "mac", binaries, run_id)
    aside = f"moved aside broken {done.name}" in said
    joint = json.loads(done.read_text())["joint"]
    out["N2"] = dict(moved_aside=aside, joint_equal=joint == first["one"]["joint"], passed=aside and joint == first["one"]["joint"])

    before = stamp(done)
    shutil.move(done, scratch / "moved-away.json")
    _, said = mac_dry(scratch / "mac", binaries, run_id)
    changed = stamp(done) != before and f"skip {run_id}" not in said
    out["N3"] = dict(untouched_run_reads_skipped=kept, moved_run_reads_computed=changed, passed=kept and changed)

    picked = [r for s in SHARDS for r in R.rows(s, "control")]
    every = [r for s in SHARDS for r in R.rows(s)]
    kinds = sorted({r["kind"] for r in picked})
    out["N4"] = dict(selected=len(picked), kinds=kinds, all_rows=len(every), passed=kinds == ["control"] and len(picked) == 80)

    n1 = scratch / "n1"
    lines = [ln for ln in F.MANIFEST.read_text().splitlines() if "  dl/bible/" in ln or "  dl/apicius/" in ln][:3]
    for ln in lines:
        name = ln.split("  ")[1]
        (n1 / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(F.DL.parent / name, n1 / name)
    (n1 / "manifest.sha256").write_text("".join(f"{ln}\n" for ln in lines))
    check = [sys.executable, "-B", "-s", str(HERE / "t1828_run.py"), "check", "--root", str(n1)]
    clean = subprocess.run(check, capture_output=True, text=True).returncode
    name = lines[0].split("  ")[1]
    data = bytearray((n1 / name).read_bytes())
    data[len(data) // 2] ^= 1
    (n1 / name).write_bytes(data)
    got = subprocess.run(check, capture_output=True, text=True)
    named = f"FAILED {name}" in got.stdout
    out["N1"] = dict(clean_exit=clean, changed_exit=got.returncode, names_file=named, passed=clean == 0 and got.returncode != 0 and named)

    write(RESULTS / "controls.json", out)
    for key in sorted(out):
        print(key, "pass" if out[key]["passed"] else "FAIL")
    sys.exit(0 if all(v["passed"] for v in out.values()) else 1)


def fleet(*args, env=None):
    got = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1828_fleet.py"), *args], capture_output=True, text=True,
                         env=dict(os.environ, **(env or {})))
    return dict(args=list(args), exit=got.returncode, out=got.stdout, err=got.stderr)


def states(m, mode):
    a = type("A", (), dict(machine=m, dry="--dry" in mode, only="control" if "--only" in mode else None))
    return F.status(a)


def listing(m):
    """name -> (sha256, mtime_ns) of every finished dry run file."""
    return {n: (s, t) for s, t, n in (ln.split() for ln in F.on(m, F.remote("finished", "--dry")).stdout.splitlines())}


def logs(m, shards):
    return {s: F.on(m, f"cat ~/t1828/dry/log/shard-{s}.log 2> /dev/null || true").stdout for s in shards}


def waits(m, what):
    F.on(m, F.remote("wait", f"--machine {m} --dry --only control {what}"), timeout=600)


def sprite(m):
    rec = dict(machine=m, started=time.strftime("%F %T"))

    def step(name, value):
        rec[name] = value
        write(RAW / f"{m}.json", rec)
        print(m, time.strftime("%T"), name, value["passed"], flush=True)

    kit = fleet("kit", m)
    step("C1", dict(log=kit, passed=kit["exit"] == 0))
    if kit["exit"]:
        return
    F.on(m, "cd ~/t1828 && if [ -e dry ]; then mv dry old-dry-$(date +%s); fi")

    now = states(m, [])
    want = next(int(r["runs"]) for r in R.table(R.RESULTS / "shards.csv") if r["machine"] == m)
    launch = fleet("launch", m, "--status")
    win = F.on(m, F.remote("finished")).stdout
    step("C6", dict(shards={str(s): v for s, v in now.items()}, left=sum(v[1] for v in now.values()), want=want, log=launch,
                    passed=sum(v[1] for v in now.values()) == want and not any(v[2] for v in now.values()) and not win))

    first = fleet("launch", m, *MODE, "--no-keeper")
    waits(m, "--done 1")
    killed = fleet("launch", m, *MODE, "--stop-shards")
    before, stopped = listing(m), states(m, MODE)
    again = fleet("launch", m, *MODE, env=dict(T1828_POLL="30"))
    done = len(before) // 2
    waits(m, f"--done {done + 1}")
    after, said = listing(m), logs(m, stopped)
    last = {s: text.rsplit("start shard", 1)[-1] for s, text in said.items()}
    finished = sorted(n[:-5] for n in before if n.endswith(".json"))
    skipped = [r for r in finished if any(f"skip {r}\n" in t for t in last.values())]
    kept = all(after[n] == before[n] for n in before)
    step("C2", dict(finished_before_kill=finished, skipped=skipped, files_unchanged=kept, logs=[first, killed, again],
                    stopped={str(s): v for s, v in stopped.items()},
                    passed=bool(finished) and skipped == finished and kept and not any(v[2] for v in stopped.values())))

    live = states(m, MODE)
    unfinished = [s for s, v in live.items() if v[1]]
    starts = {s: t.count("start shard") for s, t in logs(m, unfinished).items()}
    drop = fleet("launch", m, *MODE, "--stop-shards")
    value = None
    if unfinished:
        got = F.on(m, F.remote("wait", f"--machine {m} --dry --only control --started {' '.join(map(str, unfinished))} --timeout 180"),
                   timeout=200, check=False)
        more = {s: t.count("start shard") - starts[s] for s, t in logs(m, unfinished).items()}
        value = got.returncode == 0 and "killed" in drop["out"] and all(n >= 1 for n in more.values())
    keeper = F.OUT / "keeper" / f"{m}-dry.log"
    step("C3", dict(unfinished=unfinished, log=drop, keeper=keeper.read_text(), passed=value))

    while any(v[1] for v in states(m, MODE).values()):
        waits(m, f"--done {sum(sum(v[:2]) for v in states(m, MODE).values())}")
    subprocess.run(["wait-arriba", "log", "--existing", "-p", "finished$|gave up|cap reached", str(keeper), "--timeout", "10m"], check=True)

    got = fleet("collect", m, "--dry")
    remote = listing(m)
    here = {n: R.sha(F.OUT / "dry" / n) for n in remote if (F.OUT / "dry" / n).is_file()}
    step("C5", dict(files=len(remote), match=sum(here.get(n) == s for n, (s, _) in remote.items()), log=got,
                    hashes={n: s for n, (s, _) in remote.items()},
                    passed=got["exit"] == 0 and bool(remote) and here == {n: s for n, (s, _) in remote.items()}))

    end = states(m, MODE)
    procs = F.on(m, "pgrep -af '[g]ibbs_t18|[t]1828_run' || true").stdout
    win = F.on(m, F.remote("finished")).stdout
    started = sorted({ln.split()[0].rstrip(":") for t in logs(m, end).values() for ln in t.splitlines()
                      if ln.endswith("process seconds")})
    others = [r for r in started if not r.startswith("control-")]
    peaks = [int(ln.split()[-1]) for t in logs(m, end).values() for ln in t.splitlines() if "peak_rss_mb" in ln]
    step("C7", dict(runs_started=len(started), not_control=others, processes=procs, window_runs=win,
                    peak_rss_mb=max(peaks, default=None), finished=sum(v[0] for v in end.values()),
                    passed=not (others or procs or win or any(v[1] or v[2] for v in end.values()))))


def match(scratch, binaries, machines):
    for m in machines:
        rec = json.loads((RAW / f"{m}.json").read_text())
        times = listing(m)
        run_id = min((t, n[:-5]) for n, (_, t) in times.items() if n.endswith(".json"))[1]
        theirs = json.loads((F.OUT / "dry" / f"{run_id}.json").read_text())
        ours = json.loads(mac_dry(scratch / f"match-{m}", binaries, run_id)[0].read_text())
        fields = {k: theirs[k] == ours[k] for k in ("joint", "joints", "share", "accuracy")}
        rec["C4"] = dict(run_id=run_id, joint=theirs["joint"], mac_joint=ours["joint"], equal=fields, passed=all(fields.values()))
        write(RAW / f"{m}.json", rec)
        print(m, run_id, "C4", rec["C4"]["passed"])


def summary():
    controls_ok = all(v["passed"] for v in json.loads((RESULTS / "controls.json").read_text()).values())
    out = {}
    for i in range(1, 5):
        m = f"voynich-sprite{i}"
        rec = json.loads((RAW / f"{m}.json").read_text()) if (RAW / f"{m}.json").exists() else {}
        row = {}
        for c in (f"C{n}" for n in range(1, 8)):
            v = rec.get(c)
            row[c] = {k: v[k] for k in v if k not in ("log", "logs", "keeper", "hashes")} if v else None
        out[m] = row
    values = {m: [row[c] and row[c]["passed"] for c in row] for m, row in out.items()}
    passed = [m for m, v in values.items() if all(x is True for x in v)]
    failed = [m for m, v in values.items() if any(x is False for x in v)]
    across = [c for c in out["voynich-sprite1"] if all(out[m][c] and out[m][c]["passed"] is False for m in out)]
    verdict = ("control-failed" if not controls_ok else "supported" if len(passed) == 4 else "refuted" if across
               else "mixed" if failed else "undecided")
    write(RESULTS / "checks.json", dict(verdict=verdict, machines=out))
    print(verdict)
    for m, v in values.items():
        print(m, " ".join(f"C{i + 1}={'pass' if x else 'none' if x is None else 'FAIL'}" for i, x in enumerate(v)))


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "controls":
        controls(Path(args[0]).resolve(), Path(args[1]).resolve())
    elif cmd == "match":
        match(Path(args[0]).resolve(), Path(args[1]).resolve(), args[2:])
    elif cmd == "sprite":
        with ThreadPoolExecutor(2) as ex:
            list(ex.map(sprite, args))
    else:
        summary()
