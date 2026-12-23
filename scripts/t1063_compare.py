"""T1063: compare the replayed T458 outputs with results/t458, byte by byte, value by value and against
every number t458.md and F741 state. Run from the repository root. Usage: t1063_compare.py DL [REPLAYDIR]"""
import csv, hashlib, json, re, sys, zipfile
from pathlib import Path
import numpy as np

OLD, OUT = Path("results/t458"), Path("results/t1063")
NEW = Path(sys.argv[2]) if len(sys.argv) > 2 else OUT / "replay"
FILES = ("selfcite.json", "signatures.json", "signatures.md", "measures.json", "classifier_controls.json",
         "classifier_selfcite.json", "classifier_voynich.json", "classifier.md", "t458.svg")
DL = Path(sys.argv[1])
AUTOCORR = 6


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{path}/{i}")
    else: yield path, x


def svg_apart_from_jitter(a, b):
    """True when two graphs differ only in which vertical jitter each dot got."""
    dot = r'<circle cx="([\d.]+)" cy="[\d.]+" r="3" ([^>]*)/>'
    dots, rest = (lambda s: sorted(re.findall(dot, s))), (lambda s: re.sub(dot, "", s))
    return len(dots(a)), dots(a) == dots(b) and rest(a) == rest(b)


def files():
    rows = []
    for name in FILES:
        a, b = (OLD / name).read_bytes(), (NEW / name).read_bytes()
        n = diff = ""
        if name.endswith(".json"):
            x, y = dict(leaves(json.loads(a))), dict(leaves(json.loads(b)))
            num = [k for k, v in x.items() if isinstance(v, (int, float))]
            n, diff = len(num), sum(1 for k in set(x) | set(y) if k not in x or k not in y or x[k] != y[k])
        why = ""
        if a != b and name.endswith(".json") and json.loads(a) == json.loads(b): why = "key order"
        if a != b and name.endswith(".svg"):
            dots, same = svg_apart_from_jitter(a.decode(), b.decode())
            why = f"jitter order of {dots} dots" if same else "content"
        rows.append((name, len(a), "yes" if a == b else "no", why, n, diff, hashlib.sha256(b).hexdigest()[:12]))
    return rows


class Results:
    def __init__(self, d):
        load = lambda n: json.loads((d / n).read_text())
        self.G, self.C, self.S = load("signatures.json"), load("classifier_controls.json"), load("classifier_selfcite.json")
        self.V, self.M, self.J = load("classifier_voynich.json"), load("measures.json"), load("selfcite.json")
        self.seeds = [n for n in self.S["P"] if "|" not in n]

    def part(self, d, name, kind): return [p for k, p in d.items() if k.startswith(f"{name}|{kind}")]
    def blocks(self): return [x for n in self.seeds for x in self.part(self.S["P"], n, "block")]
    def selfruns(self): return [x for n in self.seeds for x in self.part(self.S["W"], n, "run")]


def gib(p): return f"{np.mean(np.array(p) < .5):.0%}"
def f3(x): return f"{x:.3f}".lstrip("0")
def rng(v): return f"{min(v):.0f}-{max(v):.0f}"
def sg(x): return f"{x:+.2f}".replace("0.", ".") if abs(x) >= .005 else ".00"


def gen(r, L, size):
    c = [v[size]["count"] for k, v in r.G["selfcite"].items() if k.endswith("|" + L)]
    return f"{np.median(c):g} [{min(c)}-{max(c)}]"


def held(r, L, size):
    return str(min(v["count"] for k, v in r.G["voynich"].items() if k.startswith(f"{L}|{size}|")))


def bibles(r, L, size): return ", ".join(str(r.G["languages"][f"{n}|{L}"][size]["count"]) for n in ("Latin", "Italian", "German"))


def shuffled_passes(r):
    return f"{sum(r.G['shuffled'][L][s]['checks']['s3'] for L in 'AB' for s in ('native', '200', '1000'))} of 6"


