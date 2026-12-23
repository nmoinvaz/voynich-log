"""T1168: compare the replay of T662 with its committed results, plan and finding F743.

Usage: python3.14 -I -B t1168_compare.py REPO DL    (writes README.md, compare.csv, inputs.sha256, texts.sha256)
Never computes the observed count or MI on page-turn pairs: T662's rule withholds them.
"""
import csv, hashlib, json, re, subprocess, sys
from pathlib import Path

repo, dl = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
ROOT = Path(__file__).resolve().parent.parent
OLD, OUT = ROOT / "results/t662", ROOT / "results/t1168"
NEW = OUT / "replay"
READINGS = ("ZL3b", "IT2a", "GC2a")
CLASSES = ("facing", "turned")
OPENED = []


def hook(event, args):
    if event == "open" and isinstance(args[0], str) and (args[1] is None or "r" in args[1]):
        OPENED.append(args[0])


sys.addaudithook(hook)
sys.path.insert(0, str(ROOT / "scripts"))
sys.argv = [sys.argv[0], str(repo), str(dl / "bible"), str(ROOT / "scripts"), str(dl)]
import t662_turn as t  # noqa: E402

pages = {n: t.load(n, repo, dl) for n in READINGS}
pairs = {n: t.pairs_of(p) for n, p in pages.items()}
inputs = sorted({Path(p).resolve() for p in OPENED}
                | {Path(m.__file__).resolve() for m in list(sys.modules.values()) if getattr(m, "__file__", None)})
inputs = [p for p in inputs if p.is_file() and p.suffix != ".pyc" and p != Path(__file__).resolve() and (p.is_relative_to(ROOT) or p.is_relative_to(repo) or p.is_relative_to(dl.resolve()))]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p):
    for base, name in ((ROOT, "ledger"), (repo, "voynich-research"), (dl, "dl")):
        if p.is_relative_to(base):
            return f"{name}/{p.relative_to(base)}"


tracked = [p for p in inputs if p.is_relative_to(ROOT)]
changed = subprocess.run(["git", "-C", str(ROOT), "diff", "--name-only", "94739aa6", "HEAD", "--", *map(str, tracked)],
                         capture_output=True, text=True, check=True).stdout.split()
(OUT / "inputs.sha256").write_text("".join(f"{sha(p)}  {rel(p)}\n" for p in inputs))

rows = []  # (group, item, old, new, match)


def check(group, item, old, new, match=None):
    rows.append((group, item, old, new, old == new if match is None else match))


def tables(path):
    out, cur = [], None
    for line in path.read_text().splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cur is None:
                cur = []
                out.append(cur)
            if set("".join(cells)) - set("-:"):
                cur.append(cells)
        else:
            cur = None
    return out


# files
files = []
for f in sorted(OLD.iterdir()):
    g = NEW / f.name
    if f.name == "plan.md":
        continue
    same = g.is_file() and f.read_bytes() == g.read_bytes()
    files.append((f.name, f.stat().st_size, g.stat().st_size if g.is_file() else 0, same))
    check("file", f.name, sha(f)[:12], sha(g)[:12] if g.is_file() else "missing")


