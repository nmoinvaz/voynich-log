"""Replay the direct manuscript score paths in isolated scratch directories."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t866_score as replay
from t883_gate import OUT, admit, check, gate

replay.OUT = OUT
replay.TASKS[865] = "alternation"


def source(n):
    original = (HERE/f"t{n}_{replay.TASKS[n]}.py").read_text()
    src = admit(original)
    check(original != src, "missing page replacement")
    # Omit only external side rows. Retain original controls, seeds and score code.
    if n == 831:
        start = src.index("    nb = naibbe(repo); res,", src.index("def cmd_score"))
        src = src[:start]+src[src.index("    cols =",start):]
    if n == 848:
        start = src.index('    for size in ("A", "B"):', src.index("def cmd_score"))
        src = src[:start]+src[src.index("    v = (",start):]
    if n == 865:
        start = src.index("    texts = [",src.index("def cmd_score"))
        src = src[:start]+src[src.index('    with (keep / "beside.csv")',start):]
    return src


if __name__=="__main__":
    replay.scratch_source = source
    # T865 stores its verdict in scores.csv.
    run = replay.run
    def run_one(n,tmp):
        try:
            run(n,tmp)
        except FileNotFoundError as e:
            if n!=865 or Path(e.filename)!=tmp/"results/t865/verdicts.csv":
                raise
            print((tmp/"results/t865/scores.csv").read_text(),flush=True)
    replay.signal.signal(replay.signal.SIGALRM,replay.timeout)
    for arg in sys.argv[5:]:
        if not arg.isdigit():
            continue
        n = int(arg)
        check(n in replay.TASKS,"unknown step")
        print(n,flush=True)
        with replay.TemporaryDirectory() as temp:
            replay.signal.alarm(1800)
            try:
                run_one(n,Path(temp))
            finally:
                replay.signal.alarm(0)
