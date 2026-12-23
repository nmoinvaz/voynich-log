"""Run one producer under an audit hook that logs every opened file.

Usage: t1576_child.py OPENLOG FORBIDDEN_SHA|- MODE SCRIPT [ARGS...]
MODE is main (run SCRIPT as __main__), gate1000 or pairs1000.
"""
import hashlib
import os
import runpy
import sys

LOG, FORBIDDEN, MODE, SCRIPT = sys.argv[1:5]
ARGS = sys.argv[5:]
SIZES = (400_000, 500_000)
seen, busy = set(), False
log = open(LOG, "a", encoding="utf-8")


def hook(event, args):
    global busy
    if event in ("subprocess.Popen", "os.system", "os.posix_spawn"):
        log.write(f"spawn,{event}\n")
    if busy or event != "open" or not isinstance(args[0], (str, bytes, os.PathLike)):
        return
    busy = True
    try:
        path = os.path.realpath(os.fsdecode(args[0]))
        if path in seen or not os.path.isfile(path):
            return
        seen.add(path)
        mark = "-"
        if SIZES[0] < os.path.getsize(path) < SIZES[1]:
            with open(path, "rb") as f:
                mark = hashlib.sha256(f.read()).hexdigest()
        log.write(f"{mark},{path}\n")
        log.flush()
        if mark != "-" and mark == FORBIDDEN:
            sys.stderr.write(f"forbidden input opened: {path}\n")
            os._exit(3)
    finally:
        busy = False


sys.addaudithook(hook)
sys.argv = [SCRIPT, *ARGS]
sys.path.insert(0, os.path.dirname(SCRIPT))
if MODE == "main":
    sys.path.pop(0)
    runpy.run_path(SCRIPT, run_name="__main__")
else:
    from pathlib import Path
    import t782_plant as old
    old.TRIALS = 1000
    if MODE == "gate1000":
        dl, out, name = Path(ARGS[3]), Path(ARGS[4]), ARGS[5]
        out.mkdir(parents=True, exist_ok=True)
        old.run_gate(dl, out, [name])
    else:
        import t789_pairs
        t789_pairs.reproduce = lambda *a: None
        t789_pairs.run(Path(ARGS[3]), "")
