"""T1515: change one unstated step at a time. Usage: t1515_toggles.py DATA_DIR OUT_CSV"""
import csv
import re
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1515_reviewed as rv  # noqa: E402


def load(path, loci_types="P", panels_only=True, comma=".", clean=True, gap="."):
    lang, loci = {}, []
    name = r"f\d+[rv]\d?" if panels_only else r"f[^.>]+"
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        h = re.match(rf"<({name})>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(rf"<({name})\.(\d+),[@+*=~&]?([A-Z])\w?>\s*(.*)", raw)
        if not m or m[3] not in loci_types:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", gap)
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", comma)
        words = [w for w in t.split(".") if w.strip() and (not clean or re.fullmatch(r"[a-z]+", w))]
        if words:
            loci.append((m[1], m[2], words))
    return lang, loci


def main():
    path = Path(sys.argv[1]) / "ivtff" / "ZL3b-n.txt"
    base = rv.values(*load(path))
    targets = {n: t for n, t in rv.TARGETS if t is not None}
    rows = []

    def add(step, v):
        failed = [n for n, t in targets.items() if str(v[n]) != t]
        rows.append([step, len(failed), v["runs"], v["pairs"], v["share_any"], v["share_opposite"],
                     v["triple_sites"], v["abab_sites"], v["all_expected"], v["chance_both"]])

    add("reviewed convention", base)
    for step, kw in (("all locus types", {"loci_types": "PLCR"}), ("unnumbered pages kept", {"panels_only": False}),
                     ("comma joins words", {"comma": ""}), ("words with other marks kept", {"clean": False}),
                     ("drawing gap joins words", {"gap": ""})):
        add(step, rv.values(*load(path, **kw)))
    lang, loci = load(path)
    chol = rv.runs(loci, "chol")
    pairs = [(a, b) for a, b in combinations(chol, 2) if a[:2] != b[:2]]
    any_opposite = sum((a[3] is not None and a[3] == b[4]) or (a[4] is not None and a[4] == b[3]) for a, b in pairs)
    add("opposite counted even with a same-side match", base | {"share_opposite": rv.pct(any_opposite, len(pairs))})
    k = base["all_cthaiin"]
    for step, slots in (("expectation uses run neighbor slots", base["run_slots"]),):
        add(step, base | {"all_slots": slots, "all_expected": f"{k * slots / base['all_words']:.2f}"})
    exact = [t for t in rv.runs(loci, None, 3) if t[5] == 3]
    add("triple means run of exactly three", base | {"triple_sites": len(exact),
                                                   "triple_words": len({t[2] for t in exact})})
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["change", "report_values_failed", "runs", "pairs", "share_any", "share_opposite",
                    "triple_sites", "abab_sites", "all_expected", "chance_both"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
