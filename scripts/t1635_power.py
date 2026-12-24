"""How near the control was to its bar, and what B's draws can list. Written after the control failed;
decides nothing. It reads no position in A's manuscript order and makes no Q of B.

Usage: t1635_power.py DL [--out DIR]
"""
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1635  # noqa: E402

STORED = ROOT / "results" / "t1635"
MANY = 1000


def main():
    args = sys.argv[1:]
    out = Path(args[2]) if args[1:2] == ["--out"] else STORED
    lines = t1635.read_gc(args[0])
    a, b = t1635.language(lines, "A"), t1635.language(lines, "B")
    lists = t1635.checked(STORED, "GC2a", "A", a)
    t1635.set_families(lists)
    control = json.loads((STORED / "control.json").read_text())
    null = t1635.t1633.null_rows(a, lists)
    pool = t1635.t1633.Pool(null)
    if pool.sd != control["sd"]:
        raise ValueError("the null differs from the control's")
    rows = t1635.copies(a, lists, control["strengths"], "power", MANY)
    qs = [pool.q(row) for row in rows]
    passes = sum(pool.p(row) < t1635.REFUTE_P for row in rows)
    counts = [0] * (int(pool.null[-1]) + 1)
    for value in pool.null:
        counts[int(value)] += 1
    held, sizes = Counter(), Counter()
    for k in range(t1635.DRAWS):
        keys = list(t1635.relist(t1635.draw(b, len(a), k)))
        held.update(keys)
        sizes[len(keys)] += 1
    data = {"copies": MANY, "passes": passes, "median_Q": statistics.median(qs), "null_counts": counts,
            "B_draws_holding": dict(held), "B_draws_by_class_count": {str(n): sizes[n] for n in sorted(sizes)}}
    out.mkdir(parents=True, exist_ok=True)
    t1635.t1600.dump(out, "power.json", data)
    md = ["# T1635 after the control", "",
          "Written after the control failed. It decides nothing and changes no bar. No observed D of A and no Q "
          "of B is computed.", "",
          f"The control's plant, on {MANY:,} more shuffled copies of A: p below .01 in **{passes:,}** "
          f"({100 * passes / MANY:.1f}%), median Q {data['median_Q']:.2f}. The bar was 18 of 20 copies, 90%.", "",
          f"What the {t1635.DRAWS} draws of B at A's size list, from type counts alone:", "",
          "| Class | Draws holding it | A holds it |", "|---|---:|---|"]
    md += [f"| `{key}` | {n} | {'yes' if key in lists else 'no'} |" for key, n in held.most_common()]
    md += [f"| `{key}` | 0 | yes |" for key in lists if key not in held]
    md += ["", "| Classes in a draw | Draws |", "|---:|---:|"]
    md += [f"| {n} | {sizes[n]} |" for n in sorted(sizes)]
    (out / "power.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
