"""T1842: power of the window's letter models and keys with gibbs_t1841. Plan: results/t1842/plan.md.

Usage (from the repo root; DL is ~/Source/voynich-log/dl):
  PYTHONHASHSEED=0 python3.14 -B -s scripts/t1842_score.py DL OUT
Reads DL/t1842_runs (each control's best restart) and DL/t1842_problems; writes OUT/controls.csv, power.csv and
verdict.json. Each control's accuracy is recomputed from its report and problem files and must equal the sprite's.
Nothing written holds cipher text."""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
argv, sys.argv = sys.argv, sys.argv[:1]
import t1820_window as W  # noqa: E402
sys.argv = argv

BAR, CELLS, NEED, RUNS = .80, 6, 90, 80


def main(a):
    dl, out = Path(a[0]), Path(a[1])
    runs, probs = dl / "t1842_runs", dl / "t1842_problems"
    rows, mismatched = [], []
    for f in sorted(runs.glob("control-*.json")):
        r = json.loads(f.read_text())
        body = (probs / f"{r['problem']}.txt").read_text(encoding="utf-8")
        lines = json.loads((probs / f"{r['problem']}.lines.json").read_text())
        truth = [json.loads(x) for x in (probs / f"{r['problem']}.truth.jsonl").read_text(encoding="utf-8").splitlines()]
        _, spans, joint = W.reading(body, lines, f.with_suffix(".report").read_text(encoding="utf-8"))
        acc = W.A.score(truth, spans)["acc"]
        if acc != r["accuracy"] or joint != r["joint"]:
            mismatched.append(r["run_id"])
        rows.append(dict(run_id=r["run_id"], model=r["model"], key=r["key"], part=r["part"], noisy=int(r["noisy"]),
                         accuracy=acc, passes=acc >= BAR, machine=r["machine"]))
    assert len(rows) == RUNS, f"{len(rows)} control runs, not {RUNS}"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "controls.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    pairs = []
    for model in dict.fromkeys(r["model"] for r in rows):
        for key in ("one", "two"):
            mine = {(r["part"], r["noisy"]): r["accuracy"] for r in rows if (r["model"], r["key"]) == (model, key)}
            assert len(mine) == 4, f"{model} {key}: {len(mine)} controls"
            pairs.append(dict(model=model, key=key, A=mine["A", 0], B=mine["B", 0], A_noisy=mine["A", 1],
                              B_noisy=mine["B", 1], lowest=min(mine.values()),
                              power=all(v >= BAR for v in mine.values())))
    with open(out / "power.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0]))
        w.writeheader()
        w.writerows(pairs)
    cells = CELLS * sum(p["power"] for p in pairs)
    verdict = dict(verdict="supported" if cells >= NEED else "refuted", cells_with_power=cells, cells=CELLS * len(pairs),
                   need=NEED, pairs_with_power=sum(p["power"] for p in pairs), pairs=len(pairs),
                   clean_passing=sum(r["passes"] for r in rows if not r["noisy"]),
                   noisy_passing=sum(r["passes"] for r in rows if r["noisy"]),
                   noisy_highest=max(r["accuracy"] for r in rows if r["noisy"]), recomputed_mismatches=mismatched)
    (out / "verdict.json").write_text(json.dumps(verdict, indent=1) + "\n")
    print(json.dumps(verdict))
    return 1 if mismatched else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
