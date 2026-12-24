"""T1598: run one script unedited, with original or average tie ranks.
Usage: t1598_run.py {logged|committed} {original|average} NAME [OUTDIR] | t1598_run.py check"""
import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
REPO = Path.home() / "Source/voynich-research"
DL = Path.home() / "Source/voynich-log/dl"

NAMES = ["t066_stream", "t177_183", "t487_sweep", "t498_sheet_mutate"]
KEEP = 't = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'
DROP = 't = re.sub(r"<[^>]*>|\\{[^}]*\\}", "", t).replace(",", ".")'


class Loader(importlib.machinery.SourceFileLoader):
    def get_code(self, name):
        source = self.get_data(self.path).decode("utf-8")
        assert source.count(KEEP) == 1, "brace line not found"
        return compile(source.replace(KEEP, DROP), self.path, "exec", dont_inherit=True)


class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname in ("vx", "t130_133"):
            p = str(HERE / f"{fullname}.py")
            return importlib.util.spec_from_file_location(fullname, p, loader=Loader(fullname, p))
        return None


def average_rank(x):
    o = sorted(range(len(x)), key=lambda i: x[i])
    r = [0] * len(x)
    k = 0
    while k < len(o):
        j = k
        while j + 1 < len(o) and x[o[j + 1]] == x[o[k]]:
            j += 1
        for i in o[k:j + 1]:
            r[i] = (k + j) / 2
        k = j + 1
    return r


def swap():
    import t063_two_processes
    import t177_183
    t063_two_processes.rank = average_rank
    t177_183.ranks = average_rank


def check():
    import t063_two_processes as t063
    import t177_183 as t177
    tied, plain = ([1, 1, 1, 2, 3], [5, 3, 1, 2, 4]), ([4, 1, 3, 2, 5], [5, 3, 1, 2, 4])
    before = {m.__name__: [m.spearman(*tied), m.spearman(*plain)] for m in (t063, t177)}
    swap()
    for m in (t063, t177):
        old, new = before[m.__name__], [m.spearman(*tied), m.spearman(*plain)]
        print(f"{m.__name__}: tied {old[0]:+.6f} -> {new[0]:+.6f}; untied {old[1]:+.6f} -> {new[1]:+.6f}")
        assert old[0] != new[0] and old[1] == new[1]
    t066 = importlib.import_module("t066_stream")
    assert t066.spearman is t063.spearman and t063.spearman.__globals__["rank"] is average_rank
    print("t066_stream: calls the swapped t063 spearman")
    pages = [["a", "b"], ["a", "c"], ["b", "d"], ["d", "e"], ["e", "f"]]
    calls = []
    t177.ranks = lambda x: calls.append(1) or average_rank(x)
    for name in ("scorecard", "t487_sweep", "t498_sheet_mutate"):
        m = importlib.import_module(name)
        drift = m.drift if name == "scorecard" else m.SC.drift
        assert drift is t177.drift, name
        calls.clear()
        drift(pages, reps=2)
        assert len(calls) == 6, (name, len(calls))
        print(f"{name}: drift ranks through the swapped t177_183.ranks ({len(calls)} calls for 2 permutations)")


def main():
    args = sys.argv[1:]
    sys.argv = [sys.argv[0], str(REPO), str(DL / "bible"), "x", str(DL)]
    if args[0] == "check":
        check()
        return
    reading, ranks, name = args[:3]
    assert reading in ("logged", "committed") and ranks in ("original", "average") and name in NAMES
    if reading == "logged":
        sys.meta_path.insert(0, Finder())
    import vx
    sys.argv = [str(HERE / f"{name}.py"), *sys.argv[1:], *args[3:]]
    if ranks == "average":
        swap()
    if name == "t177_183":
        import t177_183
        vx.setup(REPO, DL)
        for text, (rho, p) in t177_183.t183(REPO).items():
            print(f"full\t{text}\t{rho!r}\t{p!r}")
    elif name == "t066_stream":
        g = runpy.run_path(sys.argv[0], run_name="__main__")
        for text, rho in g["res"].items():
            print(f"full\t{text}\t{rho!r}")
    else:
        try:
            runpy.run_path(sys.argv[0], run_name="__main__")
        except SystemExit as e:
            assert e.code is None, e.code


main()
