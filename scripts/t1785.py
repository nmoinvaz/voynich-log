"""T1785: T1783 with 20 shuffles, seeds 1785-1789 and a gate bar of .04. Usage: t1785.py gate | score JSON_OUT"""
import contextlib, hashlib, io, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1783_lib as T  # noqa: E402
import t1783_gate as G  # noqa: E402
import t1783_score as S  # noqa: E402

SHUFFLES = 20
APICIUS = [T.DL / f"apicius/apicius{i}.shtml" for i in range(1, 6)]
SHA = dict(zip([T.MACER, T.DL / "dioscorides/dioscorides.xml", *APICIUS], (
    "ccbb4145e1e00f3f5a55259a47e661da39d514ebe53618eacf98f956db4c6b34",
    "e2a2175c5ca1c1a2313c5816bc79c7fa1c9103766fcad193356d0c13ce6746bc",
    "d22ef5f8573c68f53d1702a60a6ad9f1f6098b29f316fc855fbd8ba9d43bb567",
    "23a308a162736b93709995f4fb453ba87ed3319a4fd686245a75a64a7c4bafff",
    "aa4768f7d0e8561703be2e5fa7250e82402e7430cf59fb2f4e30e73425db1db6",
    "38db70d89f256dfaea1c7214fc7a2881a364ce5501007efd079bc7d2e7ad6974",
    "4ce5a7c936376aff5201edeef122103f1624f86e463f1a33bdee9ff47c3646d8")))


def base():
    """T.base() with measure() taking SHUFFLES shuffles in place of 5."""
    path = T.REPO / "scripts/t1776_explore_page.py"
    head = path.read_text(encoding="utf-8").split("rng = random.Random(11)\n")[0]
    for old, new in (("range(5)", f"range({SHUFFLES})"), ("sum(g) / 5, sum(w) / 5", f"sum(g) / {SHUFFLES}, sum(w) / {SHUFFLES}")):
        assert head.count(old) == 1, old
        head = head.replace(old, new)
    argv, sys.argv = sys.argv, [str(path), str(T.REPO)]
    ns = {}
    exec(compile(head, str(path), "exec"), ns)
    sys.argv = argv
    assert ns["NTOK"] == T.NTOK
    check(ns)
    return ns


def check(ns):
    class Counting(random.Random):
        calls = 0

        def shuffle(self, x):
            self.calls += 1
            super().shuffle(x)

    rng = Counting(0)
    ns["measure"]([(0, [[("a",), ("b",), ("c",)]])], rng)
    assert rng.calls == 2 * SHUFFLES


def relabel(run, changes):
    """The T1783 report with its hard-coded labels set to this run's."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        run()
    text = out.getvalue()
    for old, new in changes:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    sys.stdout.write(text)


def main():
    for path, sha in SHA.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, path.name
    T.base, T.SEEDS, T.OUT, G.RISE = base, (1785, 1786, 1787, 1788, 1789), T.REPO / "results/t1785", .04
    step = sys.argv[1]
    if step == "gate":
        relabel(G.main, (("# T1783 gate", "# T1785 gate"), ("bar rise >= .10", "bar rise >= .04")))
    else:
        assert step == "score"
        del sys.argv[1]
        relabel(S.main, (("# T1783 scores", "# T1785 scores"), ("mean of seeds 1783-1787", "20 shuffles, mean of seeds 1785-1789")))


if __name__ == "__main__":
    main()
