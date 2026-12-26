"""T1842: the window's 80 control runs with gibbs_t1841 on the sprites, through T1828's runner. Plan: results/t1842/plan.md.
Usage (python3.14 -B -s, from the repo root):
  t1842_fleet.py problems                 rebuilds the 40 control problems into DL/t1842_problems with their hashes
  t1842_fleet.py kit MACHINE...           copies the repo at COMMIT and the problems, builds gibbs_t1841 there, checks
  t1842_fleet.py launch MACHINE [--no-keeper | --status | --stop | --stop-shards]
  t1842_fleet.py keep MACHINE             the keeper that launch starts
  t1842_fleet.py collect MACHINE...
On a sprite everything lives in ~/t1842; the word lists, Bibles and lexicons are T1828's, in ~/t1828/dl. kit and
collect need SPRITE_RSH, the remote shell rsync uses to reach a sprite. T1828_POLL (300) and T1828_HOURS (72) set how
long one keeper hold lasts and when the keeper gives up."""
import argparse, hashlib, io, json, os, subprocess, sys, tarfile, time
from pathlib import Path

W = Path(__file__).resolve().parent.parent
DL = Path.home() / "Source/voynich-log/dl"
OUT = DL / "t1842_runs"
PROBS = DL / "t1842_problems"
WINDOW = DL / "t1820_window/problems"
COMMIT = "d9e183214fa2e39759e6332245473b5a5fb1ca6f"
URL = "https://github.com/nmoinvaz/voynich-log"
TREE = ["scripts", "results/t1802", "results/t1820", "results/t1827", "gibbs_t1841"]
MODELS = ("latin", "herbal", "italian", "german", "czech", "french", "spanish", "greek", "hebrew", "coptic")
PATHS = 'export PATH="$HOME/.local/bin:/.sprite/bin:$PATH"'
CARGO = 'export RUSTUP_HOME=/.sprite/languages/rust/rustup CARGO_HOME=/.sprite/languages/rust/cargo; export PATH="$CARGO_HOME/bin:$PATH"'


def on(machine, script, timeout=600, check=True):
    got = subprocess.run(["hc", "exec", "--on", machine, "--timeout", str(timeout), "--", "bash", "-c", f"set -e; {PATHS}; {script}"],
                         capture_output=True, text=True)
    if check and got.returncode:
        raise RuntimeError(f"{machine}: exit {got.returncode}\n{got.stdout}{got.stderr}")
    return got


def reach(machine):
    """A temporary hc machine drops out after a while: add it again."""
    if on(machine, "true", timeout=60, check=False).returncode == 0:
        return
    subprocess.run(["hc", "machine", "rm", machine], capture_output=True)
    subprocess.run(["hc", "machine", "add", "--via", f"fly sprites exec -s {machine} --stdin -- sh -c", "--name", machine,
                    "--temp", "--install"], check=True)


def remote(command, extra=""):
    return f"cd ~/t1842 && python3.14 -B -s repo/scripts/t1828_run.py {command} --root ~/t1842 {extra}"