def es1000(r, group):
    if group == "voynich": return rng([v["es"] for k, v in r.G["voynich"].items() if "|1000|" in k]) + "%"
    d = r.G["selfcite"] if group == "selfcite" else r.G["languages"]
    return rng([v["1000"]["es"] for v in d.values()]) + "%"


def c4(r, lo, hi):
    v = [x >= .5 for k, x in r.C["C4"]["cuts"].items() if lo <= int(k.split(" of ")[1].split()[0]) < hi]
    return f"{np.mean(v):.0%} of {len(v)}"


def auc(r, name):
    b = r.blocks()
    return f"{np.mean([[(x < y) + .5 * (x == y) for y in b] for x in r.part(r.V['P'], name, 'block')]):.0%}"


def autocorr(r, group):
    if group in ("Voynich A", "Voynich B"): return sg(r.V["P_measures"][group][AUTOCORR])
    if group == "selfcite": return sg(np.median([v[AUTOCORR] for v in r.S["P_measures"].values()]))
    return sg(np.median([v[AUTOCORR] for n, v in r.M["table"].items() if n.startswith("Gib") == (group == "gibberish") and not n.startswith("Voynichese")]))


def table_row(r, name):
    if name == "selfcite":
        p = [r.S["P"][n] for n in r.seeds]; b = r.blocks()
        return f"{f3(np.median(p))} [{f3(min(p))}, {f3(max(p))}]; {f3(np.median(b))} [{f3(min(b))}, {f3(max(b))}]; {gib(b)} of {len(b)}"
    b = r.part(r.V["P"], name, "block")
    return f"{f3(r.V['P'][name])}; {f3(np.median(b))} [{f3(min(b))}, {f3(max(b))}]; {sum(x < .5 for x in b)} of {len(b)}"


def one(r, name, key): return f3(r.G["one_piece"][name][key])
def net(r, m): return f3(m["mi"] - m["null"])


def foreign():
    with zipfile.ZipFile(DL / "gaskell/repo/data/meaningful.zip") as z: have = {Path(n).name[:-4] for n in z.namelist()}
    with open(DL / "gaskell/repo/results/metrics_paperv1.csv", encoding="utf-8") as f: rows = [x["text"] for x in csv.DictReader(f)]
    return [n for n in rows if not n.startswith(("Gibberish", "Voynichese"))], have


def training(r):
    pub, have = foreign()
    used = sum(1 for n in r.M["table"] if not n.startswith(("Gib", "Voynichese")))
    missing = sum(n not in have for n in pub)
    return f"{used} of {len(pub)}; {missing} absent, {len(pub) - used - missing} other letters"


def c1(r):
    v = r.C["C1"]["voynich"].values()
    return f"{len(v)} rows {min(v):.2f}-{max(v):.2f}; top {r.C['C1']['top_gibberish'].split(' - ')[1]}".replace("0.", ".")


def sections(r):
    p = [r.V["P"][n] for n in r.V["P"]]
    return f"{min(p):.2f}-{max(p):.2f}".replace("0.", ".")


def other_languages(r):
    v = [p for n, p in r.C["heldout_published"].items() if any(k in n for k in ("Sanskrit", "Pinyin", "Toki Pona"))]
    return f"{sum(p < .5 for p in v)} of {len(v)}"


def bibles3(r): return f"{sum(v[s]['count'] >= 3 for v in r.G['languages'].values() for s in ('200', '1000'))} of 12"


def raw_lengths():
    """Words per gibberish sample as split from the input files, before the scripts' cleaning."""
    with zipfile.ZipFile(DL / "gaskell/repo/data/gibberish_transcriptions.zip") as z:
        return sorted(len(z.read(n).decode("utf-8", errors="replace").split())
                      for n in z.namelist() if n.endswith(".txt") and " - " in Path(n).name)


# (where, anchor text on the line, label, logged, value from a results directory)
CHECKS = []


