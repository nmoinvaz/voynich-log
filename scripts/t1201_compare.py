"""Compare results/t1201/replay with T562's committed files, its branch texts and row F629.
Writes replay/texts.sha256 and results/t1201/compare.md. Usage: python3.14 -I -B t1201_compare.py"""
import csv, hashlib, json, statistics, subprocess
from pathlib import Path

W = Path(__file__).resolve().parent.parent
OLD, OUT = W / "results/t562", W / "results/t1201/replay"
BRANCH = "403c154"
DOSES, SEEDS = (0.0, .05, .1, .2), range(770, 775)
sha = lambda b: hashlib.sha256(b).hexdigest()
git = lambda path: subprocess.run(["git", "-C", str(W), "show", f"{BRANCH}:{path}"], capture_output=True, check=True).stdout
md = ["## Files", "", "| File | Against | Result |", "|---|---|---|"]
bad = []


def row(name, against, same, note="byte-identical"):
    md.append(f"| {name} | {against} | {note if same else 'DIFFERS'} |")
    if not same: bad.append(f"{name} vs {against}")


for f in ("controls.md", "t562.json", "t562.md", "t562.svg", "run.log"):
    a, b = (OLD / f).read_bytes(), (OUT / f).read_bytes()
    if a == b: row(f, "results/t562", True)
    elif f == "run.log":
        same = sorted(a.splitlines()) == sorted(b.splitlines())
        row(f, "results/t562", same, "same lines, other order")
    else: row(f, "results/t562", False)

texts = sorted(p.name for p in OUT.iterdir() if p.name.startswith("h") and p.name.endswith((".lines.jsonl", ".layout.json")))
hashes, n_branch, n_main = [], 0, 0
for f in texts:
    b = (OUT / f).read_bytes()
    hashes.append(f"{sha(b)}  {f}")
    n_branch += b == git(f"results/t562/{f}")
    if (OLD / f).exists():
        n_main += 1
        if b != (OLD / f).read_bytes(): bad.append(f"{f} vs results/t562")
(OUT / "texts.sha256").write_text("\n".join(hashes) + "\n")
row("40 texts and 40 layouts", f"commit {BRANCH}", len(texts) == 80 and n_branch == 80, f"{n_branch} of {len(texts)} byte-identical")
row("seed 770 texts and layouts", "results/t562", n_main == 16 and not any("vs results/t562" in x and x.startswith("h") for x in bad),
    f"{n_main} of {n_main} byte-identical")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        yield f"{path}#len", len(x)
        for i, v in enumerate(x): yield from leaves(v, f"{path}/{i}")
    else: yield path, x


old, new = (dict(leaves(json.loads((d / "t562.json").read_text()))) for d in (OLD, OUT))
diff = sorted(k for k in old.keys() | new.keys() if old.get(k, "missing") != new.get(k, "missing"))
numbers = sum(type(v) in (int, float) for v in old.values())
md += ["", f"t562.json: {len(old)} values ({numbers} numbers) in the old file, {len(new)} in the replay, {len(diff)} differ."]
bad += [f"t562.json{k}" for k in diff]

R = json.loads((OUT / "t562.json").read_text())
V = R["voynich"]
run = lambda L, ph, s: R["runs"][f"{L}|{ph}|{s}"]
GET = {"edge": lambda x: x["gates"]["edge"], "R": lambda x: x["t448"]["R"], "split": lambda x: x["split"],
       "single": lambda x: x["gates"]["single"], "types": lambda x: x["t448"]["types"], "CV": lambda x: x["t448"]["CV"],
       "rec": lambda x: x["recovered"]}
med = lambda L, ph, k: statistics.median(GET[k](run(L, ph, s)) for s in SEEDS)
gain = lambda k: [GET[k](run(L, .2, s)) - GET[k](run(L, 0.0, s)) for L in "BA" for s in SEEDS]
bits = lambda v: f"{v:.3f}".lstrip("0")
pct = lambda v: f"{100 * v:.1f}"


def ranks(xs):
    order = sorted(xs)
    return [order.index(v) + (order.count(v) + 1) / 2 for v in xs]


def spearman(L, k):
    return statistics.correlation(ranks([ph for ph in DOSES for _ in SEEDS]), ranks([GET[k](run(L, ph, s)) for ph in DOSES for s in SEEDS]))


