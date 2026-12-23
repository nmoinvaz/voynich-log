"""T1167: rebuild T656's quoted numbers from the replay, look each up in the old text, and cmp the files.
Run from the worktree root: <T656 python> -I -B scripts/t1167_compare.py DATA MAP_REPO
Writes results/t1167/compare.csv and prints it as a markdown table."""
import collections, csv, filecmp, hashlib, json, math, re, sys
from pathlib import Path

WT = Path.cwd()
DATA, REPO = map(Path, sys.argv[1:3])
sys.path.insert(0, str(WT / "scripts"))
import t656_vocab as V  # noqa: E402

OLD, OUT = WT / "results/t656", WT / "results/t1167"
NEW = OUT / "replay"


def load(name):
    return json.loads((NEW / name).read_text())


def flat(text):
    return re.sub(r"\s+", " ", text)


FINDING = next(r for r in csv.reader(open(WT / "findings.csv", encoding="utf-8")) if r and r[0] == "F745")
TEXTS = {"F745": flat(" | ".join(FINDING)), "t656.md": flat((OLD / "t656.md").read_text()),
         "plan.md": flat((OLD / "plan.md").read_text())}
rows = []


def check(source, phrase, note=""):
    rows.append((source, phrase, "same" if flat(phrase) in TEXTS[source] else "DIFFERS", note))


def p3(x):
    return f"{x:.3f}".lstrip("0")


def p4(x):
    return f"{x:.4f}".lstrip("0")


ctl = {c: [load(f"controls/{c}_{s:02d}.json") for s in range(20)] for c in ("c2", "c3", "c4")}
c1 = load("controls/c1.json")
counts = load("counts.json")
zl = counts["ZL"]
P = V.Pages(DATA, REPO, "ZL")


def under(c, gap, cut):
    return sum(r[gap]["p"] < cut for r in ctl[c])


def median(c, gap):
    ps = sorted(r[gap]["p"] for r in ctl[c])
    return (ps[9] + ps[10]) / 2


# Verdict and controls
c2n = under("c2", "S-H", .01)
c3n = {g: under("c3", g, .05) for g in V.TESTS}
failed = [g for g, n in c3n.items() if n > 2]
assert c1["pass"] and c2n >= 18 and failed == ["H-U"], (c1["pass"], c2n, c3n)
check("F745", "control-failed", f"replay gates: c1 pass, c2 {c2n}/20, c3 failed gap {failed}")
check("t656.md", "**Verdict: control-failed.**")
check("t656.md", f"H-U: {c3n['H-U']} of 20 shuffled labelings")
check("F745", f"({c3n['H-U']} of 20 labelings at p < .05 on H-U, bar 2)")
check("F745", f"(S-H {c3n['S-H']}/20, S-X {c3n['S-X']}/20)")
check("F745", f"planted section words were found {c2n}/20")
check("F745", f"planted 5% hand words found {under('c4', 'H-U', .01)}/20")

ours, verbatim = c1["t656 cosines"], c1["T457 shared, verbatim"]
a, b = "same hand and section, other quire", "nothing shared"
check("F745", f"T457's {p4(ours[a])} / {p4(ours[b])} reproduced")
check("t656.md", f"both give {str(ours[a]).lstrip('0')} (same hand and section, other quire) and {str(ours[b]).lstrip('0')} (nothing shared)")
check("F745", "T457 reproduced to 1e-12", f"c1 pass is {c1['pass']}, max difference {max(abs(ours[k] - verbatim[k]) for k in ours):g}")

# Pairs
for k in V.KINDS:
    check("t656.md", f"| {k} | {V.NAMES[k]} | {zl['kinds'][k]['pairs']:,} | {zl['kinds'][k]['pages']} |")
    check("plan.md", f"| {k} | {V.NAMES[k]} | {zl['kinds'][k]['pairs']:,} | {zl['kinds'][k]['pages']} |")