def add(anchor, label, logged, fn, where="t458.md"): CHECKS.append((where, anchor, label, logged, fn))


for size, anchor, voy, bib_a, bib_b, self_ in (("200", "| 200 words |", "4 / 4", "3, 3, 3", "3, 4, 3", "3 [3-4] / 4 [3-4]"),
                                               ("1000", "| 1,000 words |", "4 / 4", "3, 3, 3", "2, 3, 3", "3 [3-3] / 3 [3-4]"),
                                               ("native", "| dialect length", "4 / 4", "2, 3, 3", "2, 2, 3", "3 [3-3] / 3 [3-4]")):
    add(anchor, f"self-citation count A / B, {size}", self_, lambda r, s=size: f"{gen(r, 'A', s)} / {gen(r, 'B', s)}")
    if size != "native": add(anchor, f"Voynich held-out count A / B, {size}", voy, lambda r, s=size: f"{held(r, 'A', s)} / {held(r, 'B', s)}")
    add(anchor, f"Bible counts against A, {size}", bib_a, lambda r, s=size: bibles(r, "A", s))
    add(anchor, f"Bible counts against B, {size}", bib_b, lambda r, s=size: bibles(r, "B", s))
add("reproduces Parisel's calibration", "S0 calibration and English control pass", "True", lambda r: str(r.G["S0"]["passed"]))
add("Signature 3 is **uninformative**", "shuffled Voynich passes signature 3, dialect x size cells", "6 of 6", shuffled_passes)
add("(.526 against .577", "A at 1,000: shuffled against reference bits", ".526 against .577",
    lambda r: f"{f3(r.G['shuffled']['A']['1000']['mi'])} against {f3(r.G['refs']['A']['1000']['mi'])}")
add("| Voynich A, B, halves |", "end-to-start at 1,000, Voynich leaf halves", "65-72%", lambda r: es1000(r, "voynich"))
add("| Self-citation, 10 seeds, both", "end-to-start at 1,000, self-citation", "42-54%", lambda r: es1000(r, "selfcite"))
add("| Bibles | 21-51%", "end-to-start at 1,000, Bibles", "21-51%", lambda r: es1000(r, "bibles"))
add("C1 published outcome", "C1", "5 rows .25-.35; top DC_18", c1)
add("C2 measures", "C2 measures passing", "42 of 42", lambda r: f"{r.C['C2']['measures_passing']} of {len(r.C['C2']['rows'])}")
add("C3 held-out accuracy", "C3: published rows; mine; same texts", ".867; .878; .891",
    lambda r: "; ".join(f3(r.C[k]["balanced"]) for k in ("C3_all", "C3_mine", "C3_same_published")))
add("C4 document length", "C4 balanced accuracy", ".740", lambda r: f3(r.C["C4"]["balanced"]))
add("C5 the issue's control", "C5 median; seeds gibberish", ".443; 9",
    lambda r: f"{f3(r.S['C5']['median'])}; {r.S['C5']['seeds_gibberish']}")
add("C6 clean 200-word runs", "C6 balanced accuracy", ".732", lambda r: f3(r.C["C6"]["balanced"]))
add("| Self-citation, 10 seeds | .443", "self-citation: whole; blocks; called gibberish", ".443 [.394, .508]; .432 [.363, .577]; 89% of 121",
    lambda r: table_row(r, "selfcite"))
add("| Voynich A | .398", "Voynich A: whole; blocks; called gibberish", ".398; .399 [.354, .437]; 5 of 5", lambda r: table_row(r, "Voynich A"))
add("| Voynich B | .364", "Voynich B: whole; blocks; called gibberish", ".364; .362 [.343, .394]; 11 of 11", lambda r: table_row(r, "Voynich B"))
add("Every Voynich section and block", "Voynich whole and section scores", ".34-.44", sections)
for lo, hi, anchor, label, logged in ((100, 200, "| 100-199 |", "100-199", "18% of 33"), (200, 300, "| 200-299 |", "200-299", "67% of 92"),
                                      (300, 400, "| 300-399 |", "300-399", "92% of 39"), (400, 10**6, "| 400 or more |", "400+", "100% of 7")):
    add(anchor, f"cuts of {label} words called meaningful", logged, lambda r, a=lo, b=hi: c4(r, a, b))
