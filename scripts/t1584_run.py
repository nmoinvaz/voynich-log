"""T1584: run one producer unedited, with original or average tie ranks.
Usage: t1584_run.py {logged|committed} {original|average} PRODUCER | t1584_run.py check"""
import ast
import importlib.abc
import importlib.util
import importlib.machinery
import math
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO = Path.home() / "Source/voynich-research"
DL = Path.home() / "Source/voynich-log/dl"

PRODUCERS = ["t063_two_processes", "t066_stream", "t075_s_d", "t076_m_n", "t077_surplus",
             "t086_087_line_shape", "t091_page_tradeoff", "t095_100_battery", "t101_104"]
KEEP = 't = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'
DROP = 't = re.sub(r"<[^>]*>|\\{[^}]*\\}", "", t).replace(",", ".")'


class Loader(importlib.machinery.SourceFileLoader):
    def source_to_code(self, data, path, *, _optimize=-1):
        source = data.decode("utf-8")
        assert source.count(KEEP) == 1, "brace line not found"
        return compile(source.replace(KEEP, DROP), path, "exec", dont_inherit=True, optimize=_optimize)

    def get_code(self, name):
        return self.source_to_code(self.get_data(self.path), self.path)


class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname == "vx":
            p = str(HERE / "vx.py")
            return importlib.util.spec_from_file_location("vx", p, loader=Loader("vx", p))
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


def undefined_as_nan(spearman):
    """A vector tied throughout has no rank variance, so its rho is undefined."""
    def call(a, b):
        if len(set(a)) > 1 and len(set(b)) > 1:
            return spearman(a, b)
        print("rho undefined: one vector is tied throughout", file=sys.stderr)
        return float("nan")
    return call


def near(x):
    s = sorted(x)
    return any(a != b and math.isclose(a, b, rel_tol=1e-12) for a, b in zip(s, s[1:]))


def swap(ranks, seen):
    import t063_two_processes as t063
    inner = average_rank if ranks == "average" else t063.rank

    def counted(x):
        seen["calls"] += 1
        seen["tied"] += len(set(x)) < len(x)
        seen["near"] += near(x)
        return inner(x)

    t063.rank = counted
    if ranks == "average":
        t063.spearman = undefined_as_nan(t063.spearman)
    return t063


def check():
    import t063_two_processes as t063
    original = t063.spearman
    tied, plain = ([1, 1, 1, 2, 3], [5, 3, 1, 2, 4]), ([4, 1, 3, 2, 5], [5, 3, 1, 2, 4])
    before = [original(*tied), original(*plain)]
    swap("average", {"calls": 0, "tied": 0, "near": 0})
    after = [t063.spearman(*tied), t063.spearman(*plain)]
    print(f"tied vector: original {before[0]:+.6f}, average {after[0]:+.6f}")
    print(f"untied vector: original {before[1]:+.6f}, average {after[1]:+.6f}")
    assert before[0] != after[0] and before[1] == after[1]
    for name in PRODUCERS[1:]:
        m = importlib.import_module(name)
        fn = getattr(m, "spearman", None) or m.rho.__globals__["spearman"]
        assert fn is t063.spearman and fn(*tied) == after[0], name
        if hasattr(m, "rank"):
            assert m.rank is t063.rank, name
        print(f"{name}: uses the swapped rank")


def main():
    args = sys.argv[1:]
    sys.argv = [str(HERE / "t1584_run.py"), str(REPO), str(DL / "bible"), "x", str(DL)]
    if args[0] == "check":
        check()
        return
    reading, ranks, name = args
    assert reading in ("logged", "committed") and ranks in ("original", "average") and name in PRODUCERS
    if reading == "logged":
        sys.meta_path.insert(0, Finder())
    seen = {"calls": 0, "tied": 0, "near": 0}
    t063 = swap(ranks, seen)
    script = str(HERE / f"{name}.py")
    sys.argv[0] = script
    if name == "t063_two_processes":
        tree = ast.parse((HERE / f"{name}.py").read_text(encoding="utf-8"))
        (block,) = [n for n in tree.body if isinstance(n, ast.If)]
        exec(compile(ast.Module(block.body, []), script, "exec"), t063.__dict__)
    else:
        runpy.run_path(script, run_name="__main__")
    print(f"rank calls {seen['calls']}, with ties {seen['tied']}, with near ties {seen['near']}", file=sys.stderr)


main()