n = [zl["kinds"][k]["pairs"] for k in V.KINDS]
same_it = all(counts["IT2a"]["kinds"][k]["pairs"] == zl["kinds"][k]["pairs"] for k in V.KINDS)
check("F745", f"cross-quire pairs: S {n[0]:,}, H {n[1]:,}, X {n[2]:,}, U {n[3]:,} (same in ZL and IT2a)", f"IT2a equal is {same_it}")
check("t656.md", f"({counts['IT2a']['pages']} pages each)")
check("plan.md", f"({zl['pages']} pages, {zl['cross-quire pairs']:,} cross-quire pairs each)")
s, x = zl["kinds"]["S"], zl["kinds"]["X"]
check("F745", f"S is {s['pairs by hand']['1'] / s['pairs']:.0%} hand 1, X {x['pairs by section']['H'] / x['pairs']:.0%} herbal")
check("plan.md", f"S: {s['pairs by hand']['1']:,} of {s['pairs']:,} pairs are hand 1; {s['pairs by section']['H']:,} are herbal.")
check("plan.md", f"X: {x['pairs by section']['H']:,} of {x['pairs']:,} are herbal; {x['pairs by hand']['1/2']:,} are hand 1 against hand 2.")
h = P.kinds()["H"]
joint = collections.Counter((P.labels["hand"][i], "/".join(sorted((P.labels["section"][i], P.labels["section"][j]))))
                            for i, j in zip(P.i[h], P.j[h]))
check("plan.md", f"H: {joint['1', 'H/P']:,} are hand 1 herbal against hand 1 pharma; {joint['2', 'B/H']} are hand 2 herbal against hand 2 bio.")

# Movable pages and labels
for variant in ("ZL", "IT2a"):
    for which, st in counts[variant]["strata where the shuffled label varies"].items():
        text = f"{st['pages in these strata']} pages in {len(st['strata'])} strata"
        if variant == "ZL":
            check("plan.md", text, f"{which}")
        else:
            rows.append(("plan.md", f"IT2a, {which}: {text}", "same" if "IT2a differs by a few pages" in TEXTS["plan.md"] else "DIFFERS",
                         "plan says only that IT2a differs by a few pages"))
move = {w: st["pages in these strata"] for w, st in zl["strata where the shuffled label varies"].items()}
check("F745", f"moves only {move['hand shuffled']} pages")
check("t656.md", f"can move only {move['hand shuffled']} pages")
check("t656.md", f"The section null moves {move['section shuffled']} pages")
hand1 = sum(v.get("1", 0) for k, v in zl["strata where the shuffled label varies"]["hand shuffled"]["strata"].items())
rows.append(("t656.md", "No hand 1 page moves except its one cosmo page", "same" if hand1 == 1 else "DIFFERS", f"movable hand 1 pages: {hand1}"))
pages = list(zip(P.pages, P.labels["hand"], P.labels["language"]))
h1 = [lg for _, hd, lg in pages if hd == "1"]
check("t656.md", f"Hand 1 writes A ({h1.count('A')} of {len(h1)} pages)")
odd3 = [f for f, hd, lg in pages if hd in "235" and lg != "B"]
rows.append(("t656.md", "hands 2, 3 and 5 write B (all but f58r and f58v, hand 3's two A pages)",
             "same" if odd3 == ["f58r", "f58v"] else "DIFFERS", f"non-B pages: {' '.join(odd3)}"))
odd4 = [(f, lg) for f, hd, lg in pages if hd == "4" and lg != "-"]
rows.append(("t656.md", "hand 4's pages carry no language (all but f85r2, B)", "same" if odd4 == [("f85r2", "B")] else "DIFFERS",
             f"with a language: {odd4}"))
check("plan.md", f"({zl['pages by language']['-']}) form their own language stratum")
hdr = V.ivtff(DATA / V.FILES["ZL"])[0]
check("plan.md", f"f85r2 (map {P.labels['hand'][P.pages.index('f85r2')]}, ZL {hdr['f85r2']['H']})")