add("Pinyin Chinese and Toki Pona", "Sanskrit, Pinyin, Toki Pona called gibberish", "6 of 6", other_languages)
add("scores closer to gibberish than a self-citation", "block closer to gibberish than self-citation, A; B", "80%; 98%",
    lambda r: f"{auc(r, 'Voynich A')}; {auc(r, 'Voynich B')}")
add("tie between neighboring word lengths", "length tie: Voynich A; B", "+.09; +.12",
    lambda r: f"{autocorr(r, 'Voynich A')}; {autocorr(r, 'Voynich B')}")
add("meaningful texts -.13", "length tie: self-citation; volunteers; meaningful", "-.01; .00; -.13",
    lambda r: "; ".join(autocorr(r, g) for g in ("selfcite", "gibberish", "meaningful")))
add("They call 21% of self-citation", "clean runs called gibberish: self-citation; A; B", "21%; 74%; 81%",
    lambda r: f"{gib(r.selfruns())}; {gib(r.part(r.V['W'], 'Voynich A', 'run'))}; {gib(r.part(r.V['W'], 'Voynich B', 'run'))}")
add("In one piece Voynich A has", "one piece bits: A; A+B; B", ".209; .234; .281",
    lambda r: f"{one(r, 'Voynich A', 'mi')}; {one(r, 'Voynich A+B', 'mi')}; {one(r, 'Voynich B', 'mi')}")
add("His floors are", "signature 3 floors A; B", ".29; .25",
    lambda r: "; ".join(f"{max(.1, r.G['refs'][L]['native']['mi'] * .5):.2f}" for L in "AB").replace("0.", "."))
add("I get .063 in pieces", "net bits of A: pieces; one piece", ".063; .087",
    lambda r: f"{net(r, r.G['refs']['A']['native'])}; {net(r, r.G['one_piece']['Voynich A'])}")
add("Texts run to 2,800 lines", "lines per seed", "2800", lambda r: ", ".join(sorted({str(x["lines"]) for x in r.J["runs"]})))
add("The clean form trains on", "clean form's meaningful texts", "58 of 74; 3 absent, 13 other letters", training)
add("`t458_signatures.py`", "seed 19 equals the archive text", "True", lambda r: str(r.J["seed19_equals_archive"]))
add("no volunteer wrote more than", "longest gibberish sample, raw words (480 after cleaning)", "482", lambda r: str(max(raw_lengths())))
F741 = "findings.csv"
add("F741,", "generator counts: range over A, B at 200 and 1,000", "3-4",
    lambda r: rng([v[s]["count"] for v in r.G["selfcite"].values() for s in ("200", "1000")]), F741)
add("F741,", "generator median count at 200: A; B", "3; 4", lambda r: "; ".join(gen(r, L, "200").split()[0] for L in "AB"), F741)
add("F741,", "generator; Voynich count at 1,000", "3; 4",
    lambda r: f"{np.median([v['1000']['count'] for v in r.G['selfcite'].values()]):g}; {min(int(held(r, L, '1000')) for L in 'AB')}", F741)
add("F741,", "seeds gibberish at 200 words", "9 of 10", lambda r: f"{r.S['C5']['seeds_gibberish']} of {len(r.seeds)}", F741)
add("F741,", "Voynich blocks called gibberish", "16 of 16",
    lambda r: (lambda b: f"{sum(x < .5 for x in b)} of {len(b)}")([x for L in "AB" for x in r.part(r.V["P"], f"Voynich {L}", "block")]), F741)
