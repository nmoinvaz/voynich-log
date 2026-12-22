"""Read the original and all-commas-joined panels with the same row scorers."""
import argparse
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t646_score as panel

ROOT = Path(__file__).resolve().parents[1] / "results"
ARCHIVE = ROOT / "t646"


class Jobs(panel.Run):
    def text(self, filename):
        job = "t630" if filename == "controls.json" else Path(filename).stem
        folder = self.d / job
        if not (folder / "done").is_file():
            raise ValueError(f"unfinished job {job}")
        return (folder / filename).read_text(encoding="utf-8")


def score(reader, key):
    result = getattr(panel, "r"+key)(reader)
    result["call"] = panel.call(result)
    return result


def verify(mutate):
    results = {}
    for name, subdir in (("ZL", "zl"), ("GC", "gc")):
        reader = panel.Run(ARCHIVE / subdir)
        for key in panel.ROWS + (panel.COVERED if name == "ZL" else []):
            results.setdefault(key, {})[name] = score(reader, key)
    if mutate:
        results["7b"]["GC"]["value"] = "changed"
    if panel.report(results, ARCHIVE / "plan.md").encode() != (ARCHIVE / "table.md").read_bytes():
        raise ValueError("original panel failed byte comparison")
    return results


def report(archive):
    joined = Jobs(ROOT / "t734/all")
    estimates = {k: score(joined, k) for k in panel.ROWS}
    print("# Word boundaries in the GC panel")
    print("\nThe original T646 bars and controls apply. Row 7b uses the original single-seed script here.")
    print("\n| Row | Claim | Original | Call | Joined | Call |\n|---|---|---|---|---|---|")
    for line in (ARCHIVE / "table.md").read_text().splitlines():
        fields = [v.strip() for v in line.split("|")[1:-1]]
        if not fields or fields[0] not in estimates:
            continue
        key, claim = fields[:2]
        old, new = archive[key]["GC"], estimates.pop(key)
        print(f"| {key} | {claim} | {old['value']} | {old['call']} | {new['value']} | {new['call']} |")
    if estimates:
        raise ValueError("unreported rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("control", "all"))
    parser.add_argument("--mutate", choices=("archive",))
    args = parser.parse_args()
    results = verify(args.mutate)
    if args.mode == "control":
        counts = Counter(results[key]["GC"]["call"] for key in panel.ROWS)
        print("T646 table reproduced byte for byte.\n\n| Original GC call | Rows |\n|---|---:|")
        for name, count in sorted(counts.items()):
            print(f"| {name} | {count} |")
    else:
        report(results)
