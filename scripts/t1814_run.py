"""T1814: drives the four sprites from the coordinating machine over hc.

Usage: t1814_run.py SCRATCH PHASE [ARG]
  setup            copy the decipherer's source and the driver to each sprite and build the binary
  run PHASE PASS   solve SCRATCH/PHASE.jobs; job i goes to sprite (i + PASS) mod 4, so two passes use different sprites
  pull PHASE PASS  copy that pass's reports and logs to SCRATCH/PHASE/passPASS
SCRATCH is t1814_prep.py's OUT. SPRITE_RSH is the remote shell rsync uses to reach a sprite."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORKTREE = Path(__file__).resolve().parent.parent
SPRITES = [f"voynich-sprite{i}" for i in range(1, 5)]
REMOTE = "t1814"  # relative to the sprite user's home, where hc starts
BATCH = 14  # two waves of 7, kept under 20 minutes
CHECK_IN = 1500


def sh(*argv, **kw):
    r = subprocess.run(argv, capture_output=True, text=True, **kw)
    if r.returncode:
        raise SystemExit(f"{' '.join(argv[:6])}: exit {r.returncode}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r.stdout


def on(sprite, script, timeout=600):
    return sh("hc", "exec", "--on", sprite, "--timeout", str(timeout), "--", "sh", "-c", script)


def rsync(src, dst):
    sh("rsync", "-a", "-e", os.environ["SPRITE_RSH"], "--exclude", "target", src, dst)


def setup(scratch):
    def one(s):
        on(s, f"mkdir -p {REMOTE}/src {REMOTE}/p {REMOTE}/tmp {REMOTE}/log")
        rsync(f"{WORKTREE}/gibbs_t1801/", f"{s}:{REMOTE}/src/")
        rsync(f"{WORKTREE}/scripts/t1814_sprite.sh", f"{s}:{REMOTE}/")
        on(s, f"cd {REMOTE}/src && /.sprite/bin/cargo build --release 2> ../log/build.log && cp target/release/gibbs_t1801 ../")
        print(s, on(s, f"cd {REMOTE} && tail -1 log/build.log && sha256sum gibbs_t1801").strip(), flush=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, SPRITES))


def run(scratch, phase, k):
    jobs = (scratch / f"{phase}.jobs").read_text().splitlines()

    def one(i):
        s, mine = SPRITES[i], [j for n, j in enumerate(jobs) if (n + k) % len(SPRITES) == i]
        rsync(f"{scratch}/p/", f"{s}:{REMOTE}/p/")
        for b in range(0, len(mine), BATCH):
            batch, tag = mine[b:b + BATCH], f"{phase}-{k}-{b // BATCH}"
            sh("hc", "file", "write", "--on", s, f"{REMOTE}/log/{tag}.jobs", input="\n".join(batch) + "\n")
            t = time.time()
            term = json.loads(sh("hc", "run", "--bg", "--outlive-parent", "--no-notify", "--json", "--on", s, "--name", f"t1814-{tag}",
                                 "--", "sh", f"{REMOTE}/t1814_sprite.sh", f"log/{tag}.jobs", f"log/{tag}.log", f"out-{phase}-{k}"))
            name = f"{s}/t1814-{tag}"
            while True:
                lines = on(s, f"cat {REMOTE}/log/{tag}.log 2>/dev/null; true").split("\n")
                done = [ln.split() for ln in lines if ln]
                bad = [d for d in done if d[1] != "0"]
                if bad:
                    raise SystemExit(f"{s} {tag}: solve failed: {bad}")
                if len(done) >= len(batch):
                    break
                if time.time() - t > CHECK_IN:
                    raise SystemExit(f"{s} {tag}: {len(done)} of {len(batch)} done after {CHECK_IN} s ({term})")
                # returns when the run ends or after the check-in time
                subprocess.run(["hc", "wait", name, "--timeout", "600"], capture_output=True, check=True)
            print(f"{s} {tag}: {len(batch)} solves in {time.time() - t:.0f} s", flush=True)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, range(len(SPRITES))))


def pull(scratch, phase, k):
    for i, s in enumerate(SPRITES):
        for folder in (f"out-{phase}-{k}", "log"):
            dst = scratch / phase / f"pass{k}" / s / folder.split("-")[0]
            dst.mkdir(parents=True, exist_ok=True)
            rsync(f"{s}:{REMOTE}/{folder}/", f"{dst}/")
        print(s, "pulled", flush=True)


if __name__ == "__main__":
    scratch, what = Path(sys.argv[1]).resolve(), sys.argv[2]
    if what == "setup":
        setup(scratch)
    else:
        dict(run=run, pull=pull)[what](scratch, sys.argv[3], int(sys.argv[4]))
