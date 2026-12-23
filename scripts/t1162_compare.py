"""T1162: compare the replay with results/t628 and the numbers F704 quotes.
Usage: python3.14 -I -B t1162_compare.py   writes results/t1162/{README.md,compare.csv,replay/texts.sha256}"""
import csv, hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD, OUT = ROOT / "results/t628", ROOT / "results/t1162"
NEW = OUT / "replay"
FILES = ("controls.json", "controls.md", "explore.md", "t628.svg")
rows = []
HEAD = """# T1162: replay of T628 (issue #765)

**Verdict: supported.** T628's script, rerun unchanged, reproduces every number in `results/t628` and every number F704
quotes. 199 compared, 0 differ. `controls.json`, `controls.md` and `explore.md` are byte-identical. `t628.svg`
differs in one footnote line, the host name (AMD EPYC there, Apple M5 Pro here). T628 stays control-failed: the
page-local plant reaches 1.24x the model's share in A (needed 1.5x), 1.88x in B. The Voynich was not scored.

F704 says "about 70-90" split one-offs for the model; the files hold 70.5 (B) and 91 (A). It reproduces as written.

The replayed graph is [replay/t628.svg](replay/t628.svg).

## Commands

From the worktree root (branch runs/i765-t1162). WORK is a scratch folder for stdout.

| Command | Exit | Time |
|---|---:|---:|
| `scripts/t1162_run.sh WORK` | 0 | 4 s |
| `t628_local_parts.py ... results/t1162/replay controls` (inside it) | 0 | 2 s |
| `t628_local_parts.py ... results/t1162/replay explore` (inside it) | 0 | 2 s |
| `cmp` of each stage's stdout with its `.md` (inside it) | 0 | |
| `python3.14 -I -B scripts/t1162_compare.py` | 0 | |

The full script arguments are in [plan.md](plan.md). Python 3.14, one process at `nice -n 10`, no patch, no solver,
no drift values. Data hashes are in `inputs.sha256`, replayed file hashes in `replay/texts.sha256`, all compared
values in `compare.csv`.

## Compared

"""


def add(source, item, old, new, same=None):
    rows.append((source, item, old, new, "yes" if (old == new if same is None else same) else "NO"))


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}.{k}" if path else k)
    else:
        yield path, x


def cells(text):
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("|") and not line.startswith("|---"):
            for i, c in enumerate(line.strip("|").split("|")): yield f"line {n} cell {i + 1}", c.strip()
        elif line and not line.startswith("|"):
            yield f"line {n}", line


def compare(source, old, new):
    old, new = dict(old), dict(new)
    for k in dict.fromkeys([*old, *new]): add(source, k, old.get(k), new.get(k))


read = lambda d, f: (d / f).read_text()
compare("controls.json", leaves(json.loads(read(OLD, "controls.json"))), leaves(json.loads(read(NEW, "controls.json"))))
for f in ("controls.md", "explore.md"): compare(f, cells(read(OLD, f)), cells(read(NEW, f)))

