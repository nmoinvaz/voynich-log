"""Exact part of the recount. Usage: t1267_count.py DL_DIR OUT_DIR"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1267_lib as lib


TABLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "t442",
                      "t442b_tables.json")


def main(dl, out, mode="natural"):
    folder = os.path.join(dl, "ivtff")
    data = {r: lib.paragraphs(folder, r) if mode == "natural"
            else lib.reviewed_paragraphs(folder, r, TABLES) for r in lib.READINGS}
    os.makedirs(out, exist_ok=True)
    pairs = lib.testable(data["ZL3b"])
    rows, passing = [], {}
    for reading in lib.READINGS:
        paras = data[reading]
        means = [lib.exact_mean(paras, *p) for p in pairs]
        obs = [lib.adjacencies(paras, *p) for p in pairs]
        tail = []
        for pair, mean, count in zip(pairs, means, obs):
            dist = lib.forward_distribution(paras, *pair)
            check = sum(i * v for i, v in enumerate(dist))
            assert abs(check - mean) < 1e-8, (pair, check, mean)
            tail.append(lib.tails(dist, count))
        raw = [t[2] for t in tail]
        adjusted, flags = lib.bh(raw)
        excess = [o > m for o, m in zip(obs, means)]
        moved = lib.displaced(pairs, raw, flags, excess)
        for i, (a, b) in enumerate(pairs):
            by = "->".join(pairs[moved[i]]) if i in moved else ""
            rows.append([reading, a, b, obs[i], "%.6f" % means[i], "%.4f" % (obs[i] / means[i]),
                         "%.8g" % tail[i][0], "%.8g" % tail[i][1], "%.8g" % raw[i],
                         "%.8g" % adjusted[i], "yes" if flags[i] else "no",
                         "%.8g" % lib.orientation_upper(paras, a, b), by])
        passing[reading] = {pairs[i]: excess[i] for i in range(len(pairs))
                            if flags[i] and i not in moved}
        before = [i for i in range(len(pairs)) if flags[i]]
        passing[reading + "-raw"] = {pairs[i]: excess[i] for i in before}
        print(reading, "paragraphs", len(paras), "lines", sum(map(len, paras)),
              "links", sum(len(p) - 1 for p in paras), "passing", len(before))
    with open(os.path.join(out, "counts.csv"), "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow("reading above below observed expected ratio upper lower two_sided bh_p "
                        "pass orientation_upper displaced_by".split())
        writer.writerows(rows)
    for suffix in ("-raw", ""):
        zl, gc = passing["ZL3b" + suffix], passing["GC2a" + suffix]
        both = [p for p in pairs if p in zl and p in gc and zl[p] == gc[p]]
        print("replications" + suffix, len(both),
              " ".join("%s->%s(%s)" % (p + ("+" if zl[p] else "-",)) for p in both))
    print("testable", len(pairs))


if __name__ == "__main__":
    main(*sys.argv[1:])
