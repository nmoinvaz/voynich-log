"""T1800: solver_obj's `objective NAME` tail option on T844's lattice solve. No Voynich text.

solver_obj adds, among the options after the lattice tail, `objective current|llr|chan|both` (see solver_obj/src/main.rs).
with_tail is t844_run.with_tail with that option appended. With no option the binary matches solver_t844 byte for byte.

Env as t844_run.py: VOYNICH_ANNEAL (here the solver_obj binary), VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001."""
import os, random, subprocess, sys, tempfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t844_run as R  # noqa: E402

S, P, O, H, L = R.S, R.P, R.O, R.H, R.L
NAMES = ("current", "llr", "chan", "both")


def with_tail(of, cands, joint, temper, objective=None):
    s = R.with_tail(of, cands, joint, temper)
    return s + f" objective {objective}" if objective else s


def body(text, seed, seq, lm, tail):
    """The solver's stdin, as t347's solve builds it, plus the tail; S.MOVES and S.RESTARTS set the budget."""
    assert S.RUST, "set VOYNICH_ANNEAL"
    got = []

    class Capture:
        @staticmethod
        def run(cmd, **kw):
            got.append(kw["input"] + tail)
            return subprocess.CompletedProcess(cmd, 0, "0\n0\n0\n", "")

    was, S.subprocess = S.subprocess, Capture
    try:
        S.solve(seq, [-1] * len(seq), lm, random.Random(f"587-{text}-mdl-{seed}"), False)
    finally:
        S.subprocess = was
    return got[0]


def run(binary, stdin):
    """stdout bytes, the reported objective (None without the option), CPU seconds and wall seconds of one solve."""
    with tempfile.TemporaryFile() as fi, tempfile.TemporaryFile() as fo, tempfile.TemporaryFile() as fe:
        fi.write(stdin.encode())
        fi.seek(0)
        t0 = time.monotonic()
        child = subprocess.Popen([str(binary)], stdin=fi, stdout=fo, stderr=fe)
        _, status, usage = os.wait4(child.pid, 0)
        wall = time.monotonic() - t0
        child.returncode = os.waitstatus_to_exitcode(status)
        fo.seek(0)
        fe.seek(0)
        out, err = fo.read(), fe.read().decode()
    if child.returncode:
        raise RuntimeError(f"solver exit {child.returncode}: {err[-500:]}")
    reported = None
    if err:
        word, _, value = err.split()
        assert word == "objective", err
        reported = float(value)
    return dict(out=out, reported=reported, cpu=usage.ru_utime + usage.ru_stime, wall=wall)


def parse(out, ntypes):
    """per letter, key per id, candidate chosen per word type."""
    lines = out.decode().split("\n")
    choice = [int(x) for x in lines[3].split()] or [0] * ntypes
    return float(lines[0]), [int(x) for x in lines[1].split()], choice