add("F741,", "scores: self-citation; A; B", ".443; .398; .364",
    lambda r: "; ".join(f3(x) for x in (np.median([r.S["P"][n] for n in r.seeds]), r.V["P"]["Voynich A"], r.V["P"]["Voynich B"])), F741)
add("F741,", "Bibles at 3 or more, 200 and 1,000 words", "11 of 12", bibles3, F741)
add("F741,", "gibberish samples reaching 1,000 words; longest, raw words", "0 of 38; longest 482",
    lambda r: f"{sum(x >= 1000 for x in raw_lengths())} of {len(raw_lengths())}; longest {max(raw_lengths())}", F741)
add("F741,", "accuracy floors missed: cut; clean", ".740; .732", lambda r: f"{f3(r.C['C4']['balanced'])}; {f3(r.C['C6']['balanced'])}", F741)
add("F741,", "end-to-start at 1,000: Voynich; generator", "65-72%; 42-54%", lambda r: f"{es1000(r, 'voynich')}; {es1000(r, 'selfcite')}", F741)
add("F741,", "length tie: Voynich; generator", "+.09; +.12; -.01",
    lambda r: "; ".join(autocorr(r, g) for g in ("Voynich A", "Voynich B", "selfcite")), F741)
PLAN = "plan.md"


def s0(r, L):
    m, words = r.G["S0"][L], r.G["one_piece"][f"Voynich {L}"]["words"]
    return f"{m['es']:.1f}; {f'{m['mi']:.4f}'[1:]}; {m['se']:g}/{m['ee']:g}; {f3(m['r2'])}; {m['cv']:.2f}; {words}; {m['shape']}"


for L, logged in (("A", "71.0; .5856; 3/3; .863; 1.45; 9892; Zipfian"), ("B", "64.3; .4980; 3/7; .805; 1.53; 19640; Intermediate")):
    add("S0. Reproduce his calibration", f"S0 {L}: end-to-start %; bits; extremes; R2; CV; words; shape", logged, lambda r, d=L: s0(r, d), PLAN)
add("his English control", "S0 English control: end-to-start %; bits", "31.4; 1.2594",
    lambda r: f"{r.G['S0']['english']['es']:.1f}; {r.G['S0']['english']['mi']:.4f}", PLAN)


add("longest 482, median about 280", "premise: median gibberish length, raw words (to the nearest 10)", "280",
    lambda r: str(round(float(np.median(raw_lengths())), -1))[:-2], PLAN)
add("samples of 200 words or more (31)", "premise: gibberish samples of 200+ words, raw (30 after cleaning)", "31",
    lambda r: str(sum(x >= 200 for x in raw_lengths())), PLAN)


def line(where, anchor):
    path = Path("findings.csv") if where == "findings.csv" else OLD / where
    hits = [i for i, x in enumerate(path.read_text().split("\n"), 1) if anchor in x]
    assert hits, anchor
    return f"{where}:{hits[0]}"


def main():
    old, new = Results(OLD), Results(NEW)
    T = ["# T1063 comparison tables", "", "## Output files", "",
         "| File | Bytes | Byte-identical | Only difference | Numbers in T458's JSON | JSON values that differ | Replay sha256, first 12 |",
         "|---|---:|---|---|---:|---:|---|"]
    for r in files(): T.append("| " + " | ".join(str(x) for x in r) + " |")
    T += ["", "## Stated numbers", "", "| Where | Number | Logged | From T458's files | From the replay | Match |", "|---|---|---|---|---|---|"]
    bad = 0
    for where, anchor, label, logged, fn in CHECKS:
        a, b = fn(old), fn(new)
        ok = a == b == logged
        bad += not ok
        T.append(f"| {line(where, anchor)} | {label} | {logged} | {a} | {b} | {'yes' if ok else 'NO'} |")
    (OUT / "tables.md").write_text("\n".join(T) + "\n")
    print("\n".join(T)); print(f"\n{len(CHECKS)} stated numbers, {bad} mismatched")


if __name__ == "__main__": main()
