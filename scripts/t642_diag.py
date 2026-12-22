"""T642: why the reading-cell control failed. Score mode on the three reading cells only. Run from voynich-research
with t642.py's environment: t642_diag.py WORKTREE DL. Runs against t642.py as of commit 03f1f00, before the lookup fix."""
import collections, inspect, json, sys
from pathlib import Path
W, D = Path(sys.argv[1]), Path(sys.argv[2])
sys.argv = ["x", ".", str(D / "bible"), str(W / "scripts"), str(D)]; sys.path.insert(0, str(W / "scripts"))
import t642 as M  # noqa: E402

M.init((Path(".").resolve(), D / "bible", D))
folded = M.best_keys
src = inspect.getsource(folded)
raw = src.replace("n = c.translate(O.NORM)", "if c in lm.al: return lm.al.index(c)\n        n = c.translate(O.NORM)")
assert raw != src
exec(raw, M.__dict__); raw_first = M.best_keys  # T436's lookup: the model's own letter, folded only if it lacks it
reruns = {(r["text"], r["arm"], r["seed"]): r for r in json.loads((W / "results/t642/control.json").read_text())["reruns"]}
for spec in M.READING:
    b = M.build(spec); found = b["stored"]["score"]; al = b["lm"].al
    a, best = folded(b)[0], raw_first(b)[0]
    ts, obj = M.scored(b, best)
    print(*spec, f"model letters {''.join(al)}; units changed by the lookup {sum(x != y for x, y in zip(a, best))};",
          f"best {ts:.6f} found {found:.6f} gap {abs(ts - found) / abs(found):.4%}; objective best {obj:.6f}; best acc {M.accuracy(b, best):.4f}")
    if spec in reruns:
        r = reruns[spec]; F = r["key"]; n = collections.Counter(x for x in b["seq"] if x >= 0)
        diff = [i for i in range(len(best)) if F[i] != best[i]]
        print(f"  found key differs on {len(diff)}/{len(best)} units, {sum(n[i] for i in diff) / sum(n.values()):.4f} of fit tokens,",
              f"median {sorted(n[i] for i in diff)[len(diff) // 2]} tokens against {sorted(n.values())[len(n) // 2]} overall; found objective {r['found_obj']:.6f}")
    M.done(b)