# Control table
for num, what, c, gap, bar, verdict in (
        (2, "planted section words", "c2", "S-H", "p < .01 in at least 18", "pass"),
        (3, "labels shuffled", "c3", "S-H", "p < .05 in at most 2", "pass"),
        (3, "labels shuffled", "c3", "S-X", "p < .05 in at most 2", "pass"),
        (3, "labels shuffled", "c3", "H-U", "p < .05 in at most 2", "**fail**"),
        (4, "planted hand words (not gating)", "c4", "S-X", "none", ""),
        (4, "planted hand words (not gating)", "c4", "H-U", "none", "")):
    m = median(c, gap)
    med = p4(m) if m < .001 else p3(m)
    check("t656.md", f"| {num} {what} | {gap} | {under(c, gap, .01)} of 20 | {under(c, gap, .05)} of 20 | {med} | {bar} | {verdict}")
ps = [r["S-H"]["p"] for r in ctl["c2"]]
check("t656.md", f"(p {p4(min(ps))} to {p4(max(ps))})")
planted = {r["planted pages"] for r in ctl["c2"]}
check("t656.md", f"on the {planted.pop()} pages that take part in an S pair")
low = sorted(r["H-U"]["p"] for r in ctl["c3"] if r["H-U"]["p"] < .05)
check("t656.md", f"The H-U p values under .05 were {p3(low[0])}, {p3(low[1])} and {p3(low[2])}.")
null0, obs0 = ctl["c4"][0]["H-U"]["null mean"], ctl["c4"][0]["H-U"]["observed"]
check("t656.md", f"the null mean of H-U is {p3(null0)} against an observed {p3(obs0)}",
      f"seed 0; mean of 20 seeds {p3(sum(r['H-U']['null mean'] for r in ctl['c4']) / 20)} and "
      f"{p3(sum(r['H-U']['observed'] for r in ctl['c4']) / 20)}")

# False-positive check
fp = {g: [v for f in sorted((NEW / "controls").glob("falsepos_*.json")) for v in json.loads(f.read_text())["p"][g]]
      for g in ("H-U", "S-X")}
for g, v in fp.items():
    a5, a1 = sum(q < .05 for q in v), sum(q < .01 for q in v)
    check("t656.md", f"| {g} | {a5} of {len(v)} ({a5 / len(v):.1%}) | {a1} of {len(v)} ({a1 / len(v):.1%}) |")
check("F745", f"500 more labelings give H-U at p < .05 in {sum(q < .05 for q in fp['H-U']) / len(fp['H-U']):.1%}")
tail = 1 - sum(math.comb(20, k) * .05 ** k * .95 ** (20 - k) for k in range(3))
check("F745", f"(3+ of 20 at {tail:.1%}, at least one of three gaps {1 - (1 - tail) ** 3:.0%})")
check("t656.md", f"3 or more of 20 happens {tail:.1%} of the time")
check("t656.md", f"was about {1 - (1 - tail) ** 3:.0%} even with a correct null")

# Files
names = sorted(str(f.relative_to(OLD)) for f in OLD.rglob("*") if f.is_file() and f.suffix != ".md")
hashes = dict(line.split()[::-1] for line in (NEW / "texts.sha256").read_text().splitlines())
same = [n for n in names if (hashlib.sha256((OLD / n).read_bytes()).hexdigest() == hashes[n] if n in hashes
                             else filecmp.cmp(OLD / n, NEW / n, shallow=False))]
rows.append(("files", f"{len(names)} files under results/t656 other than the two .md", "same" if same == names else "DIFFERS",
             f"{len(same)} identical, {len(hashes)} of them by SHA-256"))

with open(OUT / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["source", "quoted in T656", "replay", "note"])
    w.writerows(rows)
print("| Source | Quoted in T656 (rebuilt from the replay) | Replay | Note |\n|---|---|---|---|")
for r in rows:
    print("| " + " | ".join(c.replace("|", "\\|") for c in r) + " |")
print(len(rows), "rows,", sum(r[2] != "same" for r in rows), "differ", file=sys.stderr)