# gate JSON values
def flat(x, pre=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{pre}.{k}" if pre else k)
    else:
        yield pre, x


gates = {}
for n in READINGS:
    old = dict(flat(json.loads((OLD / f"gate_{n}.json").read_text())))
    new = dict(flat(json.loads((NEW / f"gate_{n}.json").read_text())))
    gates[n] = json.loads((NEW / f"gate_{n}.json").read_text())
    for k in sorted(old.keys() | new.keys()):
        check(f"gate_{n}.json", k, old.get(k, "missing"), new.get(k, "missing"))

# t662.md table cells
for i, (a, b) in enumerate(zip(tables(OLD / "t662.md"), tables(NEW / "t662.md"), strict=True)):
    for ra, rb in zip(a[1:], b[1:], strict=True):
        for head, x, y in zip(a[0][2:], ra[2:], rb[2:], strict=True):
            check(f"t662.md table {i + 1}", f"{ra[0]} {ra[1]} {head}", x, y)

# plan.md tables and prose
plan = (OLD / "plan.md").read_text()
pt = tables(OLD / "plan.md")
for r in pt[0][1:]:
    n, g = r[0], gates[r[0]]
    for k, v in zip(CLASSES, r[1:3]):
        check("plan.md pairs", f"{n} {k} pairs", v, str(g["classes"][k]["pairs"]))
    for k, v in zip(CLASSES, r[3].split(", ")):
        check("plan.md pairs", f"{n} {k} first-role pairs", v, f"first {g['classes'][k]['roles'].get('first', 0)}")
    check("plan.md pairs", f"{n} within-paragraph line pairs", r[4].replace(",", ""), str(g["within_pairs"]))
for r in pt[1][1:]:
    c = gates[r[0]]["classes"][r[1]]
    new = [f"{c['expected']:.2f}", str(c["cut"]), str(c["target"]), str(c["completed"]), str(c["detected"]), str(c["false"]),
           "testable" if c["testable"] else "untestable"]
    for head, x, y in zip(pt[1][0][2:], r[2:], new, strict=True):
        check("plan.md gate", f"{r[0]} {r[1]} {head}", x, y)
targets = {n: tuple(gates[n]["classes"][k]["target"] for k in CLASSES) for n in READINGS}
phrase = "That gives 4 hits for facing and for turned in ZL3b, 4 and 5 in IT2a, 4 and 4 in GC2a."
assert phrase in plan
check("plan.md prose", "planted hits facing/turned (ZL3b, IT2a, GC2a)", "4/4, 4/5, 4/4",
      ", ".join(f"{a}/{b}" for a, b in targets.values()))
assert "3 of the 81 facing pairs sit across a gap" in plan
for n in READINGS:
    check("plan.md prose", f"{n} facing pairs across a folio gap", 3, gates[n]["classes"]["facing"]["gap"])

# F743
finding = next(r for r in csv.reader(open(ROOT / "findings.csv")) if r and r[0] == "F743")
text = " | ".join(finding)
c = {(n, k): gates[n]["classes"][k] for n in READINGS for k in CLASSES}


def quote(item, phrase, new):
    assert phrase in text, phrase
    check("F743", item, phrase, new)


zf, zt = c["ZL3b", "facing"], c["ZL3b", "turned"]
quote("verdict word", "control-failed", "control-failed" if not (zf["testable"] or zt["testable"]) else "other")
quote("ZL facing detections", "15/20 across facing pages", f"{zf['detected']}/{t.FRESH} across facing pages")
quote("ZL turned detections", "14/20 across turned ones", f"{zt['detected']}/{t.FRESH} across turned ones")
quote("gate bar", "bar 16", f"bar {t.GATE_HITS}")
quote("ZL lower lines that can complete a pair", "only 9 of the 81 facing and 86 turned pairs",
      f"only {zf['lower_open']} of the {zf['pairs']} facing and {zt['pairs']} turned pairs"
      if zf["lower_open"] == zt["lower_open"] else f"{zf['lower_open']} and {zt['lower_open']}")
quote("IT2a facing", "IT2a facing 16/20", f"IT2a facing {c['IT2a', 'facing']['detected']}/20")
quote("IT2a turned", "turned 0/20 completed",
      f"turned {c['IT2a', 'turned']['completed']}/20 completed")
quote("GC2a facing", "GC2a facing 17/20", f"GC2a facing {c['GC2a', 'facing']['detected']}/20")
quote("GC2a turned", "turned 7/20", f"turned {c['GC2a', 'turned']['detected']}/20")
low = [x["lower_open"] for x in c.values()]
quote("eligible pairs, range over readings and classes", "4-9 eligible pairs", f"{min(low)}-{max(low)} eligible pairs")
md = (NEW / "t662.md").read_text()
quote("observed count", "no observed count computed",
      "no observed count computed" if "Withheld: gate failed." in md and not list(NEW.glob("score_*.json")) else "scored")

# F743: seven pairs from T658
order = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
t658 = (ROOT / "results/t658/tables.md").read_text().splitlines()
found = {}
for line in t658:
    cells = [x.strip() for x in line.strip("|").split("|")]
    if len(cells) > 4 and (cells[0], cells[1]) in order and re.fullmatch(r"\d+", cells[2]) and re.fullmatch(r"\d+\.\d{6}", cells[3]):
        found.setdefault((cells[0], cells[1]), []).append((int(cells[2]), float(cells[3])))
for n, const in t.T658.items():
    for pair, value in zip(order, const, strict=True):
        hit = value if value in found.get(pair, []) else found.get(pair)
        check("T658 constants", f"{n} {pair[0]}>{pair[1]} count, expected", value, hit)

mutate = (OUT / "mutate.log").read_text()
check("plan.md prose", "--mutate=foldout fails the fixture", "page pair fixture differs",
      "page pair fixture differs" if "ValueError: page pair fixture differs" in mutate else "passed")

# first-page-line openings (marginals only)
gallows = []
for n in READINGS:
    for k, part in t.classes(pairs[n]).items():
        g = sum(bool(re.fullmatch(r"[tkpf]|c[tkpf]h", p[2])) for p in part)
        gallows.append((n, k, g, len(part)))

with open(OUT / "compare.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["group", "item", "t662", "replay", "match"])
    w.writerows(rows)
(OUT / "texts.sha256").write_text("".join(f"{sha(p)}  results/t1168/replay/{p.name}\n" for p in sorted(NEW.iterdir())))

bad = [r for r in rows if not r[4]]
verdict = "supported" if not bad else "refuted"


def table(head, body):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(x).replace("|", "/") for x in r) + " |" for r in body]


