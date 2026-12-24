"""T1770 Stage 1: every finding whose committed result files name one of the 14 texts.
Usage: t1770_list.py OUT.md"""
import collections, csv, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = "Amuzgo Arabic Barasana Cabecar Camsa Chinantec Ewe Farsi Jakalteko Kabyle Lukpa Tachelhit Tuareg Zarma".split()
PAT = re.compile(r"(?<![A-Za-z])(" + "|".join(NAMES) + r")(?![a-z])")

# finding: (deciding value, bar)
RERUN = {
    "F426": ("Members of each group at or above V = .777: 0 of 79 languages, 0 of 34 gibberish, 0 of 3 singles; top language .579. Greek .522, Hebrew .518, sanity +.095",
             "A group reaches at >= 10% of members. Controls: Greek and Hebrew above the language median; sanity >= +.03"),
    "F525": ("Designed texts reaching: none. Korean blocks MF .831 with 510 units", "Reaches if MF >= V (.774) and TPK >= .75 T (T = 2,537 / 2,681)"),
    "F408": ("Coded halves own-first / top 3: full 77% / 86%, core 62% / 71%", "A mode passes at >= 70% and >= 90%"),
    "F412": ("Part 1: lowest median h2 at k = 15, 2.980 (German): merged consonants cannot reach", "Can reach if <= 2.324 + .1; cannot if > 2.324 + .3"),
    "F413": ("Part 2: four cells undecided. Controls first / top 3: H 100/100 and 96/99, M 92/92 and 92/94", "Control >= 70% and >= 90%. Match needs JSD <= q95 and margin >= median margin in both transcriptions"),
    "F421": ("Coded asymmetry within .05 of plain in 68 of 78 languages (87%): control-failed", ">= 90% of languages"),
    "F435": ("No language appears for either key or layout. Lowest D 1.09 to 1.58; control 8 of 10", "Appears if same language in both transcriptions with D <= .909. Control >= 7 of 10"),
    "F519": ("R .873 (ZL), .864 (IT2a); lowest natural .873; planted .741: refuted", "Supported if R <= lowest natural - .05 and below both generators; refuted if R > lowest natural - .02. Control: plant <= lowest natural - .05"),
    "F364": ("Start agreement .31; coverage ratio Voynich 1.48, control 2.35: refuted", "Survives if agreement >= .8 and ratio >= half the control's; refuted if agreement < .5 or ratio fails"),
    "F362": ("B 200 merges Arabic share 1.11 (gain +.0832 against control +.0750), next language .20: candidate flag", "Candidate if share >= .5 with a .2 lead over the next language"),
    "F363": ("Generated gains +.0099, +.0231, +.0197; Voynich mean +.0584: candidate stands", "Explained by control if any generated gain >= half the Voynich mean (.0292)"),
}
SOLVER = "F344 F347 F368 F370 F372 F393 F424 F425 F436 F456 F469 F482 F483 F484 F490 F510 F531 F532 F536 F537 F563 F574 F604 F657 F701 F772".split()
SOURCE = "F730 F769 F790 F833 F855 F882 F905 F912 F936 F940 F979 F980 F1067 F1109 F1131 F1149 F1225 F1257 F1284 F1305 F1307 F1316 F1327 F1625 F1659 F1772".split()
OWN = "F052 F203 F238 F239 F526 F527 F528 F529 F547 F571 F735 F741 F1072".split()
SELECT = "F1847 F1848 F1850".split()
CLASSES = (
    (SOLVER, "solver", "Arabic or Turkish through bible_letters, which joins words: the letter string does not change, only the 30,000-word head and tail split, and neither language sets the call. Not rerun"),
    (SOURCE, "source", "Replay, recount or audit of another finding. Not rerun; follows its source"),
    (OWN, "own reader", "No deciding value reads bible_u words of these texts (own reader, prose, or no Bible input). Not rerun"),
    (SELECT, "selection", "bible_u only picks the languages; the words come from the script's own mark-stripping reader. Not rerun"),
)


def files():
    out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "results"], capture_output=True, text=True, check=True).stdout.split("\0")
    return [f for f in out if f and not f.startswith("results/t1770/")]


if __name__ == "__main__":
    rows = list(csv.DictReader(open(ROOT / "findings.csv", encoding="utf-8")))
    named = collections.defaultdict(set); first = {}
    for f in files():
        if (ROOT / f).is_symlink(): continue
        try: text = (ROOT / f).read_text(encoding="utf-8")
        except UnicodeDecodeError: continue
        hit = set(PAT.findall(text))
        if not hit: continue
        m = re.match(r"results/[tT](\d+)", f); task = f"T{int(m[1]):03d}" if m else None
        named[task] |= hit; first.setdefault(task, f)
    found = [r for r in rows if r["task_id"] in named]
    ids = {r["id"] for r in found}
    groups = [set(RERUN)] + [set(c[0]) for c in CLASSES]
    lost = sorted(ids - set().union(*groups))
    if lost: sys.exit(f"unclassified: {lost}")
    md = ["# T1770 Stage 1 list\n",
          f"Findings whose task's committed result files name one of the 14 texts: {len(found)}. Built by `scripts/t1770_list.py`.\n",
          "## Rerun, in this order\n", "| Finding | Task | Deciding value (committed) | Bar |", "|---|---|---|---|"]
    by = {r["id"]: r for r in rows}
    order = "F426 F525 F408 F412 F413 F421 F435 F519 F364 F362 F363".split()
    md += [f"| {i} | {by[i]['task_id']} | {RERUN[i][0]} | {RERUN[i][1]} |" for i in order]
    for members, label, why in CLASSES:
        hit = [r for r in found if r["id"] in members]
        md += [f"\n## Listed, {label}: {len(hit)}\n", why + ".\n", "| Finding | Task | Verdict | Key numbers as logged |", "|---|---|---|---|"]
        for r in hit:
            k = r["key_numbers"].replace("|", "/")
            md.append(f"| {r['id']} | {r['task_id']} | {r['verdict']} | {k if len(k) <= 160 else k[:157] + '...'} |")
    unmapped = sorted(str(first[t]) for t in named if not any(r["task_id"] == t for r in rows))
    md += ["\n## Result files naming a text with no finding row\n"] + [f"- `{p}`" for p in unmapped] if unmapped else []
    Path(sys.argv[1]).write_text("\n".join(md) + "\n", encoding="utf-8")
    print(len(found), "findings;", len(order), "to rerun")
