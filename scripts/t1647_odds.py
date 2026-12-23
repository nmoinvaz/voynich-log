"""T1647: chance at forecast power that each control arm reaches its bar, and the count under each reading."""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "results" / "t1647"
COPIES, BAR, KEPT = 20, 18, 0.95


def at_least(p):
    return sum(math.comb(COPIES, k) * p ** k * (1 - p) ** (COPIES - k) for k in range(BAR, COPIES + 1))


def main():
    power = json.loads((OUT / "power.json").read_text())["files"]["GC2a"]
    arms = json.loads((OUT / "control.json").read_text())["arms"]
    md = ["# T1647 control odds", "", "Forecast chance per copy is the power times .95. Chances are binomial, "
          "of at least 18 of 20.", "",
          "| Arm | Per copy | Arm reaches 18 | Copies with both | Planted slope excludes 0 | Other includes 0 |",
          "|---|---:|---:|---:|---:|---:|"]
    both_arms = 1.0
    for var, other in (("c", "g"), ("g", "c")):
        a = arms[f"planted_{var}"]
        p = power[f"power_{var}"] * KEPT
        both_arms *= at_least(p)
        md.append(f"| planted_{var} | {p:.3f} | {at_least(p):.2f} | {a['passes']} | {a[f'excludes_{var}']} | "
                  f"{COPIES - a[f'excludes_{other}']} |")
    md += ["", f"Both arms: {both_arms:.2f}."]
    text = "\n".join(md) + "\n"
    (OUT / "odds.md").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
