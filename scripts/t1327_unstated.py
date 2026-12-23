"""Effect of each step T712's plan leaves unstated: drop one reviewed convention at a time."""
import csv
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("rc", Path(__file__).resolve().parent / "t1327_recount.py")
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

STEPS = {
    "words": ("Line opening is the first glyph of the first word made wholly of a-z; words with ?, @nnn; or "
              "capitals are skipped, and a line with no such word is dropped and its neighbors become adjacent",
              "First glyph of the line, unreadable openings kept as class other"),
    "lang": ("Only pages with $L = A or B are read", "All pages"),
    "fros": ("Pages whose name is not f<number><r|v><digit> (fRos) are not read", "All pages"),
    "starts": ("A paragraph starts at <%>, an @ locator or a new page; <$> is ignored",
               "Starts at <%> or after <$> or a new page"),
    "plant": ("Plant applies only swaps that raise the total without passing the target, chosen among all such swaps",
              "Random swaps kept if the total does not fall"),
    "folio": ("Folio order is the page's position among ZL3b headers counted from 0, for both readings",
              "Position in the reading's own file, from 1"),
}


def facts(run):
    g = {f"{r['hand']}|{r['quire']}": r for r in run["ZL3b"]["groups"]}
    zl, it = run["ZL3b"]["hands"], run["IT2a"]["hands"]
    out = {"ratio": f"{run['ratio']:.4f}"}
    for key, r in g.items():
        for field in ("paragraphs", "lines", "O", "planted", "completed", "detected", "folio_order"):
            if field in r:
                out[f"{key} {field}"] = r[field]
    out["hand1 pooled"] = f"{zl['1']['pooled']:.3f}"
    out["hand1 H p ZL"] = f"{zl['1']['H_p']:.3f}"
    out["hand1 call ZL"] = zl["1"]["call"]
    out["hand1 H p IT"] = f"{it['1']['H_p']:.3f}"
    out["hand1 call IT"] = it["1"]["call"]
    out["hand2 H p ZL"] = f"{zl['2']['H_p']:.3f}"
    return out


def main():
    full = facts(rc.recount(frozenset(rc.ALL)))
    with Path(sys.argv[1]).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "blind_reading", "changed_values", "effect_reviewed_to_blind"])
        for name, (theirs, mine) in STEPS.items():
            other = facts(rc.recount(frozenset(rc.ALL) - {name}))
            diff = [f"{k} {v}->{other.get(k, '-')}" for k, v in full.items() if other.get(k) != v]
            w.writerow([name, theirs, mine, len(diff), "; ".join(diff) or "none"])
        for name, text in (("bench", "Bench gallows open a line as their gallows"),
                           ("headers", "Hand, section and language from each reading's own headers, quire from ZL3b")):
            w.writerow([name, text, "Same or no bearing on the seven pairs", 0, "none"])


if __name__ == "__main__":
    main()
