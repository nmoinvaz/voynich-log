"""Compare the T1238 replay with results/t805 and with the numbers in F898. Run from the worktree root.
Writes results/t1238/compare.md and replay/texts.sha256."""
import csv, hashlib, json
from pathlib import Path

old, new, out = Path("results/t805"), Path("results/t1238/replay"), Path("results/t1238")
files = [f"{k}_{r}.json" for k in ("calib", "gate", "placebo") for r in ("ZL3b", "IT2a")] + ["score.json", "REPORT.md", "t805.svg"]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

rows = [(f, sha(old / f), sha(new / f)) for f in files]
(new / "texts.sha256").write_text("".join(f"{n}  results/t1238/replay/{f}\n" for f, _, n in rows))
md = ["## Files", "", "| File | Byte-identical |", "|---|---|"] + [f"| {f} | {'yes' if a == b else 'NO'} |" for f, a, b in rows]

J = lambda f: json.loads((new / f).read_text())
score = J("score.json")
gate = {r: J(f"gate_{r}.json") for r in ("ZL3b", "IT2a")}
pl = {r: J(f"placebo_{r}.json") for r in ("ZL3b", "IT2a")}
ob = score["readings"]
checks = [("call", "many-strings", score["call"])]
logged = dict(ZL3b=dict(R="2.222", mean="2.150", bar="2.250", X=120, D=54, top5=19, top5bar=18, rep=3, repbar=4, conc=20, spread=20),
              IT2a=dict(R="2.240", mean="2.140", bar="2.244", X=112, D=50, top5=18, top5bar=18, rep=3, repbar=4, conc=17, spread=20))
for r, v in logged.items():
    o = ob[r]
    got = dict(R=f"{o['R']['R']:.3f}", mean=f"{o['R']['null_mean']:.3f}", bar=f"{o['R']['bar']:.3f}", X=o["R"]["X"], D=o["R"]["D"],
               top5=o["top5"]["obs"], top5bar=o["top5"]["bar"], rep=o["rep"]["obs"], repbar=o["rep"]["bar"],
               conc=gate[r]["conc"]["detected"], spread=gate[r]["spread"]["detected"])
    checks += [(f"{r} {k}", v[k], got[k]) for k in v]
    checks.append((f"{r} Timm texts above bar, of 20", 1, sum(t["above"] for t in pl[r]["timm"])))
    checks.append((f"{r} A above bar", False, pl[r]["A"]["above"]))
    spread = [p["X"] / p["D"] for p in gate[r]["spread"]["planted"]]
    checks.append((f"{r} observed R above all 20 spread plants", True, all(o["R"]["R"] > x for x in spread)))
conc = [p["X"] / p["D"] for p in gate["IT2a"]["conc"]["planted"]]
r = ob["IT2a"]["R"]
checks.append(("IT2a observed R inside concentrated-plant range", True, min(conc) <= r["R"] <= max(conc)))
checks.append(("IT2a R under its bar by", "0.004", f"{r['bar'] - r['R']:.3f}"))
md += ["", "## F898 numbers", "", "| Number | Logged | Replayed | Match |", "|---|---|---|---|"]
md += [f"| {n} | {a} | {b} | {'yes' if a == b else 'NO'} |" for n, a, b in checks]
(out / "compare.md").write_text("\n".join(md) + "\n")
print("files identical", sum(a == b for _, a, b in rows), "of", len(rows))
print("numbers matching", sum(a == b for _, a, b in checks), "of", len(checks))
