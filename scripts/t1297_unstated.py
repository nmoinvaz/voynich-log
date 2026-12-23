#!/usr/bin/env python3
"""Effect of each unstated parse step on counts and pool expectations. Usage: IVTFF_DIR OUT_CSV"""
import csv, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1297_recount import BLIND, CATS, CODE, GALLOWS, READINGS, Section, read_pages

STEPS = dict(
    at_starts=("paragraph start", "a locus marked @ also starts a paragraph", "only <%>, <$> or a page start"),
    end_closes=("paragraph end", "<$> is ignored", "the line after <$> starts a paragraph"),
    whole_words=("opening", "first sign of the first word made only of a-z; words with ?, @nnn;, apostrophe or capitals are skipped",
                 "first sign of the line, unreadable signs kept as non-gallows"),
    mark_stays=("dropped line", "a paragraph mark on a dropped line is lost", "the mark passes to the next line"),
    numbered_pages=("page names", "only f<number> pages", "any page name"),
)

def values(ivtff, conv):
    out = []
    for reading in READINGS:
        pages = read_pages(ivtff / f"{reading}-n.txt", conv)
        for s, cats in (("A", CATS[:1]), ("B", CATS)):
            sec = Section([p for p in pages if p[1] == s])
            obs = sec.observed([l[3] for l in sec.lines])
            exact = sec.exact("type", GALLOWS, GALLOWS)
            for c in cats:
                out.append((f"{reading} {s} {c}", obs[c], f"{exact[c]:.3f}"))
    return out

def main():
    ivtff, dest = Path(sys.argv[1]), Path(sys.argv[2])
    code = values(ivtff, CODE)
    with open(dest, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("step", "reviewed_convention", "first_pass_reading", "cell",
                    "O_reviewed", "O_if_first_pass", "E_reviewed", "E_if_first_pass"))
        for key, (step, theirs, mine) in STEPS.items():
            changed = [(a, b) for a, b in zip(code, values(ivtff, {**CODE, key: BLIND[key]})) if a != b]
            if not changed:
                w.writerow((step, theirs, mine, "no scored cell changes", "", "", "", ""))
            for a, b in changed:
                w.writerow((step, theirs, mine, a[0], a[1], b[1], a[2], b[2]))

if __name__ == "__main__":
    main()
