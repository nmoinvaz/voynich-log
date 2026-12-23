"""Exploratory, after the results were seen: binding-order slopes over 20 more scribe seeds, and a
check that the T289 generator with no joins writes the T286 text. Usage: t1486_explore.py REPO"""
import ast
import json
import random
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1486_reviewed as R  # noqa: E402

repo = Path(sys.argv[1]).expanduser().resolve()
pages = R.scribe(repo)

tree = ast.parse((HERE / "t286_near_pen.py").read_text())
function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "fabriquer")
space = {"random": random}
exec(compile(ast.Module(body=[function], type_ignores=[]), "t286_near_pen.py", "exec"), space)
first, second = sys.modules["fabriquer"], sys.modules["fabriquer2"]
best = next(n.value for n in ast.parse((HERE / "t289_fuse.py").read_text()).body
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "BEST")
settings = json.loads(best.args[0].value)
plan, reserve, _ = second.section("B", settings["reserve"])
same = all(space["fabriquer"](first, plan, reserve, settings, s, 0.8, 60) == pages(s) for s in R.SEEDS)
print("T286 and T289 generators agree on seeds 21-23:", same)

R.SEEDS, R.DRAWS = tuple(range(24, 44)), 1
rows = R.main(repo, "keep")["rows"]
voynich = rows["Voynich|unknown"][0]
for kind in R.ORDERS:
    slopes = [rows[f"Scribe seed {s}|{kind}"][0] for s in R.SEEDS]
    print(f"{kind}: seeds 24-43 mean {statistics.mean(slopes):+.3f} sd {statistics.stdev(slopes):.3f} "
          f"min {min(slopes):+.3f} max {max(slopes):+.3f} positive {sum(s > 0 for s in slopes)}/20")
    if kind == "nesting order":
        print(f"nesting-order seeds below the Voynich slope {voynich:+.3f}: {sum(s < voynich for s in slopes)}/20")
