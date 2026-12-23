"""Compare the T599 replay with the committed T599 files and every number in t599.md and row F674.
Usage: t1088_check.py WORKTREE RESEARCH DL (writes results/t1088/compare.tsv and replay/texts.sha256)"""
import csv, hashlib, json, sys
from pathlib import Path

wt, repo, dl = (Path(a).resolve() for a in sys.argv[1:4])
new, old = wt / "results/t1088/replay", wt / "results/t599"
sys.path.insert(0, str(wt / "scripts"))
sys.argv = ["x", str(repo), str(dl / "bible"), "/private/tmp/claude-501/t1088w", str(dl), "unused"]
import t599_name_syllables as m  # noqa: E402

rows = []


def add(where, what, logged, replayed):
    rows.append((where, what, str(logged), str(replayed), "yes" if str(logged) == str(replayed) else "NO"))


sums = []
for f in ("t599.json", "controls.json", "label_joins.tsv", "t599.svg"):
    a, b = (hashlib.sha256((d / f).read_bytes()).hexdigest() for d in (old, new))
    add(f"results/t599/{f}", "sha256", a[:16], b[:16])
    sums.append(f"{b}  {f}")
(new / "texts.sha256").write_text("\n".join(sums) + "\n")

r = json.loads((new / "t599.json").read_text())
c, A, B, W, S = r["controls"], r["labels"], r["first"], r["running_whole"], r["sizes"]
md = (old / "t599.md").read_text()
F = next(x for x in csv.reader(open(wt / "findings.csv", newline="")) if x[0] == "F674")
finding = " | ".join(F)


def pc(x):
    return f"{100 * x:.1f}%"


def has(where, text, needle):
    """needle is formatted from replayed values; it matches if the logged text holds it verbatim."""
    rows.append((where, "text", needle if needle in text else "(absent)", needle, "yes" if needle in text else "NO"))


p, cl, cf = c["planted"], c["calibration"]["labels"], c["calibration"]["first"]
for n in [
    f"Labels' J is {pc(A['J'])}, below the null median of {pc(A['median'])}",
    f"Herbal first words are at {pc(B['J'])} against {pc(B['median'])}",
    f"{p['replaced']} of the label one-offs replaced by joins | J {pc(p['J'])}, null 95% {100 * p['lo']:.1f}-{pc(p['hi'])}, p {f'{p["p"]:.3f}'.lstrip('0')}",
    f"Calibration, label size ({S['labels']}) | {cl['hits']} of {cl['of']} at p < .05 ({pc(cl['hits'] / cl['of'])}",
    f"Calibration, first-word size ({S['first']}) | {cf['hits']} of {cf['of']} ({pc(cf['hits'] / cf['of'])})",
    f"all running text ({S['pool_all']:,} words, {S['common_all']} common types)",
    f"section H ({S['pool_H']:,} words, {S['common_H']} common types)",
    *(f"| {name} | {x['tokens']} | {x['oneoff']} | {x['split']} | {pc(x['J'])} | {pc(x['median'])} | "
      f"{100 * x['lo']:.1f}-{pc(x['hi'])} | {f'{x['p']:.3f}'.lstrip('0') if x['p'] < 1 else f'{x['p']:.3f}'} |"
      for name, x in (("Labels", A), ("Herbal first words", B))),
    f"| {W['tokens']:,} | {W['oneoff']:,} | {W['split']:,} | {pc(W['J'])} |",
]:
    has("t599.md", md, n)
for name, x in (("Labels", A), ("Herbal first words", B)):
    q = x["parts"]
    has("t599.md", md, f"| {name} | " + " | ".join(f"{q[k]:.2f}" for k in (
        "first_len", "second_len", "part_len", "common_len_type", "common_len_token", "joined_len")) + " |")
blocks = md.split("## 15 commonest parts")[1].split("**Herbal first words")
for block, x in zip(blocks, (A, B)):
    for w, n, a, b, count in x["parts"]["top"]:
        has("t599.md parts", block, f"| `{w}` | {n} | {a} | {b} | {count} |")
has("t599.md", md, f"only {len(B['parts']['top'])} distinct parts")


def sens(x, key):
    y = x[key]
    s = f"{y['p']:.3f}"
    return f"{pc(y['J'])}, {pc(y['median'])}, {s.lstrip('0') if y['p'] < 1 else s}"


for title, key in (("Null reweighted to the set's one-off lengths", "length_matched"),
                   ("Only one-offs absent from the pool", "absent"), ("Commas split words", "comma_split")):
    has("t599.md checks", md, f"| {title} | {sens(A, key)} | {sens(B, key)} |")
e = A["exploratory_per_token"]
g = B["exploratory_gallows_initial"]
has("t599.md", md, f"{pc(e['J'])} of label tokens are one-off words that split")
has("t599.md", md, f"{pc(e['median'])} (95% {100 * e['lo']:.1f}-{pc(e['hi'])})")
has("t599.md", md, f"({pc(e['oneoff_share'])} of tokens against {pc(e['null_oneoff_share'])})")
has("t599.md", md, f"{pc(g['set'])} of these words begin with a gallows (`t k p f`), against {pc(g['pool'])}")

# pages dropped for an unreadable first word: the script does not write this number
zl = repo / "voynich_20261028/data/ZL3b-n.txt"
info, pages = m.page_info(zl), set()
for raw in open(zl, encoding="utf-8"):
    x = m.L.LOC.match(raw)
    if x and x[4][0] == "P" and info.get(x[1], {}).get("section") == "H":
        pages.add(x[1])
used = len(m.load(zl)[2])
has("t599.md", md, f"{len(pages) - used} of {len(pages)} herbal pages were dropped")

for n in [
    f"{pc(A['J'])} cut into two common running-text words",
    f"median of {pc(A['median'])} (95% {100 * A['lo']:.1f}-{100 * A['hi']:.1f}, p {f'{A['p']:.2f}'.lstrip('0')})",
    f"only {pc(B['J'])} against {pc(B['median'])}",
    f"({pc(e['oneoff_share'])} of tokens against {pc(e['null_oneoff_share'])})",
    f"({pc(e['J'])} against {pc(e['median'])}; exploratory)",
    f"labels {A['tokens']} tokens, {A['oneoff']} one-off types, {A['split']} joined",
    f"herbal first words {B['tokens']} tokens, {B['oneoff']} one-offs, {B['split']} joined",
    f"parts average {A['parts']['part_len']:.1f} glyphs in labels against "
    f"{A['parts']['common_len_token']:.1f}-{A['parts']['common_len_type']:.1f} for common words",
    "commonest label parts " + ", ".join(x[0] for x in A["parts"]["top"][:5]),
    f"planted joins J {pc(p['J'])} (p {f'{p['p']:.3f}'.lstrip('0')})",
    f"calibration {pc(cl['hits'] / cl['of'])} at label size (the upper bound) and {cf['hits'] * 100 // cf['of']}% at first-word size",
    f"{pc(g['set'])} of herbal first words begin with a gallows ({pc(g['pool'])} in section H)",
]:
    has("findings.csv F674", finding, n)
add("t599.md / F674", "verdict", F[3], r["verdict"])

with open(wt / "results/t1088/compare.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(("where", "item", "logged", "replayed", "match"))
    w.writerows(rows)
bad = [x for x in rows if x[4] != "yes"]
print(len(rows), "comparisons,", len(bad), "differ")
for x in bad:
    print(x)
