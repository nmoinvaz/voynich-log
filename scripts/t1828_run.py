"""T1828: the window's shards on one machine, run through t1820_window.py's run phase. Plan: results/t1828/plan.md.

Usage (python3.14 -B -s):  t1828_run.py COMMAND --root ROOT [--dry] [--only KIND] [options]
  run      one --shard: --dl, --problems and --bin say where the inputs are; --ids narrows the runs
  status   "shard N done D left L running|stopped" for each shard of --machine, or each --shard
  wait     returns when a running shard stops, after --timeout seconds, or once --started shards hold their locks
           or --done runs are finished
  stop     kills each running shard's process group
  finished "sha256 mtime_ns name" for every file of every finished run
  check    every file in ROOT/manifest.sha256, and with --t1827 its problem files and binaries
ROOT holds win/ (the window) or dry/ (--dry), each with problems, runs, lock and log."""
import argparse, csv, fcntl, hashlib, json, os, resource, shutil, signal, sys, threading, time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results/t1827"


def table(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def machine_shards(machine):
    got = [r for r in table(RESULTS / "shards.csv") if r["machine"] == machine]
    assert got, f"{machine} is not in shards.csv"
    return [int(s) for s in got[0]["shards"].split()]


def rows(shard, only=None, ids=None):
    return [r for r in table(RESULTS / "jobs.csv")
            if int(r["shard"]) == shard and only in (None, r["kind"]) and (not ids or r["run_id"] in ids)]


def base(a):
    return a.root / ("dry" if a.dry else "win")


def finished(path):
    try:
        return "joint" in json.loads(path.read_text())
    except (OSError, ValueError):
        return False


def lock_file(a, shard):
    d = base(a) / "lock"
    d.mkdir(parents=True, exist_ok=True)
    return open(d / f"shard-{shard}.lock", "a+")


def running(a, shard):
    with lock_file(a, shard) as f:
        try:
            fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
    return False


def shards(a):
    return a.shard or machine_shards(a.machine)


def counts(a, shard):
    mine = rows(shard, a.only, a.ids)
    done = sum(finished(base(a) / "runs" / f"{r['run_id']}.json") for r in mine)
    return done, len(mine) - done


def status(a):
    for s in shards(a):
        done, left = counts(a, s)
        print(f"shard {s} done {done} left {left} {'running' if running(a, s) else 'stopped'}")


def wait(a):
    end = time.time() + a.timeout
    if a.started or a.done:
        while time.time() < end:
            if a.started and all(running(a, s) or not counts(a, s)[1] for s in a.started):
                return
            if a.done and sum(counts(a, s)[0] for s in shards(a)) >= a.done:
                return
            time.sleep(0.5)
        sys.exit("timed out")
    stopped = threading.Event()
    live = [s for s in shards(a) if running(a, s)]

    def watch(s):
        with lock_file(a, s) as f:
            fcntl.flock(f, fcntl.LOCK_SH)  # blocks until the shard's process ends
        stopped.set()

    for s in live:
        threading.Thread(target=watch, args=(s,), daemon=True).start()
    if live:
        stopped.wait(a.timeout)


def stop(a):
    for s in shards(a):
        if running(a, s):
            pid = int((base(a) / "lock" / f"shard-{s}.pid").read_text())
            os.killpg(pid, signal.SIGKILL)
            print(f"shard {s} killed")
    for s in shards(a):
        with lock_file(a, s) as f:
            fcntl.flock(f, fcntl.LOCK_SH)


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def list_finished(a):
    for p in sorted((base(a) / "runs").glob("*.json")):
        if finished(p):
            for q in (p, p.with_suffix(".report")):
                print(sha(q), q.stat().st_mtime_ns, q.name)


def check(a):
    lists = [(a.root / "manifest.sha256", a.root)]
    if a.t1827:
        lists += [(a.root / "repo/results/t1820/problems.sha256", a.t1827 / "problems"), (a.t1827 / "bins.sha256", a.t1827)]
    bad = 0
    for listing, at in lists:
        want = [ln.split("  ", 1) for ln in listing.read_text().splitlines()]
        failed = [name for digest, name in want if not (at / name).is_file() or sha(at / name) != digest]
        for name in failed:
            print(f"FAILED {name}")
        print(f"{listing.name}: {len(want) - len(failed)} of {len(want)} match")
        bad += len(failed)
    sys.exit(1 if bad else 0)


def replace(path, data):
    tmp = path.with_name(f".{path.name}.{os.getpid()}")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def dry_problems(a, mine, settings):
    """The window's problem files with the dry schedule."""
    out = base(a) / "problems"
    out.mkdir(parents=True, exist_ok=True)
    for name in sorted({r["problem"] for r in mine}):
        head, tail = (a.problems / f"{name}.txt").read_text(encoding="utf-8").split("\nS\n")
        _, t0, _, _, seed, rest = tail.split("\n", 5)
        cut = (str(settings["sweeps"]), t0, str(settings["hold"]), str(settings["greedy"]), seed, rest)
        replace(out / f"{name}.txt", "\n".join((head, "S", *cut)).encode("utf-8"))
        for suffix in (".lines.json", ".truth.jsonl"):
            if (a.problems / f"{name}{suffix}").exists():
                replace(out / f"{name}{suffix}", (a.problems / f"{name}{suffix}").read_bytes())


def run(a):
    shard = a.shard[0]
    mine = rows(shard, a.only, a.ids)
    if not mine:
        return print(f"shard {shard}: no run selected")
    lock = lock_file(a, shard)
    for attempt in range(5):  # a status call holds the lock for an instant
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except BlockingIOError:
            if attempt == 4:
                sys.exit(f"shard {shard} is already running")
            time.sleep(0.2)
    if os.getpgid(0) != os.getpid():
        os.setpgid(0, 0)
    (base(a) / "lock" / f"shard-{shard}.pid").write_text(str(os.getpid()))
    print(f"start shard {shard} {time.strftime('%F %T')}", flush=True)

    argv, sys.argv = sys.argv, sys.argv[:1]
    sys.path.insert(0, str(HERE))
    import t1820_window as W
    sys.argv = argv

    runs = base(a) / "runs"
    for r in mine:
        done = runs / f"{r['run_id']}.json"
        if finished(done):
            print(f"skip {r['run_id']}", flush=True)
        elif done.exists():
            (base(a) / "bad").mkdir(exist_ok=True)
            shutil.move(done, base(a) / "bad" / f"{done.name}.{time.time_ns()}")
            print(f"moved aside broken {done.name}", flush=True)

    if a.dry:
        dry_problems(a, mine, W.DRY)
        W.STAGE2 = W.DRY["stage2"]
        mine = [dict(r, restarts=W.DRY["restarts"]) for r in mine]
    elif not (base(a) / "problems").exists():
        base(a).mkdir(parents=True, exist_ok=True)
        try:
            os.symlink(a.problems, base(a) / "problems")
        except FileExistsError:  # another shard made it
            pass
    jobs = base(a) / "lock" / f"shard-{shard}"
    jobs.mkdir(exist_ok=True)
    W.table(jobs / "jobs.csv", mine)
    W.run(argparse.Namespace(shard=shard, results=jobs, data=base(a), dl=a.dl, bibles=a.dl / "bible",
                             gibbs1=a.bin / "gibbs_t1801", gibbs2=a.bin / "gibbs_t1818"))
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 20 if sys.platform == "darwin" else 1 << 10)
    print(f"end shard {shard} {time.strftime('%F %T')} peak_rss_mb {peak:.0f}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("run", "status", "wait", "stop", "finished", "check"))
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--only", choices=("manuscript", "control", "shuffle", "timm"))
    ap.add_argument("--ids", nargs="+")
    ap.add_argument("--shard", type=int, nargs="+")
    ap.add_argument("--machine")
    ap.add_argument("--dl", type=Path)
    ap.add_argument("--problems", type=Path)
    ap.add_argument("--bin", type=Path)
    ap.add_argument("--t1827", type=Path)
    ap.add_argument("--timeout", type=float, default=590)
    ap.add_argument("--started", type=int, nargs="+")
    ap.add_argument("--done", type=int)
    a = ap.parse_args()
    a.root = a.root.resolve()
    for k in ("dl", "problems", "bin", "t1827"):
        if getattr(a, k):
            setattr(a, k, getattr(a, k).resolve())
    dict(run=run, status=status, wait=wait, stop=stop, finished=list_finished, check=check)[a.command](a)