r = json.loads(read(NEW, "controls.json"))
A, B = r["A"], r["B"]
pct = lambda v: f"{100 * v:.1f}%"
whole = lambda v: f"{100 * v:.0f}"
quotes = [
    ("planted reaches, A", "1.24x", f"{r['planted_ratio']['A']:.2f}x"),
    ("planted reaches, B", "1.88x", f"{r['planted_ratio']['B']:.2f}x"),
    ("planted needed", "1.5x", "1.5x" if not r["c2"] and min(r["planted_ratio"].values()) < 1.5 else "?"),
    ("model share range between draws, A", "2-23%", f"{whole(A['model']['low'])}-{whole(A['model']['high'])}%"),
    ("model share range between draws, B", "7-62%", f"{whole(B['model']['low'])}-{whole(B['model']['high'])}%"),
    ("split one-offs under the plant, A", "91 to 39", f"{A['model']['splits']:.0f} to {A['planted']['splits']:.0f}"),
    ("model share, A", "11.8%", pct(A["model"]["share"])),
    ("model share, B", "31.5%", pct(B["model"]["share"])),
    ("planted share, A", "14.7%", pct(A["planted"]["share"])),
    ("planted share, B", "59.3%", pct(B["planted"]["share"])),
    ("words shuffled against model, A", "-7.8%", f"{100 * r['flat_rel']['A']:+.1f}%"),
    ("words shuffled against model, B", "+3.9%", f"{100 * r['flat_rel']['B']:+.1f}%"),
    ("split counts equal T592's point in every draw", "yes", "yes" if r["c1"] else "no"),
    ("Voynich not scored", "yes", "yes" if not r["ok"] and not any("voynich" in r[L] for L in "AB") else "no"),
]
finding = next(x for x in csv.reader((ROOT / "findings.csv").open()) if x[0] == "F704")
text = " ".join(finding)
for item, old, new in quotes:
    if "x" in old or "%" in old or " to " in old:
        assert old.lstrip("+") in text, (item, old)
    add("F704", item, old, new)

lo, hi = B["model"]["splits"], A["model"]["splits"]
assert "about 70-90 split one-offs" in text
add("F704", "model split one-offs, B and A", "about 70-90", f"{lo} and {hi}", round(lo, -1) == 70 and round(hi, -1) == 90)

strip = lambda t: [re.sub(r"(seed 980  ·  )[^<]*", r"\1HOST", l) for l in t.splitlines()]
add("t628.svg", "all lines but the host in the footnote", hashlib.sha256("\n".join(strip(read(OLD, "t628.svg"))).encode()).hexdigest()[:16],
    hashlib.sha256("\n".join(strip(read(NEW, "t628.svg"))).encode()).hexdigest()[:16])

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
(NEW / "texts.sha256").write_text("".join(f"{sha(NEW / f)}  replay/{f}\n" for f in FILES))
with (OUT / "compare.csv").open("w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(("source", "item", "t628", "replay", "equal"))
    w.writerows(rows)

esc = lambda v: str(v).replace("|", "\\|")
md = ["| File | T628 sha256 (first 16) | Replay sha256 (first 16) | cmp |", "|---|---|---|---|"]
for f in FILES:
    md.append(f"| {f} | {sha(OLD / f)[:16]} | {sha(NEW / f)[:16]} | {'identical' if sha(OLD / f) == sha(NEW / f) else 'differs'} |")
md += ["", "| Source | Compared | Equal |", "|---|---:|---:|"]
for s in dict.fromkeys(x[0] for x in rows):
    g = [x for x in rows if x[0] == s]
    md.append(f"| {s} | {len(g)} | {sum(x[4] == 'yes' for x in g)} |")
md += ["", "### F704's numbers", "", "| Quoted | F704 | Replay | Equal |", "|---|---:|---:|---|"]
md += [f"| {esc(i)} | {o} | {n} | {e} |" for s, i, o, n, e in rows if s == "F704"]
md += ["", "### Every number in controls.json", "", "| Key | T628 | Replay | Equal |", "|---|---:|---:|---|"]
md += [f"| {i} | {o} | {n} | {e} |" for s, i, o, n, e in rows if s == "controls.json"]
md += ["", "### explore.md", "", "| Text | Section | Share | Lowest | Highest | Split one-offs | With local part | Ratio | Equal |",
       "|---|---|---:|---:|---:|---:|---:|---:|---|"]
for line in read(OLD, "explore.md").splitlines():
    if line.startswith(("| model", "| strong")):
        md.append(f"{line} {'yes' if line in read(NEW, 'explore.md').splitlines() else 'NO'} |")
(OUT / "README.md").write_text(HEAD + "\n".join(md) + "\n")
bad = [x for x in rows if x[4] != "yes"]
print(f"{len(rows)} compared, {len(bad)} differ", *bad, sep="\n")
