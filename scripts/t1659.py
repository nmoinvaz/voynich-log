"""T1659: T1647 with a +.07 plant and one bar per control arm. Method: results/t1659/plan.md.

Usage: t1659.py check | power | control DL | score DL  [--out DIR]
"""
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1647  # noqa: E402

t1647.PLANT = PLANT = 0.07
SEED, COPIES, BAR, POWER_BAR = 1659, t1647.COPIES, t1647.BAR, 0.97
ARMS = (("planted_c", "c"), ("planted_g", "g"), ("null", None))
OLD = ROOT / "results" / "t1647"


def at_least(p):
    return sum(math.comb(COPIES, k) * p ** k * (1 - p) ** (COPIES - k) for k in range(BAR, COPIES + 1))


def readings(arm, var, control, power):
    """Standard errors of the planted slope as T1647 measured or forecast them; the first decides."""
    draws = control["arms"][arm]["draws"]
    widths = [(d[f"{var}_high"] - d[f"{var}_low"]) / (2 * 1.96) for d in draws]
    return {"mean_interval": sum(widths) / len(widths),
            "widest_interval": max(widths),
            "spread_of_copies": statistics.stdev(d[f"b_{var}"] for d in draws),
            "t1647_forecast": power["files"]["GC2a"][f"se_{var}"]}


def run_power(out):
    control = json.loads((OLD / "control.json").read_text())
    power = json.loads((OLD / "power.json").read_text())
    arms = {}
    for arm, var in ARMS:
        if var:
            found = {name: {"se": se, "power": t1647.power_of(se), "arm_reaches_bar": at_least(t1647.power_of(se))}
                     for name, se in readings(arm, var, control, power).items()}
            arms[arm] = {"var": var, "readings": found, "power": found["mean_interval"]["power"]}
    gate = all(a["power"] >= POWER_BAR for a in arms.values())
    t1647.t1600.dump(out, "power.json", {"plant": PLANT, "bar": POWER_BAR, "arms": arms,
                                         "enough_twins": power["enough_twins"], "gate": gate})
    md = ["# T1659 power forecast", "", "Power for +.07 in the planted slope, from T1647's committed control "
          "and precheck. The manuscript is not read.", "",
          "| Arm | Standard error read as | SE | Power per copy | Chance of at least 18 of 20 |",
          "|---|---|---:|---:|---:|"]
    labels = {"mean_interval": "mean interval of 20 copies (decides)", "widest_interval": "widest of 20 intervals",
              "spread_of_copies": "standard deviation of the 20 slopes", "t1647_forecast": "T1647's precheck"}
    for arm, a in arms.items():
        md += [f"| {arm} | {labels[n]} | {r['se']:.5f} | {r['power']:.4f} | {r['arm_reaches_bar']:.4f} |"
               for n, r in a["readings"].items()]
    md += ["", f"Gate (each arm at least {POWER_BAR:.2f} per copy): **{'passes' if gate else 'control-failed'}**."]
    text = "\n".join(md) + "\n"
    (out / "power.md").write_text(text, encoding="utf-8")
    print(text, end="")


def judge(row, var):
    row["excludes_c"], row["excludes_g"] = t1647.excludes_zero(row, "c"), t1647.excludes_zero(row, "g")
    if var:
        row["passes"] = row[f"excludes_{var}"]
        row["spills"] = row["excludes_g" if var == "c" else "excludes_c"]
    return row


def run_control(dl, out):
    if not json.loads((out / "power.json").read_text())["gate"]:
        raise SystemExit("control-failed at the power forecast: no fit is run")
    pages = t1647.pages_of(t1647.t1642.read(dl, "GC2a"))
    twins = t1647.committed_twins("GC2a")
    klass = [g for g, _, _ in twins]
    arms = {}
    for arm, var in ARMS:
        draws = []
        for k in range(COPIES):
            seed = f"{SEED}:{arm}:{k}"
            rows = t1647.rows_of(t1647.copy_of(pages, seed), twins)
            if var:
                t1647.plant(rows, var, PLANT, seed + ":plant")
            row = judge(t1647.estimate(rows, klass)["pooled"], var)
            draws.append(row)
            print(f"{arm} {k}: b_c {row['b_c']:+.4f} b_g {row['b_g']:+.4f}", flush=True)
        arms[arm] = {"var": var, "draws": draws,
                     **{f"mean_b_{v}": sum(d[f"b_{v}"] for d in draws) / COPIES for v in t1647.VARS},
                     **{f"excludes_{v}": sum(d[f"excludes_{v}"] for d in draws) for v in ("c", "g")}}
        if var:
            arms[arm]["passes"] = sum(d["passes"] for d in draws)
            arms[arm]["spills"] = sum(d["spills"] for d in draws)
    gate = arms["planted_c"]["passes"] >= BAR and arms["planted_g"]["passes"] >= BAR
    t1647.t1600.dump(out, "control.json",
                     {"gate": gate, "outcome": "passes" if gate else "control-failed", "arms": arms})
    md = ["# T1659 control", "", "GC2a copies shuffled within lines, lines within paragraphs and paragraphs "
          "within pages, then planted at +.07. Counts are of 20 copies.", "",
          "| Arm | Mean b_c | Mean b_g | b_c excludes 0 | b_g excludes 0 | Copies that pass | Other slope spills "
          "| Bar | Result |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for arm, var in ARMS:
        a = arms[arm]
        tail = (f"{a['passes']} | {a['spills']} | {BAR} | {'passes' if a['passes'] >= BAR else '**fails**'}"
                if var else "- | - | - | not deciding")
        md.append(f"| {arm} | {a['mean_b_c']:+.4f} | {a['mean_b_g']:+.4f} | {a['excludes_c']} | "
                  f"{a['excludes_g']} | {tail} |")
    md += ["", f"Gate: **{'passes' if gate else 'control-failed'}**."]
    for arm, _ in ARMS:
        md += ["", f"## {arm}", "", "| Copy | b_c | b_c interval | b_g | b_g interval |", "|---:|---:|---|---:|---|"]
        md += [f"| {k} | {d['b_c']:+.4f} | {d['c_low']:+.4f} to {d['c_high']:+.4f} | {d['b_g']:+.4f} | "
               f"{d['g_low']:+.4f} to {d['g_high']:+.4f} |" for k, d in enumerate(arms[arm]["draws"])]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def run_score(dl, out):
    t1647.run_score(dl, out)
    path = out / "score.md"
    path.write_text(path.read_text(encoding="utf-8").replace("# T1647 score", "# T1659 score", 1),
                    encoding="utf-8")


def check():
    t1647.check()
    assert t1647.PLANT == 0.07
    assert abs(at_least(0.97) - 0.9790) < 1e-3, at_least(0.97)
    assert at_least(1) == 1
    row = {"c_low": 0.01, "c_high": 0.05, "g_low": 0.01, "g_high": 0.05}
    assert judge(dict(row), "c")["passes"] and judge(dict(row), "c")["spills"]
    off = {**row, "g_low": -0.01}
    assert judge(dict(off), "c")["passes"] and not judge(dict(off), "c")["spills"]
    assert not judge(dict(off), "g")["passes"] and judge(dict(off), "g")["spills"]
    print("t1659 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1659"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    out.mkdir(parents=True, exist_ok=True)
    if args == ["power"]:
        return run_power(out)
    phase, dl = args
    {"control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