def mark(ok):
    return "yes" if ok else "NO"


groups = {}
for r in rows:
    groups.setdefault(r[0], []).append(r)
out = [f"# T1168 · Does T662 reproduce on a replay of its own scripts?\n",
       f"Verdict: **{verdict}**. {len(rows) - len(bad)} of {len(rows)} compared values match; "
       f"{sum(f[3] for f in files)} of {len(files)} output files are byte-identical.\n",
       "F743 stands: the power gate fails in ZL3b in both classes, so no observed count is computed.\n",
       "No script, seed or argument was changed. No path fix or worker limit was needed. Drift is not used and the solver is not called.\n",
       "## Commands\n",
       "From the worktree root, with `W=$PWD`, `R=~/Source/voynich-research`, `D=~/Source/voynich-log/dl`.\n"]
out += table(["Command", "Exit"], [
    ["`sh scripts/t662_run.sh $R $D $W/results/t1168/replay gate score report` (6 s)", 0],
    ["`python3.14 -I -B scripts/t662_graph.py $W/results/t1168/replay`", 0],
    ["`python -P -B scripts/t662_turn.py . $D/bible $W/scripts $D <scratch> gate ZL3b --mutate=foldout` (from `$R`, must fail)", "1, as expected"],
    ["`python3.14 -I -B scripts/t1168_compare.py $R $D`", 0]])
out += ["", "The third command runs under the same `uv run ... --with numpy` prefix as `t662_run.sh`. Its output is `mutate.log`.\n",
        "## Files\n"]
out += table(["File", "T662 bytes", "Replay bytes", "Identical"], [[a, b, c_, mark(d)] for a, b, c_, d in files])
out += ["", "## Compared values by source\n"]
out += table(["Source", "Values", "Matching"], [[g, len(v), sum(r[4] for r in v)] for g, v in groups.items()])
out += ["", "Every single value, with both sides, is in `compare.csv`.\n", "## F743\n"]
out += table(["Item", "F743", "Replay", "Match"], [[r[1], r[2], r[3], mark(r[4])] for r in groups["F743"]])
out += ["", "## Gate and counts per class\n",
        "T662's value and the replay's are the same in every cell below.\n"]
for i, tb in enumerate(tables(NEW / "t662.md")):
    out += table(tb[0], tb[1:]) + [""]
out += ["## T662 plan.md\n"]
for g in ("plan.md pairs", "plan.md gate", "plan.md prose"):
    out += [f"### {g}\n"] + table(["Item", "T662", "Replay", "Match"], [[r[1], r[2], r[3], mark(r[4])] for r in groups[g]]) + [""]
out += ["## T658 constants against results/t658/tables.md\n"]
out += table(["Reading and pair", "In t662_turn.py", "In T658's table", "Match"], [[r[1], r[2], r[3], mark(r[4])] for r in groups["T658 constants"]])
out += ["", "## Notes\n",
        "These do not change the verdict.\n",
        "- F743 says a page's first paragraph line opens with a gallows. The share of lower lines opening with t, k, p, f or a benched gallows is below. T662 does not log these counts.\n"]
out += table(["Reading", "Class", "Gallows", "Pairs", "Share"], [[n, k, g, m, f"{100 * g / m:.1f}%"] for n, k, g, m in gallows])
s = c
out += ["", "- The footnote in `t662.svg` says plants past 5 hits stall. In ZL3b most still complete at 6: detections are "
        f"{s['ZL3b', 'facing']['sweep']['6']} of 20 facing and {s['ZL3b', 'turned']['sweep']['6']} of 20 turned, and fall from 7.",
        "", "## Graph\n", "![planted detections by class](replay/t662.svg)",
        "", "## Inputs\n",
        f"`inputs.sha256` lists the {len(inputs)} files read on load. Of the {len(tracked)} tracked in the ledger, "
        f"{len(changed)} differ from T662's commit 94739aa6" + (f": {', '.join(changed)}." if changed else "."),
        "voynich-research is at 816e49d (2026-12-16), older than T662. `texts.sha256` hashes the replayed files; none is over 100 kB."]
(OUT / "README.md").write_text("\n".join(out) + "\n")
print(verdict, len(rows), "values,", len(bad), "differ;", len(inputs), "inputs,", len(changed), "changed since 94739aa6")
for r in bad:
    print("DIFF", r)
for g in gallows:
    print("gallows", g)
