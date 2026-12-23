"""Compare the recount with results/t059.md and F072.

usage: t1433_checks.py RECOUNT.json REPORT.md OUTDIR
"""
import csv
import json
import re
import sys

F072_B = {"initial": "saiin sain sol sar sor", "final": "am dam otam qokam okam"}
F072_COUNTS = {("A", "initial"): 5, ("B", "initial"): 9, ("A", "final"): 3, ("B", "final"): 8}
STEPS = {
    "braces": ("letters inside {...} deleted, as the loader ran when logged", "braces removed, letters kept"),
    "unreadable": ("a word with ? or @nnn; is removed before the edges are taken", "it keeps its place and is not counted"),
    "minlen": ("lines with at least 3 words", "lines with at least 2 words"),
    "drawing_gap": ("only <-> breaks words; <~> is deleted", "<-> and <~> both break words"),
    "apostrophe": ("a word with an apostrophe is removed", "apostrophe stripped, word kept"),
    "capitals": ("a word with a capital letter is removed", "lowercased"),
    "rosettes": ("page fRos is left out by the page-name pattern", "fRos included as Currier B"),
}


def shown(cell):
    top = ", ".join(f"{w} {c}" for w, c, _ in cell["top"][:6]).split(", ")
    return {"count": f"{cell['rare_count']}/20", "top": top, "examples": ", ".join(cell["rare"][:8])}


def values(run):
    out = {}
    for lang in "AB":
        for edge in ("initial", "final"):
            s = shown(run[lang][edge])
            out[f"{lang} {edge} rare share"] = s["count"]
            for i, pair in enumerate(s["top"], 1):
                out[f"{lang} {edge} top {i}"] = pair
            out[f"{lang} {edge} examples"] = s["examples"]
    for (lang, edge) in F072_COUNTS:
        out[f"F072 {lang} {edge} rare share"] = out[f"{lang} {edge} rare share"]
    for edge, words in F072_B.items():
        for w in words.split():
            out[f"F072 B {edge} {w}"] = "rare" if w in run["B"][edge]["rare"] else "not rare"
    return out


def target(report):
    out = {}
    with open(report) as f:
        for row in f:
            m = re.match(r"\| Voynich ([AB]) \| (initial|final) \| (\S+) \| (.*?) \| (.*?) \|", row)
            if not m:
                continue
            lang, edge, share, top, examples = m.groups()
            out[f"{lang} {edge} rare share"] = share
            for i, pair in enumerate(top.split(", "), 1):
                out[f"{lang} {edge} top {i}"] = pair
            out[f"{lang} {edge} examples"] = examples
    assert len(out) == 32
    for (lang, edge), n in F072_COUNTS.items():
        out[f"F072 {lang} {edge} rare share"] = f"{n}/20"
    for edge, words in F072_B.items():
        for w in words.split():
            out[f"F072 B {edge} {w}"] = "rare"
    return out


def main(recount, report, outdir):
    with open(recount) as f:
        runs = {k: values(v) for k, v in json.load(f).items()}
    with open(recount) as f:
        raw = json.load(f)
    want = target(report)
    judged = runs["reviewed_drop"]
    with open(f"{outdir}/checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T059", "recount", "tolerance", "deciding", "pass", "committed_loader", "blind"])
        for name, value in want.items():
            w.writerow([name, value, judged[name], 0, "yes", "yes" if judged[name] == value else "no",
                        runs["reviewed_keep"][name], runs["blind_keep"][name]])
    with open(f"{outdir}/unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "blind_reading", "effect_of_blind_reading_alone"])
        for step, (ours, other) in STEPS.items():
            run = runs["reviewed_keep" if step == "braces" else "undo_" + step]
            moved = [f"{n}: {judged[n]} -> {run[n]}" for n in want if run[n] != judged[n]]
            w.writerow([step, ours, other, "; ".join(moved) or "no checked value moves"])
        ties = "; ".join(f"{l} {e}: {raw['reviewed_drop'][l][e]['tie_range'][0]} to {raw['reviewed_drop'][l][e]['tie_range'][1]}"
                         for l in "AB" for e in ("initial", "final"))
        w.writerow(["ties at 20th place", "order of first appearance", "same", f"rare count over any tie break: {ties}"])
        w.writerow(["examples shown", "first 8 rare types by rank", "same", "B initial has 9 rare types; dchedy is not listed"])
        w.writerow(["loci", "paragraph (P) loci only", "same", "none"])
        w.writerow(["rare test", "count mid / all mid words < 0.2 x edge count / all edge words", "same", "none"])
    n = sum(judged[k] == v for k, v in want.items())
    for key in ("reviewed_drop", "reviewed_keep", "blind_keep", "blind_drop"):
        print(key, sum(runs[key][k] == v for k, v in want.items()), "of", len(want))
    print("fail", [k for k, v in want.items() if judged[k] != v], n)


if __name__ == "__main__":
    main(*sys.argv[1:4])