def rsync(*args):
    rsh = os.environ.get("SPRITE_RSH")
    if not rsh:
        sys.exit("set SPRITE_RSH to the remote shell rsync uses to reach a sprite")
    subprocess.run(["rsync", "-az", "-e", rsh, *args], check=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def names():
    return [f"{m}-control-{p}{n}" for m in MODELS for p in "AB" for n in ("", "-noisy")]


def problems():
    sys.path.insert(0, str(W / "scripts"))
    import t1841_space as S
    for name in names():
        print(json.dumps(S.rebuild(WINDOW, PROBS, name)), flush=True)
    files = sorted(p.name for p in PROBS.iterdir() if p.name != "problems.sha256")
    listing = "".join(f"{digest((PROBS / f).read_bytes())}  {f}\n" for f in files)
    (PROBS / "problems.sha256").write_text(listing)
    (W / "results/t1842/problems.sha256").write_text(listing)
    print(f"{len(files)} files in {PROBS}")


def kit(machine):
    reach(machine)
    stage = OUT / "stage" / COMMIT[:8]
    if not (stage / "scripts").exists():
        stage.mkdir(parents=True, exist_ok=True)
        tar = subprocess.run(["git", "-C", str(W), "archive", COMMIT, *TREE], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(tar)) as t:
            t.extractall(stage, filter="data")
    on(machine, "mkdir -p ~/t1842/repo ~/t1842/problems ~/t1842/bin && test -d ~/t1828/dl/bible")
    rsync("--delete", f"{stage}/", f"{machine}:t1842/repo/")
    rsync("--delete", f"{PROBS}/", f"{machine}:t1842/problems/")
    got = on(machine, f"""cd ~/t1842/problems && sha256sum -c --quiet problems.sha256 && echo "problems match"
        {CARGO}; cd ~/t1842/repo/gibbs_t1841 && nice -n 10 cargo build -q --release --locked -j2
        for b in gibbs_t1801 gibbs_t1818; do cp target/release/gibbs_t1841 ~/t1842/bin/$b; done
        sha256sum ~/t1842/bin/*""", timeout=600)
    print(got.stdout, end="")


def selection(a):
    return f"--machine {a.machine} --only control"


def status(a):
    """shard -> (done, left, running)"""
    out = {}
    for ln in on(a.machine, remote("status", selection(a))).stdout.splitlines():
        v = ln.split()
        out[int(v[1])] = (int(v[3]), int(v[5]), v[6] == "running")
    return out


def show(a, now):
    for s, (done, left, live) in now.items():
        print(f"{a.machine} shard {s}: {done} done, {left} left, {'running' if live else 'stopped'}")


def start(a, shards):
    mode = "win"
    for s in shards:
        line = (f'{PATHS}; cd ~/t1842 && mkdir -p {mode}/log && exec nice -n 10 env PYTHONHASHSEED=0 '
                f'python3.14 -B -s repo/scripts/t1828_run.py run --shard {s} --root ~/t1842 --dl ~/t1828/dl '
                f'--problems ~/t1842/problems --bin ~/t1842/bin --only control >> {mode}/log/shard-{s}.log 2>&1')
        subprocess.run(["hc", "run", "--bg", "--outlive-parent", "--no-notify", "--no-parent", "--rm", "--on", a.machine,
                        "--name", f"t1842-{mode}-{s}", "--", "bash", "-c", line], check=True, capture_output=True)
        print(f"{a.machine} shard {s}: started", flush=True)
    if shards:
        got = on(a.machine, remote("wait", f"{selection(a)} --started {' '.join(map(str, shards))} --timeout 60"), check=False)
        if got.returncode:
            print(f"{a.machine}: a shard did not start; see ~/t1842/{mode}/log", flush=True)


def pid_file(a):
    return OUT / "keeper" / f"{a.machine}-win.pid"


def keeper_pid(a):
    try:
        pid = int(pid_file(a).read_text())
    except (OSError, ValueError):
        return None
    args = subprocess.run(["ps", "-o", "args=", "-p", str(pid)], capture_output=True, text=True).stdout
    return pid if "t1842_fleet.py keep" in args else None


def launch(a):
    reach(a.machine)
    if a.stop or a.stop_shards:
        if a.stop and (pid := keeper_pid(a)):
            os.killpg(pid, 15)
            print(f"{a.machine}: keeper stopped")
        print(on(a.machine, remote("stop", selection(a))).stdout, end="")
    elif not a.status:
        start(a, [s for s, (_, left, live) in status(a).items() if left and not live])
        if not a.no_keeper and not keeper_pid(a):
            pid_file(a).parent.mkdir(parents=True, exist_ok=True)
            args = [sys.executable, "-B", "-s", __file__, "keep", a.machine]
            with open(pid_file(a).with_suffix(".log"), "a") as log:
                p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
            pid_file(a).write_text(str(p.pid))
            print(f"{a.machine}: keeper {p.pid}, log dl/t1842_runs/keeper/{pid_file(a).stem}.log")
    show(a, status(a))


def keep(a):
    """Holds a session open on the sprite and restarts stopped shards, until nothing is left."""
    poll, end = int(os.environ.get("T1828_POLL", 300)), time.time() + 3600 * float(os.environ.get("T1828_HOURS", 72))
    tries, most = {}, {}
    say = lambda text: print(time.strftime("%F %T"), text, flush=True)
    say(f"keeper for {a.machine}, hold {poll} s")
    while time.time() < end:
        try:
            now = status(a)
            unfinished = [s for s, (_, left, _) in now.items() if left]
            if not unfinished:
                return say("finished")
            for s, (done, _, _) in now.items():
                if done > most.get(s, -1):
                    most[s], tries[s] = done, 0
            dead = [s for s in unfinished if not now[s][2]]
            gone = [s for s in dead if tries[s] >= 3]
            if gone == unfinished:
                return say(f"gave up on shards {gone}: 3 restarts with nothing finished")
            again = [s for s in dead if s not in gone]
            for s in again:
                tries[s] += 1
                say(f"restart shard {s}")
            start(a, again)
            on(a.machine, remote("wait", f"{selection(a)} --timeout {poll}"), timeout=min(600, poll + 30))
        except (RuntimeError, subprocess.CalledProcessError) as e:
            say(f"unreachable: {e}")
            time.sleep(60)
            try:
                reach(a.machine)
            except subprocess.CalledProcessError as e2:
                say(f"still unreachable: {e2}")
    say("time cap reached")


def collect(a, machine):
    reach(machine)
    listed = [ln.split() for ln in on(machine, remote("finished")).stdout.splitlines()]
    into = OUT
    into.mkdir(parents=True, exist_ok=True)
    if listed:
        names = OUT / f"{machine}.files"
        names.write_text("".join(f"{name}\n" for _, _, name in listed))
        rsync("--ignore-times", f"--files-from={names}", f"{machine}:t1842/win/runs/", f"{into}/")
    bad = [name for sha, _, name in listed if digest((into / name).read_bytes()) != sha]
    (into / f"{machine}.sha256").write_text("".join(f"{sha}  {name}\n" for sha, _, name in listed))
    print(f"{machine}: {len(listed) // 2} finished runs, {len(listed) - len(bad)} of {len(listed)} files match")
    if bad:
        sys.exit(f"{machine}: hash differs for {bad}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("problems", "kit", "launch", "keep", "collect"))
    ap.add_argument("machines", nargs="*")
    for flag in ("--no-keeper", "--status", "--stop", "--stop-shards"):
        ap.add_argument(flag, action="store_true")
    a = ap.parse_args()
    a.dry = False
    if a.command == "problems":
        return problems()
    if not a.machines or (a.command in ("launch", "keep") and len(a.machines) != 1):
        ap.error("name one machine" if a.command in ("launch", "keep") else "name a machine")
    for m in a.machines:
        a.machine = m
        if a.command == "kit":
            kit(m)
        elif a.command == "collect":
            collect(a, m)
        else:
            dict(launch=launch, keep=keep)[a.command](a)


if __name__ == "__main__":
    main()
