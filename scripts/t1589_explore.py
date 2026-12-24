"""T1589 exploratory, written after the checks were seen: how far the first-line p moves with the one
subsample that sets the observed value. No tolerance uses it.
Usage: t1589_explore.py DL OUT.json"""
import json
import math
import random
import sys
from pathlib import Path

DL, OUT = sys.argv[1], sys.argv[2]
source = Path("scripts/t1589_reviewed.py").read_text().split("\nresult = {}\n")[0]
ns = {}
sys.argv = ["t1589_reviewed.py", DL, OUT]
exec(compile(source, "t1589_reviewed", "exec"), ns)

texts, _, _ = ns["texts_of"](ns["ON"], "own plant")
result = {}
for name, text in texts.items():
    if name == "planted":
        continue
    null = text.null(random.Random(f"{name} explore null"))
    ps = [(1 + sum(v >= real for v in null)) / 501
          for real in (text.first(random.Random(f"{name} sub {i}")) for i in range(500))]
    mean, sd = ns["mean_sd"](ps)
    ordered = sorted(ps)
    result[name] = {"mean": mean, "sd": sd, "low": ordered[12], "high": ordered[487],
                    "share_at_or_below_0.072": sum(p <= 36 / 501 + 1e-9 for p in ps) / len(ps)}
latin = result["latin"]["sd"]
result["latin"]["tolerance_with_this_term"] = 4 * math.sqrt(
    sum(p * (1 - p) / 500 + latin ** 2 for p in (0.072, 0.242))) + 0.0005
with open(OUT, "w") as handle:
    json.dump(result, handle, indent=1, sort_keys=True)
    handle.write("\n")
print(json.dumps(result, indent=1, sort_keys=True))
