"""Outside the plan: the forecast's 1,000 shifted copies under the add-one-half correction.

Made-up copies only; no observed value is computed. Usage: t1746_half.py IT2a|GC2a DL [--out DIR]
"""
import sys
from pathlib import Path

import t1746 as task


def main():
    task.t1696.below_normal()
    args = sys.argv[1:]
    out = task.ROOT / "results" / "t1746"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    name, dl = args
    null = task.Null(task.committed(dl, name, out))
    rows = task.summary(task.arm(null, task.FORECAST_SEED, task.COPIES, task.SHIFT, half=True))
    task.t1696.dump(out, f"half_{name}.json", {**rows, "shift": task.SHIFT, "need": task.NEED_COPIES})


if __name__ == "__main__":
    main()
