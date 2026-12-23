"""T1655: T1634 again with a planted difference of .04 and a band of .03. Method: results/t1655/plan.md.

Usage: t1655.py check | forecast | control DL | score DL  [--out DIR]
"""
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1634  # noqa: E402

OLD = ROOT / "results" / "t1634"
ARMS = {"planted": {"r": 0.015, "v": 0.055}, "equal": {"r": 0.035, "v": 0.035}}
BAND, HALF_WIDTH, FLOOR = 0.03, 0.019, 0.97
NORMAL = statistics.NormalDist()
Z = NORMAL.inv_cdf(0.975)


def patch():
    t1634.ARMS, t1634.BAND = ARMS, BAND
    stored = t1634.stored
    t1634.stored = lambda dl, out, name: stored(dl, OLD, name)


def forecast():
    """Per-copy chance that each arm does what its bar asks."""
    control = json.loads((OLD / "control.json").read_text())
    spread = {arm: statistics.stdev([r["diff"] for r in control[arm]["draws"]]) for arm in ARMS}
    planted = ARMS["planted"]["v"] - ARMS["planted"]["r"]
    moved = statistics.NormalDist(planted, spread["planted"])
    still = statistics.NormalDist(0, spread["equal"])
    return {"planted": NORMAL.cdf(planted / (HALF_WIDTH / Z) - Z),
            "equal": still.cdf(HALF_WIDTH) - still.cdf(-HALF_WIDTH),
            "planted, copy spread": 1 - moved.cdf(HALF_WIDTH),
            "equal, nominal coverage": NORMAL.cdf(Z) - NORMAL.cdf(-Z),
            "spread planted": spread["planted"], "spread equal": spread["equal"]}


def gate(f):
    return f["planted"] >= FLOOR and f["equal"] >= FLOOR


def retitle(out, *names):
    for name in names:
        path = out / name
        path.write_text(path.read_text(encoding="utf-8").replace("# T1634", "# T1655"), encoding="utf-8")


def check():
    t1634.check()
    patch()
    assert abs(ARMS["planted"]["v"] - ARMS["planted"]["r"] - 0.04) < 1e-12
    assert sum(ARMS["planted"].values()) == sum(ARMS["equal"].values())
    assert t1634.verdict({"low": -0.03, "high": 0.03}) == "refuted"
    assert t1634.verdict({"low": -0.01, "high": 0.031}) == "mixed"
    assert t1634.verdict({"low": 0.001, "high": 0.02}) == "supported"
    assert gate({"planted": 0.97, "equal": 0.98}) and not gate({"planted": 0.98, "equal": 0.95})
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1655"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    if args == ["forecast"]:
        for key, value in forecast().items():
            print(f"{key}: {value:.4f}")
        return
    phase, dl = args
    if not gate(forecast()):
        raise ValueError("control-failed: a forecast arm is under 97%")
    patch()
    out.mkdir(parents=True, exist_ok=True)
    if phase == "control":
        t1634.run_control(dl, out)
        retitle(out, "control.md")
    elif phase == "score":
        t1634.run_score(dl, out)
        retitle(out, "score.md")
    else:
        raise ValueError(f"unknown phase {phase}")


if __name__ == "__main__":
    main()