recs = {k: x["recovered"] for k, x in R["runs"].items()}
low = {k: v for k, v in recs.items() if v < .99}
med_single = [med(L, ph, "single") for L in "BA" for ph in DOSES]
a_recs = [v for k, v in recs.items() if k[0] == "A"]
nums = [("F629", "verdict", "control-failed", R["verdict"]),
        ("F629", "texts under 99%", "1 of 40", f"{len(low)} of {len(recs)}"),
        ("F629", "failed text", "A|0.05|774", " ".join(low)),
        ("F629", "its reader share", "98.93%", " ".join(f"{v:.2%}" for v in low.values()))]
for L in "BA":
    nums += [("F629", f"Spearman {k}, {L}", ".969", bits(spearman(L, k))) for k in ("edge", "R", "split")]
for name, L, k, want, fmt in (("edge", "B", "edge", ".232/.305/.346/.416", bits), ("R", "B", "R", ".128/.173/.201/.241", bits),
                              ("split %", "B", "split", "22.5/29.6/34.4/41.0", pct),
                              ("edge", "A", "edge", ".118/.203/.251/.329", bits),
                              ("split %", "A", "split", "17.0/20.6/27.2/34.4", pct)):
    nums.append(("F629", f"{name} medians by p_h, {L}", want, "/".join(fmt(med(L, ph, k)) for ph in DOSES)))
rises = all(GET[k](run(L, a, s)) < GET[k](run(L, b, s)) for L in "AB" for s in SEEDS for k in ("edge", "R", "split")
            for a, b in zip(DOSES, DOSES[1:]))
nums += [("F629", "edge, R, split rise at every step in every seed", "True", str(rises)),
         ("F629", "edge gain 0 to .2, bits", ".17-.23", f"{min(gain('edge')):.2f}-{max(gain('edge')):.2f}".replace("0.", ".")),
         ("F629", "split gain 0 to .2, points", "17-22", f"{100 * min(gain('split')):.0f}-{100 * max(gain('split')):.0f}"),
         ("F629", "singletons, dose medians %", "77-78", f"{100 * min(med_single):.0f}-{100 * max(med_single):.0f}"),
         ("F629", "edge at p_h .2, B/A", ".42/.33", f"{med('B', .2, 'edge'):.2f}/{med('A', .2, 'edge'):.2f}".replace("0.", ".")),
         ("F629", "Voynich edge, B/A", ".25/.14", f"{GET['edge'](V['B']):.2f}/{GET['edge'](V['A']):.2f}".replace("0.", ".")),
         ("F629", "A reader range %", "98.9-99.3", f"{100 * min(a_recs):.1f}-{100 * max(a_recs):.1f}"),
         ("F629", "seed 680 and 750 controls byte-identical", "4 of 4",
          f"{sum(all(c['identical']) for c in R['controls'].values())} of {len(R['controls'])}"),
         ("F629", "T518 controls", "pass", "pass" if R["slot_controls"] else "FAIL"),
         ("F629", "B seed 770, p_h .2: edge/R/split %", "0.409/0.231/40.0",
          f"{GET['edge'](run('B', .2, 770)):.3f}/{GET['R'](run('B', .2, 770)):.3f}/{pct(GET['split'](run('B', .2, 770)))}"),
         ("reading.md", "points the failed text is under the bar", "0.07",
          " ".join(f"{100 * (.99 - v):.2f}" for v in low.values())),
         ("reading.md", "types per 10k fall and CV rises 0 to .2, every seed", "True",
          str(all(d < 0 for d in gain("types")) and all(d > 0 for d in gain("CV"))))]
md += ["", "## Numbers quoted by the old task", "",
       "F629 numbers are recomputed from the replayed `t562.json`. The B seed 770 row is checked against `t562.md`.", "",
       "| Source | Number | Logged | Replay | Same |", "|---|---|---|---|---|"]
for src, name, want, got in nums:
    md.append(f"| {src} | {name} | {want.replace('|', ' ')} | {got.replace('|', ' ')} | {'yes' if want == got else 'NO'} |")
    if want != got: bad.append(f"{src} {name}: {want} != {got}")
finding = next(r for r in csv.DictReader(open(W / "findings.csv")) if r["id"] == "F629")
assert finding["verdict"] == "control-failed"
md += ["", f"Differences: {len(bad)}."] + [f"- {x}" for x in bad]
(W / "results/t1201/compare.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
