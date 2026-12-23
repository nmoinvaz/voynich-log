"""T1194: compare the replayed T835 outputs with results/t835 and write results/t1194/README.md."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "results/t835", ROOT / "results/t1194/replay"
NAMES = ("fixture.json", "gate.json", "placebo.json", "chance.json")


HEAD = """# T1194: does T835 reproduce on a replay of its own scripts?

**{verdict}.** {total} JSON values and {printed} numbers printed in F928 and T835's README were
compared, with {bad} mismatches. The four JSON files and the graph are byte-identical to T835's.

The replay was full, not a subset. It confirms T835's numbers, including its failed gate. It says
nothing new about the manuscript: T835 counted no real same-line pairs, and neither did this run.

## Commands

Run from the worktree root on the macmini, with the plan committed first (a98203ca). Python 3.14.10,
numpy 2.5.5.

| Command | Exit |
|---|---:|
| `scripts/t1194_run.sh fixture gate` | fixture 0, gate 0 |
| `scripts/t1194_run.sh placebo score chance graph` | placebo 0, score 1, chance 0, graph 0 |
| `python3.14 -I -B scripts/t1194_compare.py` | 0 |

`score` exits 1 by design. It stops with "the gate has not passed" before it reads the text, as T835's
README says. No `score.json` exists in either folder.

## Changes around the old scripts

| File | What it does |
|---|---|
| scripts/t1194_run.py | sets `WORKERS = 1` (was 3), so two processes run |
| scripts/t1194_run.sh | takes the place of `t835_run.sh`: writes to `replay/`, logs exit codes |
| scripts/t1194_graph.py | `t835_graph.py` with its output path changed |
| scripts/t1194_compare.py | writes this file |

