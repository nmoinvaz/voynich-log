"""T1828: kit, launch, keep and collect the decode window on the sprites, from this Mac.

Usage (python3.14 -B -s):
  t1828_fleet.py manifest                 results/t1828/manifest.sha256, what the kit must put on each sprite
  t1828_fleet.py kit MACHINE...           copies the inputs and checks their hashes there
  t1828_fleet.py launch MACHINE [--only KIND] [--dry] [--no-keeper | --status | --stop | --stop-shards]
  t1828_fleet.py keep MACHINE ...         the keeper that launch starts
  t1828_fleet.py collect MACHINE... [--dry]
kit and collect need SPRITE_RSH, the remote shell rsync uses to reach a sprite. T1828_POLL (300) and T1828_HOURS (72)
set how long one keeper hold lasts and when the keeper gives up."""
import argparse, csv, hashlib, io, os, subprocess, sys, tarfile, time
from pathlib import Path

W = Path(__file__).resolve().parent.parent
DL = Path.home() / "Source/voynich-log/dl"
OUT = DL / "t1828_runs"
MANIFEST = W / "results/t1828/manifest.sha256"
COMMIT = "b865b1665d9ff5c0e5093cd1374fb97cd54e889a"
URL = "https://github.com/nmoinvaz/voynich-log"
TREE = ["scripts", "results/t1820", "results/t1827"]
OWN = "scripts/t1828_run.py"
PATHS = 'export PATH="$HOME/.local/bin:/.sprite/bin:$PATH"'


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
    return f"cd ~/t1828 && python3.14 -B -s repo/scripts/t1828_run.py {command} --root ~/t1828 {extra}"


def rsync(*args):
    rsh = os.environ.get("SPRITE_RSH")
    if not rsh:
        sys.exit("set SPRITE_RSH to the remote shell rsync uses to reach a sprite")
    subprocess.run(["rsync", "-az", "-e", rsh, *args], check=True)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def needed():
    with open(W / "results/t1827/needs.csv", encoding="utf-8", newline="") as f:
        return [r["path"] for r in csv.DictReader(f) if r["where"] == "dl"]


def manifest():
    lines = [f"{digest((DL / p).read_bytes())}  dl/{p}" for p in needed()]
    tar = subprocess.run(["git", "-C", str(W), "archive", COMMIT, *TREE], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        lines += [f"{digest(t.extractfile(m).read())}  repo/{m.name}" for m in t if m.isfile() and m.name != OWN]
    lines.append(f"{digest((W / OWN).read_bytes())}  repo/{OWN}")
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text("".join(f"{ln}\n" for ln in sorted(lines, key=lambda ln: ln.split("  ")[1])))
    print(f"manifest: {len(needed())} dl files, {len(lines) - len(needed())} repository files at {COMMIT[:8]}")


def kit(machine):
    reach(machine)
    got = on(machine, f"""mkdir -p ~/t1828/dl ~/.local/bin
        command -v python3.14 > /dev/null || {{ uv python install 3.14 && ln -sf "$(uv python find 3.14)" ~/.local/bin/python3.14; }}
        python3.14 --version
        cd ~/t1828
        [ -d repo/.git ] || git clone -q --filter=blob:none --no-checkout {URL} repo
        cd repo
        git sparse-checkout set {' '.join(TREE)}
        git cat-file -e {COMMIT}^{{commit}} 2> /dev/null || git fetch -q origin {COMMIT}
        git checkout -q -f --detach {COMMIT}
        echo "checkout $(git rev-parse HEAD)" """)
    print(got.stdout, end="")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "dl.files").write_text("".join(f"{p}\n" for p in needed()))
    rsync(f"--files-from={OUT / 'dl.files'}", f"{DL}/", f"{machine}:t1828/dl/")
    rsync(str(W / OWN), f"{machine}:t1828/repo/scripts/")
    rsync(str(MANIFEST), f"{machine}:t1828/")
    got = on(machine, remote("check", "--t1827 ~/t1827"), check=False)
    print(got.stdout + got.stderr, end="")
    if got.returncode:
        sys.exit(f"{machine}: kit check failed")


