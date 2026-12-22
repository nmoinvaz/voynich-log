"""T970: compare a T535 replay with the logged files. Usage: t970_compare.py REPLAY_DIR (from the worktree root)"""
import csv, hashlib, json, re, statistics, subprocess, sys
from pathlib import Path

new, old, out = Path(sys.argv[1]), Path("results/t535"), Path("results/t970")
rep = out / "replay"; rep.mkdir(parents=True, exist_ok=True)

print("## texts")
sums, same = [], {}
files = [p.relative_to(new).as_posix() for p in sorted(new.rglob("*")) if p.name.endswith((".lines.jsonl", ".layout.json"))]
for f in files:
    a = (new / f).read_bytes()
    b = (subprocess.check_output(["git", "show", f"5926a63:results/t535/{f}"]) if f.startswith("ablation/") else (old / f).read_bytes())
    k = "ablation" if f.startswith("ablation/") else "verdict"
    n = same.setdefault(k, [0, 0]); n[0] += a == b; n[1] += 1
    sums.append(f"{hashlib.sha256(a).hexdigest()}  {f}")
(out / "texts.sha256").write_text("\n".join(sums) + "\n")
print(same)

print("## files")
for f in ("t535.json", "controls.md", "t535.md", "t535.svg", "run.log"):
    a, b = (new / f).read_text(), (old / f).read_text()
    print(f, "identical" if a == b else "differs", "| sorted lines identical" if sorted(a.split("\n")) == sorted(b.split("\n")) else "")
    (rep / f).write_text(a)


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{p}/{i}")
    else: yield p, x


J, K = dict(leaves(json.load(open(old / "t535.json")))), dict(leaves(json.load(open(new / "t535.json"))))
diff = [k for k in J.keys() | K.keys() if J.get(k, "missing") != K.get(k, "missing")]
print("json leaves", len(J), len(K), "differing", len(diff), sorted(diff)[:20])

NUM = re.compile(r"[+-]?\d[\d,]*(?:\.\d+)?%?")
A, B = (old / "t535.md").read_text().split("## Reading")[0], (new / "t535.md").read_text().split("## Reading")[0]
rows, head = [], ""
for i, (a, b) in enumerate(zip(A.split("\n"), B.split("\n")), 1):
    if a.startswith("#"): head = a.lstrip("# ")
    x, y = NUM.findall(a), NUM.findall(b)
    assert len(x) == len(y), i
    label = a.split("|")[1].strip() if a.startswith("|") else a[:40]
    rows += [(i, head, label, j, u, v, "yes" if u == v else "NO") for j, (u, v) in enumerate(zip(x, y), 1)]
assert len(A.split("\n")) == len(B.split("\n"))
with open(out / "numbers.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("t535.md line", "section", "row", "number in row", "logged", "replayed", "match")); w.writerows(rows)
print("t535.md numbers", len(rows), "differing", sum(r[-1] == "NO" for r in rows))

print("## F606 and Reading, computed from the replayed json")
R = json.load(open(new / "t535.json")); V = R["voynich"]
run = lambda a, L, s: R["runs"][f"{a}|{L}|{s}"]
F = {L: [run("full", L, s) for s in range(610, 615)] for L in "BA"}
med = lambda xs, f: statistics.median(map(f, xs))
P = json.load(open("results/t531/t531.json"))
for L in "BA":
    x = F[L]
    print(L, "misses", [len(y["misses"]) for y in x], med(x, lambda y: len(y["misses"])))
    print(L, "edge %+.3f voy %+.3f T531 %+.3f" % (med(x, lambda y: y["gates"]["edge"]), V[L]["gates"]["edge"],
          statistics.median(P["verdict_runs"][f"{L}|0.4|0.08|{s}"]["gates"]["edge"] for s in range(580, 585))))
    print(L, "drift %+.3f near %+.1f%% voy %+.1f%%" % (med(x, lambda y: y["t448"]["drift"][0]), 100 * med(x, lambda y: y["near"]), 100 * V[L]["near"]))
    print(L, "types %.0f voy %.0f split %.1f%% voy %.1f%% h2c %.3f voy %.3f" % (med(x, lambda y: y["t448"]["types"]), V[L]["t448"]["types"],
          100 * med(x, lambda y: y["split"]), 100 * V[L]["split"], med(x, lambda y: y["gates"]["h2c"]), V[L]["gates"]["h2c"]))
    print(L, "seeds missing", {k: sum(k in y["misses"] for y in x) for k in ("edge", "R", "near", "halves", "types")})
print("lowest recovery %.4f%%" % (100 * min(y["recovered"] for x in F.values() for y in x)))
print("seed 610 B drift", F["B"][0]["t448"]["drift"][0])
for a in ("full", "h0", "r0", "f0"):
    xs = [run(a, "B", s) for s in range(610, 613)]
    ms = [y["misses"] for y in xs]
    print(a, "median misses", statistics.median(map(len, ms)), "types %.0f" % med(xs, lambda y: y["t448"]["types"]),
          {k: sum(k in m for m in ms) for k in sorted(set(sum(ms, [])))})
