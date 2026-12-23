"""T1652 step 1: sh/ch twins from mid-line type counts. No next word is read.

Usage: t1652_twins.py DL
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t442_load  # noqa: E402

FILES = {"IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}


def read(dl, name):
    """T1607's loader: paragraph lines of 4 or more kept words."""
    table = t442_load.tables()["GC"] if name == "GC2a" else None
    with open(Path(dl) / "ivtff" / FILES[name], encoding="utf-8") as f:
        return t1600.load(f, table)


def main():
    out = ROOT / "results" / "t1652"
    data, md = {}, ["# T1652 sh/ch twins", "",
                    "Mid-line type counts, both forms 30 or more times. No next word is read.", ""]
    for name in FILES:
        counts = t1600.mid_counts(read(sys.argv[1], name))
        pairs = [[a, b, counts[a], counts[b]] for a, b in t1600.twins(counts)["ch"]]
        data[name] = pairs
        md += [f"## {name}: {len(pairs)} twin pairs", "", "| ch word | sh word | ch tokens | sh tokens |",
               "|---|---|---:|---:|"]
        md += [f"| `{a}` | `{b}` | {m} | {n} |" for a, b, m, n in pairs] + [""]
    (out / "twins.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (out / "twins.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
