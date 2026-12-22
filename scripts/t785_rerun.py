"""T785: run a producer script unedited, optionally with its readers also accepting rare-glyph words.

Usage: t785_rerun.py REPO BIBLES DL READING SCRIPT [ARGS...]
READING: unpatched (the script as it stands), rare, or either with -discard, which gives vx.lines the brace
handling it had when T127 and T126 were logged (a {...} group and its letters dropped).
The script is called as SCRIPT REPO BIBLES SCRIPTS DL ARGS..., as the T762 wrapper does.

rare changes only word acceptance. Each complete @ddd; code in a ZL/IT paragraph or label line becomes one
private-use character, and the seven word filters that accepted only a-z accept it too. Brace, gap, line,
language and paragraph handling stay each reader's own. Private characters are written back as @ddd; in
the outputs."""
import builtins
import importlib.abc
import importlib.machinery
import importlib.util
import io
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO, BIBLES, DL = (Path(a).resolve() for a in sys.argv[1:4])
READING, SCRIPT, ARGS = sys.argv[4], sys.argv[5], sys.argv[6:]
assert READING in ("unpatched", "rare", "unpatched-discard", "rare-discard")
RARE = READING.startswith("rare")
DISCARD = READING.endswith("-discard")

BASE = 0xE000
CODE = re.compile(r"@(\d{3});")
LOCUS = re.compile(r"<f\d+[rv]\d?\.\d+,")
OLD = 're.fullmatch(r"[a-z]+",'
NEW = 're.fullmatch(r"[a-z\\ue000-\\ue3ff]+",'
FILTERS = {"vx", "t328_gap_junction", "t130_133", "t127_129_092", "t294_catchwords", "t086_087_line_shape", "t201_205"}
RESTORE = re.compile("[\ue000-\ue3ff]")


def restore(text):
    return RESTORE.sub(lambda m: f"@{ord(m[0]) - BASE:03d};", text)


BRACES = 't = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'
DROPPED = 't = re.sub(r"<[^>]*>|\\{[^}]*\\}", "", t).replace(",", ".")'


def rewrite(name, source):
    if name == "vx" and DISCARD:
        assert source.count(BRACES) == 1, "vx: brace line not found"
        source = source.replace(BRACES, DROPPED)
    if not RARE or name not in FILTERS:
        return source
    assert source.count(OLD) == 1, f"{name}: expected one word filter, found {source.count(OLD)}"
    return source.replace(OLD, NEW)


class Loader(importlib.machinery.SourceFileLoader):
    def source_to_code(self, data, path, *, _optimize=-1):
        name = Path(path).stem
        return compile(rewrite(name, data.decode("utf-8")), path, "exec", dont_inherit=True, optimize=_optimize)


class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname in FILTERS and (HERE / f"{fullname}.py").exists():
            return importlib.util.spec_from_file_location(fullname, HERE / f"{fullname}.py", loader=Loader(fullname, str(HERE / f"{fullname}.py")))
        return None


real_open = builtins.open


def patched_open(file, mode="r", *a, **k):
    if "r" in mode and "b" not in mode and str(file).endswith(("ZL3b-n.txt", "IT2a-n.txt")):
        with real_open(file, mode, *a, **k) as f:
            text = f.read()
        return io.StringIO("".join(CODE.sub(lambda m: chr(BASE + int(m[1])), x) if LOCUS.match(x) else x for x in text.splitlines(True)))
    return real_open(file, mode, *a, **k)


class Out(io.TextIOBase):
    def __init__(self, inner):
        self.inner = inner

    def write(self, s):
        return self.inner.write(restore(s))

    def flush(self):
        self.inner.flush()


def run():
    import runpy
    path = HERE / f"{SCRIPT}.py"
    sys.argv = [str(path), str(REPO), str(BIBLES), str(HERE), str(DL), *ARGS]
    started = time.time()
    if RARE or DISCARD:
        sys.meta_path.insert(0, Finder())
    if RARE:
        builtins.open = patched_open
        import re as _re
        import song_check as sc
        sc.TOK = _re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]|[\ue000-\ue3ff]")
        sys.stdout = Out(sys.stdout)
    try:
        if (RARE or DISCARD) and SCRIPT in FILTERS:
            code = compile(rewrite(SCRIPT, path.read_text(encoding="utf-8")), str(path), "exec", dont_inherit=True)
            exec(code, {"__name__": "__main__", "__file__": str(path)})
        else:
            runpy.run_path(str(path), run_name="__main__")
    finally:
        builtins.open = real_open
    print(f"[t785_rerun {READING} {SCRIPT} {time.time() - started:.1f}s]", file=sys.stderr)


def fix_files():
    """Write private characters back as @ddd; in every file a rare run produced."""
    for a in ARGS:
        p = Path(a)
        for f in ([p] if p.is_file() else sorted(p.rglob("*")) if p.is_dir() else []):
            if f.is_file() and f.suffix in (".md", ".txt", ".csv", ".json", ".jsonl", ".log"):
                t = f.read_text(encoding="utf-8")
                if RESTORE.search(t):
                    f.write_text(restore(t), encoding="utf-8")


if __name__ == "__main__":
    run()
    if RARE:
        fix_files()
