"""T796: run a producer script unedited under its current reader or the logged-era brace reader.

Usage: t796_rerun.py REPO BIBLES DL READING SCRIPT [ARGS...]
READING: current (the script as it stands) or discard, which gives vx.lines and t130_133.zl_lines the brace
handling they had before T155 (a {...} group and its letters dropped). The script is called as
SCRIPT REPO BIBLES SCRIPTS DL ARGS..., as the T762 and T785 wrappers do."""
import importlib.abc
import importlib.machinery
import importlib.util
import runpy
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO, BIBLES, DL = (Path(a).resolve() for a in sys.argv[1:4])
READING, SCRIPT, ARGS = sys.argv[4], sys.argv[5], sys.argv[6:]
assert READING in ("current", "discard")

KEEP = 't = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'
DROP = 't = re.sub(r"<[^>]*>|\\{[^}]*\\}", "", t).replace(",", ".")'
READERS = {"vx", "t130_133"}


def rewrite(name, source):
    if name in READERS:
        assert source.count(KEEP) == 1, f"{name}: brace line not found"
        source = source.replace(KEEP, DROP)
    return source


class Loader(importlib.machinery.SourceFileLoader):
    def source_to_code(self, data, path, *, _optimize=-1):
        return compile(rewrite(Path(path).stem, data.decode("utf-8")), path, "exec", dont_inherit=True, optimize=_optimize)


class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname in READERS:
            p = HERE / f"{fullname}.py"
            return importlib.util.spec_from_file_location(fullname, p, loader=Loader(fullname, str(p)))
        return None


started = time.time()
if READING == "discard":
    sys.meta_path.insert(0, Finder())
sys.argv = [str(HERE / f"{SCRIPT}.py"), str(REPO), str(BIBLES), str(HERE), str(DL), *ARGS]
if READING == "discard" and SCRIPT in READERS:
    exec(compile(rewrite(SCRIPT, (HERE / f"{SCRIPT}.py").read_text(encoding="utf-8")), sys.argv[0], "exec", dont_inherit=True),
         {"__name__": "__main__", "__file__": sys.argv[0]})
else:
    runpy.run_path(sys.argv[0], run_name="__main__")
print(f"[t796_rerun {READING} {SCRIPT} {time.time() - started:.1f}s]", file=sys.stderr)
