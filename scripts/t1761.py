"""T1761: T1755's test with a planted lean correlation of .4 and seed 1761.

Method: results/t1761/plan.md. Everything else is scripts/t1755.py's.

Usage: as t1755.py, plus  t1761.py zplant DL OUT
"""
import hashlib
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1755 as m  # noqa: E402

PINS = {
    "scripts/t1755.py": "af2c09407b2bf6b85a91c7eaa8c0e4b657dddf7632bb979d1b65178eab775985",
    "scripts/t1755_zplant.py": "e98656c99d6bcdc5f5aed84c01e1abe4cf6a76b41cce6c802f023268f30d68a5",
}

# patched at import, so that spawned pool workers get the same values
m.RHO, m.NULL_SEED = 0.4, 1761
m.FORECAST_SEED, m.CONTROL_SEED, m.SIZE_SEED = 17611, 17612, 17613
m.Test.__init__.__defaults__ = (m.PERMS, m.NULL_SEED)


def check_pins():
    for name, digest in PINS.items():
        if hashlib.sha256((m.ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")


def seen_by_worker():
    """What a pool worker's copy of t1755_zplant plants and seeds with."""
    import t1755_zplant
    return t1755_zplant.m.RHO, t1755_zplant.m.FORECAST_SEED, t1755_zplant.m.Test.__init__.__defaults__


def check():
    m.check()
    units = [m.Unit("H", m.made_up(random.Random(1), tie=True))]
    default, named = m.Test(units, perms=3), m.Test(units, perms=3, seed=1761)
    other = m.Test(units, perms=3, seed=1755)
    order = list(range(default.n))
    assert [g(order) for g in default.getters] == [g(order) for g in named.getters]
    assert [g(order) for g in default.getters] != [g(order) for g in other.getters]
    with ProcessPoolExecutor(1) as pool:
        assert pool.submit(seen_by_worker).result() == (0.4, 17611, (10000, 1761))
    print("t1761 check passed")


if __name__ == "__main__":
    check_pins()
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    elif phase in ("size", "forecast"):
        m.gate(phase, args[0], args[1], int(args[2]), args[3])
    elif phase == "zplant":
        import t1755_zplant
        t1755_zplant.main(*args)
    else:
        {"counts": m.counts, "merge": m.merge, "control": m.control, "score": m.score}[phase](*args)
