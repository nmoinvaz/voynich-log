"""T655: rerun an early scratch script, standard library only, under a 60 s limit, and store its output.

Usage: t655_rerun.py SCRIPT OUT ARG... (run from the research archive, as the scratch scripts expect)
Any import from outside the standard library and this scripts folder stops the run before it executes."""
import subprocess, sys, sysconfig, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BOOT = r"""
import importlib.abc, runpy, sys
from pathlib import Path
ok = [Path(p).resolve() for p in sys.argv[1].split("|")]
class Guard(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        for f in sys.meta_path:
            if f is self or not hasattr(f, "find_spec"): continue
            spec = f.find_spec(name, path, target)
            if spec is None: continue
            o = spec.origin
            if o in (None, "built-in", "frozen"): return None
            p = Path(o).resolve()
            if "site-packages" not in p.parts and any(p.is_relative_to(d) for d in ok): return None
            raise ImportError(f"blocked import {name} from {o}")
        return None
sys.meta_path.insert(0, Guard())
script = sys.argv[2]; sys.argv = [script] + sys.argv[3:]; sys.path.insert(0, str(Path(script).parent))
runpy.run_path(script, run_name="__main__")
"""


def main(argv):
    if len(argv) < 2: sys.exit(__doc__)
    script, out, args = argv[0], Path(argv[1]), argv[2:]
    ok = "|".join([sysconfig.get_paths()["stdlib"], sysconfig.get_paths()["platstdlib"], str(HERE)])
    t = time.time()
    r = subprocess.run([sys.executable, "-I", "-B", "-c", BOOT, ok, script, *args], capture_output=True, text=True, timeout=60)
    took = time.time() - t
    text = r.stdout
    for a in sorted({str(Path(a).resolve()) for a in args if "/" in a} | {str(HERE.parent), str(Path.home())}, key=len, reverse=True):
        text = text.replace(a, ".")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    print(f"{Path(script).name}: exit {r.returncode}, {took:.1f} s, {len(text.splitlines())} lines -> {out}")
    if r.returncode: print(r.stderr[-2000:]); sys.exit(r.returncode)


if __name__ == "__main__":
    main(sys.argv[1:])
