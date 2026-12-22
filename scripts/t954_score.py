"""Count composite choices on shared lines after checking the frozen gate."""
import argparse
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t954_gate import compare, gate, require, save, verdict


def check(rows, table, sites, skipped):
    # Expand each reading letter by letter and attach separators to the next letter.
    streams = []
    for i, r in enumerate(rows):
        letters = []
        for word, sep in zip(r["toks"], r["seps"]):
            for u in word:
                text = table[u] if i == 1 else u
                for j, ch in enumerate(text):
                    letters.append((ch.lower(), sep, j))
                    sep = ""
        streams.append(letters)
    expected, excluded = [], []
    for pos, (z, g, f) in enumerate(zip(*streams, strict=True)):
        require(z[0] == g[0] == f[0], "aligned letter")
        if not pos or bool(z[1]) == bool(g[1]):
            continue
        if g[2]:
            excluded.append(pos)
        else:
            expected.append((pos, "ZL" if z[1] else "GC", z[1] or g[1], f[1], int(f[1] == "")))
    require(expected == sites and excluded == skipped, "letterwise recount")


def score(dl, verify):
    indexes, table = gate(dl)
    keys = sorted(set().union(*indexes))
    coverage, sites = [], []
    counts = Counter()
    for key in keys:
        rows = [idx.get(key) for idx in indexes]
        stage, kept, skipped = compare(*rows, table)
        if stage == "eligible":
            check(rows, table, kept, skipped)
        counts[stage] += 1
        coverage.append((*key, stage, len(kept), len(skipped), " ".join(map(str, skipped))))
        sites.extend((*key, *item) for item in kept)

    losses = []
    left = len(keys)
    for stage in ("missing", "drawing", "nonplain", "different"):
        left -= counts[stage]
        losses.append((stage, counts[stage], left))
    require(left == counts["eligible"], "line partition")
    lines_with_sites = sum(r[3] > 0 for r in coverage)
    require(sum(r[3] for r in coverage) == len(sites), "site partition")
    summary, totals = [], []
    for source in ("ZL", "GC"):
        for kind, sep in (("all", None), ("definite", "."), ("doubtful", ",")):
            group = [r for r in sites if r[3] == source and (sep is None or r[4] == sep)]
            joins = sum(r[-1] for r in group)
            n = len(group)
            dots = sum(r[-2] == "." for r in group)
            commas = sum(r[-2] == "," for r in group)
            require(joins + dots + commas == n, "RF outcomes")
            if sep is None:
                totals.append((joins, n))
            summary.append((source, kind, len({r[:2] for r in group}), n, joins, dots, commas,
                            f"{joins/n:.8f}" if n else ""))
    call = verdict(*totals)
    save("coverage", "page number stage sites skipped skipped_offsets", coverage, verify)
    save("losses", "reason excluded remaining", losses, verify)
    save("sites", "page number offset source source_cut rf_cut joined", sites, verify)
    save("summary", "source kind lines sites joins rf_dot rf_comma join_share", summary, verify)
    save("call", "union eligible lines_with_sites inside_gc_unit sites verdict",
         [(len(keys), left, lines_with_sites, sum(r[4] for r in coverage), len(sites), call)], verify)
    print(call)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dl", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    score(args.dl, args.verify)
