"""Exact counts with each reviewed convention switched off in turn."""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1306_recount as t  # noqa: E402

STEPS = {
    "page": ("plan.md:18 says only that the stratum is the page fNNN[rv][n]", "the fRos loci counted", "loci on pages not named fNNN[rv][n] skipped"),
    "gallows": ("plan.md:17 names classify and vx.glyphs but not how benched gallows class", "cth ckh cph cfh as other", "benched gallows class as t k p f"),
    "bare_bracket": ("plan.md:16 covers [a:b] only", "[a] left as is", "[a] read as a"),
    "gap_break": ("plan.md:16 says <-> is ignored; t726_labels.py:37 makes it a word break", "tag removed", "<-> breaks the word"),
    "openers": ("plan.md:31 names T343's pairs without their rules", "consecutive P loci of one <%>..<$> paragraph, first word only",
                "lines of pages with $L, first all-a-z word, lines with none skipped, @ opens a paragraph"),
    "chain_shuffle": ("t726.md:117 says permuted inside each page's chains", "each chain permuted alone", "all chain labels of a page permuted together"),
    "plant_gain": ("plan.md:27 names T708's plant", "one hit per swap", "a swap may add two hits"),
    "marker": ("plan.md:14 lists the markers @ + * = ~ & only; f89v2.26 in IT2a is marked !", "the ! locus is a label locus and breaks the chain",
               "the ! locus is not read, so its neighbours pair"),
}


def measure():
    out = {}
    for reading, name in t.FILES.items():
        u, chains = t.units(t.parse(t.DATA / name))
        opener = t.line_pairs(t.DATA / name)[0] if "openers" in t.ON else u["opener"]
        pages = {r[0] for r in u["label"]}
        for key, rows in (("labels", u["label"]), ("openers_on_label_pages", [r for r in opener if r[0] in pages]), ("under_line", u["under"])):
            g = t.strata(rows)
            o, e = sum(t.total(a, b) for a, b in g), t.expected(g)
            out[f"{reading} {key}"] = f"{o}/{e:.1f} over {len(rows)}"
        if reading == "ZL3b":
            out["ZL3b chain mean"] = f"{t.chain_test(chains, 2000)['mean']:.1f}"
    return out


if __name__ == "__main__":
    base = measure()
    with open(sys.argv[1], "w", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(["step", "where", "other reading", "reviewed convention", "effect (reviewed -> other)"])
        for step in t.CONVENTIONS:
            where, other, used = STEPS[step]
            t.ON.remove(step)
            moved = measure()
            t.ON.add(step)
            diff = "; ".join(f"{k}: {base[k]} -> {moved[k]}" for k in base if base[k] != moved[k])
            if step == "plant_gain":
                diff = "gate only: draw-based detected and false counts; no exact value moves"
            w.writerow([step, where, other, used, diff or "none on these counts"])
        w.writerow(["post_stem", "t726.md:34 and F821 give numbers; the files read before the count define no post-stem unit", "no count possible",
                    "t721_post.py: first word after each line's first <-> under the same, lines as under openers", "needed for every post-stem row"])
        w.writerow(["type_floor", "t726.md:119 lists six types", "every type scored", "types with fewer than 20 pairs left out",
                    "La and Lc are not in the table"])
        w.writerow(["bootstrap_stream", "plan.md:23 uses numpy default_rng(726); standard library only here", "same draws", "random.Random draws",
                    "interval bounds compared within 3 Monte Carlo standard errors"])
    print(Path(sys.argv[1]).read_text())