def selection(a):
    return (f"--machine {a.machine}" + (" --dry" if a.dry else "") + (f" --only {a.only}" if a.only else ""))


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
    mode = "dry" if a.dry else "win"
    flags = (" --dry" if a.dry else "") + (f" --only {a.only}" if a.only else "")
    for s in shards:
        line = (f'{PATHS}; cd ~/t1828 && mkdir -p {mode}/log && exec nice -n 10 env PYTHONHASHSEED=0 '
                f'python3.14 -B -s repo/scripts/t1828_run.py run --shard {s} --root ~/t1828 --dl dl '
                f'--problems ~/t1827/problems --bin ~/t1827/bin{flags} >> {mode}/log/shard-{s}.log 2>&1')
        subprocess.run(["hc", "run", "--bg", "--outlive-parent", "--no-notify", "--no-parent", "--rm", "--on", a.machine,
                        "--name", f"t1828-{mode}-{s}", "--", "bash", "-c", line], check=True, capture_output=True)
        print(f"{a.machine} shard {s}: started", flush=True)
    if shards:
        got = on(a.machine, remote("wait", f"{selection(a)} --started {' '.join(map(str, shards))} --timeout 60"), check=False)
        if got.returncode:
            print(f"{a.machine}: a shard did not start; see ~/t1828/{mode}/log", flush=True)


def pid_file(a):
    return OUT / "keeper" / f"{a.machine}-{'dry' if a.dry else 'win'}.pid"


def keeper_pid(a):
    try:
        pid = int(pid_file(a).read_text())
    except (OSError, ValueError):
        return None
    args = subprocess.run(["ps", "-o", "args=", "-p", str(pid)], capture_output=True, text=True).stdout
    return pid if "t1828_fleet.py keep" in args else None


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
            args = [sys.executable, "-B", "-s", __file__, "keep", a.machine, *(["--dry"] if a.dry else []),
                    *(["--only", a.only] if a.only else [])]
            with open(pid_file(a).with_suffix(".log"), "a") as log:
                p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True)
            pid_file(a).write_text(str(p.pid))
            print(f"{a.machine}: keeper {p.pid}, log dl/t1828_runs/keeper/{pid_file(a).stem}.log")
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
    mode = " --dry" if a.dry else ""
    listed = [ln.split() for ln in on(machine, remote("finished", mode)).stdout.splitlines()]
    into = OUT / "dry" if a.dry else OUT
    into.mkdir(parents=True, exist_ok=True)
    if listed:
        names = OUT / f"{machine}.files"
        names.write_text("".join(f"{name}\n" for _, _, name in listed))
        rsync("--ignore-times", f"--files-from={names}", f"{machine}:t1828/{'dry' if a.dry else 'win'}/runs/", f"{into}/")
    bad = [name for sha, _, name in listed if digest((into / name).read_bytes()) != sha]
    (into / f"{machine}.sha256").write_text("".join(f"{sha}  {name}\n" for sha, _, name in listed))
    print(f"{machine}: {len(listed) // 2} finished runs, {len(listed) - len(bad)} of {len(listed)} files match")
    if bad:
        sys.exit(f"{machine}: hash differs for {bad}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("manifest", "kit", "launch", "keep", "collect"))
    ap.add_argument("machines", nargs="*")
    ap.add_argument("--only", choices=("manuscript", "control", "shuffle", "timm"))
    ap.add_argument("--dry", action="store_true")
    for flag in ("--no-keeper", "--status", "--stop", "--stop-shards"):
        ap.add_argument(flag, action="store_true")
    a = ap.parse_args()
    if a.command == "manifest":
        return manifest()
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
