import sys
from pathlib import Path

import t1262_recount as t

DATA = Path.home() / "Source/voynich-log/dl/ivtff"
ROWS = [
    ("lang", "pages used", "all pages", "only pages with a Currier language ($L)"),
    ("alpha", "words with ?, apostrophe or @nnn; codes", "kept", "dropped from the line"),
    ("tilde", "<~> mark", "word break", "removed, joining the two words"),
    ("bench", "class of benched gallows (ckh cth cph cfh)", "X", "the gallows k t p f"),
    ("atstart", "paragraph start", "<%> only", "<%> or an @ locus"),
    ("skipempty", "P line with no kept word", "stays between its neighbours", "removed, neighbours pair"),
    ("pageid", "page names", "any", "f<n>r/v only"),
    ("firstgap", "first split of a line", "first <->, words on both sides of it", "first <-> with any word before and after"),
]


def figures(name, opts):
    u = t.units(t.line_pairs(DATA / t.FILES[name], opts), opts)
    out = []
    for k in ("post", "openers"):
        pages = t.by_page(u[k])
        o = sum(t.total(a, b) for a, b in pages)
        e = sum(t.expected(a, b, t.SEVEN) for a, b in pages)
        out.append(f"{k} {len(u[k])} pairs/{len(pages)} pages {o}/{e:.2f}")
    return "; ".join(out)


def main():
    import csv
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["step", "natural reading", "reviewed convention", "reading", "own figures", "own with this step only",
                "reviewed without this step", "reviewed figures"])
    for key, step, mine, theirs in ROWS:
        for name in t.FILES:
            w.writerow([step, mine, theirs, name, figures(name, t.OWN), figures(name, dict(t.OWN, **{key: True})),
                        figures(name, dict(t.REVIEWED, **{key: False})), figures(name, t.REVIEWED)])
    same = "same as reviewed"
    for step, mine in [("stem", "the <-> mark, each file's own"), ("seven pairs", "upper>lower, C = ch, H = sh"),
                       ("plant", "exchange within page, then random raising swaps within page, not passing round(1.37 x E)")]:
        w.writerow([step, mine, same, "both", "", "", "", "no effect"])


if __name__ == "__main__":
    main()
