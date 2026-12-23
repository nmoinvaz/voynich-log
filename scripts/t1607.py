"""T1607: T1600 with the planted shift at the full ZL3b effect. Method: results/t1607/plan.md.

Usage: t1607.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402

LOGGED = json.loads((ROOT / "results" / "t1600" / "control.json").read_text())
POWER = 1.5
calibrate_t1600, dump_t1600 = t1600.calibrate, t1600.dump


def powered(glyph, target):
    return target >= POWER * LOGGED[glyph]["q99"]


def calibrate(lines, pairs, glyph, half):
    """t1600.run_control passes half the ZL3b D; plant all of it."""
    target = 2 * half
    if target != LOGGED[glyph]["zl_D"] or not powered(glyph, target):
        raise ValueError(f"{glyph}: target {target!r} differs from the plan")
    return calibrate_t1600(lines, pairs, glyph, target)


def dump(out, name, data):
    if name == "control.json":
        for glyph, row in data.items():
            if row["q99"] != LOGGED[glyph]["q99"]:
                raise ValueError(f"{glyph}: null q99 {row['q99']!r} differs from T1600's")
            row["target"] = row["zl_D"]
    dump_t1600(out, name, data)


def check():
    t1600.check()
    assert all(powered(g, LOGGED[g]["zl_D"]) for g in t1600.GLYPH_PAIRS)
    assert not powered("o", 1.4 * LOGGED["o"]["q99"])
    real, seen = t1600.dump, []
    globals()["dump_t1600"] = lambda out, name, data: seen.append(data)
    row = {"q99": LOGGED["ch"]["q99"], "zl_D": 0.5, "target": 0.25}
    dump(None, "control.json", {"ch": row})
    assert seen[0]["ch"]["target"] == 0.5 and t1600.dump is real
    globals()["dump_t1600"] = real
    print("wrapper check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1607"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    t1600.calibrate, t1600.dump = calibrate, dump
    {"pairs": t1600.run_pairs, "control": t1600.run_control, "score": t1600.run_score}[phase](dl, out)
    md = out / f"{phase}.md"
    md.write_text(md.read_text(encoding="utf-8").replace("# T1600 ", "# T1607 ", 1), encoding="utf-8")


if __name__ == "__main__":
    main()
