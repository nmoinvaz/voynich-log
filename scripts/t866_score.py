"""Replay only the manuscript score paths in disposable workspaces."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import shutil
import signal
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t866_gate import ROOT, OUT, check

TASKS = {294:"catchwords", 322:"stacked_margin", 828:"direction", 831:"squares",
         843:"menzerath", 848:"brevity"}


def scratch_source(n):
    src = (HERE/f"t{n}_{TASKS[n]}.py").read_text()
    old = 're.sub(r"<[^>]*>", "", t)'
    check(src.count(old) == 1, "unexpected tag cleaner")
    src = src.replace(old, 're.sub(r"<[^>]*>", "", t.replace("<->", ".").replace("<~>", "."))')
    # Omit only the non-manuscript side rows in these two score commands.
    if n == 831:
        start = src.index("    nb = naibbe(repo); res,", src.index("def cmd_score"))
        src = src[:start]+src[src.index("    cols =", start):]
    if n == 848:
        start = src.index('    for size in ("A", "B"):', src.index("def cmd_score"))
        src = src[:start]+src[src.index("    v = (", start):]
    return src


def publish(name, data):
    path = OUT / name
    if "--verify" in sys.argv:
        check(path.read_bytes() == data, "replay "+name)
    else:
        path.write_bytes(data)


def invoke(path, args):
    before = sys.argv
    try:
        sys.argv = [str(path), *map(str, args)]
        stream = StringIO()
        with redirect_stdout(stream):
            runpy.run_path(str(path), run_name="__main__")
        return stream.getvalue()
    finally:
        sys.argv = before


def run(n, tmp):
    repo, bible, scripts, dl = sys.argv[1:5]
    script = tmp/"scripts"/f"t{n}_{TASKS[n]}.py"
    script.parent.mkdir()
    script.write_text(scratch_source(n))
    out = tmp/"results"/f"t{n}"
    out.mkdir(parents=True)
    if n == 294:
        text = invoke(script, [repo])
        publish("t294.md", ("\n".join(s.rstrip() for s in text.splitlines()).rstrip()+"\n").encode())
        print(text.split("Quire ends")[0])
    elif n == 322:
        for reading in ("ZL3b", "IT2a"):
            name = f"t322_{reading}-n.md"
            text = invoke(script, [repo, bible, scripts, dl, f"voynich_20261028/data/{reading}-n.txt", out/name])
            publish(name, (out/name).read_bytes())
            print(text.splitlines()[-1])
    else:
        base = ROOT/"results"/f"t{n}"
        for name in ["plan.md", "plan.sha256", "gates.csv", "controls.csv", "determinism.csv"]:
            if (base/name).is_file():
                shutil.copyfile(base/name, out/name)
        invoke(script, [repo, dl, out, "score"])
        for name in ["scores.csv", "verdicts.csv", "beside.csv"]:
            if (out/name).exists():
                data = (out/name).read_bytes().replace(b"\r\n", b"\n")
                publish(f"t{n}_"+name, data)
        print((out/"verdicts.csv").read_text(), flush=True)


def timeout(*_):
    raise TimeoutError("30 minute exclusion")


if __name__ == "__main__":
    signal.signal(signal.SIGALRM, timeout)
    for arg in sys.argv[5:]:
        if arg.isdigit():
            n = int(arg)
            check(n in TASKS, "invalid score step")
            print(n, flush=True)
            with TemporaryDirectory() as temp:
                signal.alarm(1800)
                try:
                    run(n, Path(temp))
                finally:
                    signal.alarm(0)