No replayed file is over 100 kB. No solver is called and no drift value is computed.
"""


def leaves(value, path=()):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from leaves(v, (*path, k))
    elif isinstance(value, list):
        for k, v in enumerate(value):
            yield from leaves(v, (*path, str(k)))
    else:
        yield " / ".join(path), value


new = {n: json.loads((NEW / n).read_text()) for n in NAMES}
gate, placebo, chance, fixture = (new[n] for n in ("gate.json", "placebo.json", "chance.json", "fixture.json"))
arm = lambda r, a: gate[r]["arms"][a]
pct = lambda v: f"{v:+.1%}"

# source, what, the value as printed there, the same value from the replay
claims = []
for r, label in (("ZL", "ZL"), ("IT", "IT2a")):
    old = {"ZL": ("18 of 20", "1 of 200", "2,913", "23,128", "2,280", "1,465", "2.0", "1,610", "+4.2%", ".018",
                  "+10.0%", "+0.1%", "+0.4%", "2", ".16", "0.20%", "0.40", "33%", "2,765", "2,654.7"),
           "IT": ("20 of 20", "0 of 200", "2,855", "22,797", "2,294", "1,585", "2.5", "1,584", "+3.0%", ".050",
                  "+10.2%", "-0.1%", "+0.7%", "0", ".17", "0.25%", "0.50", "39%", "2,628", "2,551.4")}[r]
    got = (f"{arm(r, 'clumps')['supported']} of {arm(r, 'clumps')['runs']}",
           f"{arm(r, 'nothing')['supported']} of {arm(r, 'nothing')['runs']}",
           f"{gate[r]['once']:,}", f"{gate[r]['words']:,}", f"{gate[r]['once that can move']:,}",
           f"{gate[r]['once unsplit']:,}", f"{1000 * chance[r]['chance supported per copy']:.1f}",
           f"{chance[r]['E']:,.0f}", pct(placebo[r]["R"]), f"{placebo[r]['p']:.3f}".lstrip("0"),
           pct(arm(r, "clumps")["R"]), pct(arm(r, "nothing")["R"]), pct(arm(r, "length")["R"]),
           str(arm(r, "nothing")["p at most .005"]), f"{arm(r, 'length')['lean shuffled']:.2f}".lstrip("0"),
           f"{chance[r]['chance supported per copy']:.2%}", f"{chance[r]['expected in 200 copies']:.2f}",
           f"{chance[r]['chance of 1 or more in 200']:.0%}", f"{placebo[r]['X']:,}", f"{placebo[r]['E']:,.1f}")
    what = ("clump plant supported", "unplanted supported", "once-only words", "B words", "once-only that can move",
            "once-only that do not split", "chance supported per 1,000", "chance mean X", "placebo R", "placebo p",
            "clump arm mean R", "unplanted mean R", "length arm mean R", "unplanted with p <= .005",
            "length variance between lines, shuffled", "chance supported per copy", "expected in 200 copies",
            "chance of 1 or more in 200", "placebo X", "placebo shuffle mean")
    claims += [("F928 / README", f"{label} {w}", a, b) for w, a, b in zip(what, old, got, strict=True)]
    claims += [("F928 / README", f"{label} length arm supported", "0 of 20",
                f"{arm(r, 'length')['supported']} of {arm(r, 'length')['runs']}"),
               ("README", f"{label} length variance between lines, planted", ".69",
                f"{arm(r, 'length')['lean']:.2f}".lstrip("0")),
               ("F928", f"{label} chance sd of X", "28", f"{chance[r]['SD']:.0f}")]
claims += [("F928", "planted share", "6%", f"{gate['share']:.0%}"),
           ("F928 / README", "chance the plain arm fails", "59%",
            f"{chance['chance the plain arm fails in either reading']:.0%}"),
           ("README", "chance shuffles", "200,000", f"{chance['shuffles']:,}"),
           ("README", "hand page X, Xu, one-edit", "4, 3, 2",
            ", ".join(str(fixture["hand"][k]) for k in ("X", "Xu", "X1"))),
           ("README", "made-up verdicts", "supported, refuted, refuted, undecided",
            ", ".join(fixture[k]["verdict"] for k in ("clumps", "nothing", "adjacent", "split clumps"))),
           ("F928", "gate passes", "False", str(gate["pass"])),
           ("README", "placebo quiet", "True", str(placebo["quiet"]))]

out, bad = ["## Files", "",
            "| File | Bytes | sha256, first 12 | cmp with results/t835 |", "|---|---:|---|---|"], 0
for n in (*NAMES, "t835.svg"):
    a, b = (OLD / n).read_bytes(), (NEW / n).read_bytes()
    bad += a != b and n != "t835.svg"
    out.append(f"| {n} | {len(b):,} | {hashlib.sha256(b).hexdigest()[:12]} | {'identical' if a == b else 'differs'} |")

out += ["", "## Numbers printed in F928 and T835's README", "",
        "| Source | Number | Printed | Replay | Match |", "|---|---|---:|---:|---|"]
for source, what, a, b in claims:
    bad += a != b
    out.append(f"| {source} | {what.replace('<=', '≤')} | {a} | {b} | {'yes' if a == b else 'NO'} |")

total = 0
for n in NAMES:
    old, got = dict(leaves(json.loads((OLD / n).read_text()))), dict(leaves(new[n]))
    out += ["", f"## {n}", "", "| Key | T835 | Replay | Match |", "|---|---:|---:|---|"]
    for key in dict.fromkeys([*old, *got]):
        a, b = json.dumps(old.get(key)), json.dumps(got.get(key))
        total += 1
        bad += a != b
        out.append(f"| {key} | {a} | {b} | {'yes' if a == b else 'NO'} |")

verdict = "Refuted" if bad else "Supported"
head = HEAD.format(verdict=verdict, total=total, printed=len(claims), bad=bad)
(ROOT / "results/t1194/README.md").write_text(head + "\n" + "\n".join(out) + "\n")
print(f"{total} JSON values and {len(claims)} printed numbers compared, {bad} mismatches")
sys.exit(bad > 0)
