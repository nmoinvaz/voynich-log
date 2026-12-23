"""T1155: compare the replay with results/t550, the grid texts at 6b9743d and row F634.
Usage: PYTHONHASHSEED=0 python3.14 -P -s -B scripts/t1155_compare.py"""
import hashlib, json, re, statistics, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
W = Path(__file__).resolve().parent.parent
OLD, NEW = W / "results/t550", W / "results/t1155/replay"
sys.path.insert(0, str(W / "scripts"))
COMMIT, bad = "6b9743d", []


def say(ok, *what):
    print("same" if ok else "DIFF", *what)
    if not ok: bad.append(what)


def strip(x):
    if isinstance(x, dict): return {k: strip(v) for k, v in x.items() if k != "seconds"}
    return [strip(v) for v in x] if isinstance(x, list) else x


def leaves(x): return sum(map(leaves, x.values() if isinstance(x, dict) else x)) if isinstance(x, (dict, list)) else 1


for n in ("controls.json", "controls.md", "recover.json", "t550.md", "t550.svg", "grid.json", "hidden.json"):
    a, b = (OLD / n).read_text(), (NEW / n).read_text()
    print("bytes", n, "identical" if a == b else "differ")
    if n.endswith(".json"):
        x, y = strip(json.loads(a)), strip(json.loads(b))
        say(x == y, n, f"{leaves(x)} values without seconds")
    elif n == "t550.md":  # the last section was added by hand, the report script does not write it
        say(a.startswith(b), n, "generated part is a prefix of the old file")
    elif n == "t550.svg":  # the footnote names the host and date
        x, y = [re.findall(r"<title>[^<]*</title>", t) for t in (a, b)]
        say(x == y, n, f"{len(x)} cell titles")
    else: say(a == b, n)

# the old log has seconds as the second figure of each progress line, counts lines as two workers finished,
# and has no controls section
log = lambda p: sorted(re.sub(r"^\d+ / \d+ |(?<=\d, )\d+(?=, \d\.\d+, \d{4}, )", "", l) for l in p.read_text().split("== grid", 1)[1].splitlines()[1:] if not l.startswith("== "))
a = log(OLD / "run.log")
say(a == log(NEW / "run.log"), f"run.log from grid on, without seconds and counts, {len(a)} lines sorted")

sha = lambda b: hashlib.sha256(b).hexdigest()
texts = sorted(p for d in ("grid", "hidden") for p in (NEW / d).iterdir())
(NEW / "texts.sha256").write_text("".join(f"{sha(p.read_bytes())}  {p.relative_to(NEW)}\n" for p in texts))
git = lambda *a: subprocess.run(["git", "-C", str(W), *a], capture_output=True, check=True).stdout
old = [f for d in ("grid", "hidden") for f in git("ls-tree", "-r", "--name-only", COMMIT, f"results/t550/{d}").decode().split()]
say(sorted(f.removeprefix("results/t550/") for f in old) == [str(p.relative_to(NEW)) for p in texts], f"{len(texts)} text files, names")
n = sum((NEW / f.removeprefix("results/t550/")).read_bytes() == git("show", f"{COMMIT}:{f}") for f in old)
say(n == len(old), f"{n}/{len(old)} text files byte-identical to {COMMIT}")
pairs = [(p, p.with_name(p.name.replace("_s30_", "_s35_"))) for p in texts if "grid" in p.parts and "_s30_" in p.name]
for kind in (".lines.jsonl", ".layout.json"):
    xs = [(a, b) for a, b in pairs if a.name.endswith(kind)]
    say(sum(a.read_bytes() == b.read_bytes() for a, b in xs) == len(xs) == 12, f"{len(xs)} s 3 / s 3.5 pairs identical, {kind}")

# the imported scripts read REPO BIBLES WORK DL from argv
D = str(Path.home() / "Source/voynich-log/dl")
sys.argv = ["t550", str(Path.home() / "Source/voynich-research"), D + "/bible", tempfile.gettempdir(), D, str(NEW), D]
import t550_budget as B  # noqa: E402
B.setup()
for s in B.S_GRID:
    B.M.R.use(s)
    w = sorted(B.N.cipher.CARD_WEIGHTS[False].values(), reverse=True)
    print("deck", s, w, f"first share {w[0] / sum(w):.1%}")

G = json.loads((NEW / "grid.json").read_text())
med = statistics.median
cell = {(s, f): [G[B.key((s, f, "B", i))] for i in B.FIT] for s in B.S_GRID for f in B.F_GRID}
m = lambda k, get: med(map(get, cell[k]))
col = lambda f, get: [m((s, f), get) for s in B.S_GRID]
types = lambda x: x["t448"]["types"]
for f in B.F_GRID:
    t = col(f, types)
    print("f", f, f"types {min(t):,.0f}-{max(t):,.0f}, spread over deck {max(t) / min(t) - 1:.2%}")
for s in B.S_GRID:
    print("s", s, f"types f .06 to .2 {m((s, .2), types) / m((s, .06), types) - 1:+.1%}")
for name, get, fmt in (("h2 chars", lambda x: x["gates"]["h2c"], "{:.3f}"), ("split", lambda x: x["split"], "{:.1%}"),
                       ("singletons f .06", None, "{:.1%}"), ("singletons f .2", None, "{:.1%}")):
    xs = [m(k, get) for k in cell] if get else col(float(name.split()[-1]), lambda x: x["gates"]["single"])
    print(name, fmt.format(min(xs)), "to", fmt.format(max(xs)))
print("reader, lowest of all grid and hidden texts", f"{min(x['recovered'] for x in [*G.values(), *json.loads((NEW / 'hidden.json').read_text()).values()]):.2%}")
r, c = json.loads((NEW / "recover.json").read_text()), json.loads((NEW / "controls.json").read_text())
print("recover", r["hidden"], "picked", r["picked"], "pass", r["pass"], "| controls", c)
print("differences:", len(bad))
sys.exit(bool(bad))
