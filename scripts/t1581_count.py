"""Retained token of each later line under pooled and own vocabularies.

python3 t1581_count.py REPO DATA OUTDIR
"""
import collections
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1581_clean as clean
import t1581_gate as gate
import t1581_parse as parse


def write(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(head)
        out.writerows(rows)


def main(repo, data, outdir):
    opt = clean.DEFAULT
    total_files, bad = parse.check_manifests(repo, data)
    blocks, screened = gate.run(repo, data, opt)
    gates = [("manifest", "files differing", len(bad), 0)]
    for wid, got, want in screened:
        gates += [(wid, k, got[k], want[k]) for k in gate.FIELDS]
    selected = sum(g["later"] for w, g, _ in screened if w in parse.ADMITTED)
    gates.append(("panel", "selected later", selected, 84556))
    write(os.path.join(outdir, "gate.csv"), ("id", "item", "recount", "published", "pass"),
          [row + (int(row[2] == row[3]),) for row in gates])
    print("manifest files", total_files, "differing", len(bad))
    print("gate misses", sum(r[2] != r[3] for r in gates), "of", len(gates))

    witness, changes, total = [], [], collections.Counter()
    for wid in parse.ADMITTED:
        pooled = own = None
        if wid[0] not in clean.EXPLICIT_ONLY:
            pooled = clean.vocabulary(blocks, clean.pool_ids(wid, opt, parse.ADMITTED), opt)
            own = clean.vocabulary(blocks, [wid], opt)
        c = collections.Counter()
        for bn, ln, first, prev, line in clean.lines_of(blocks[wid], opt):
            if first:
                continue
            a = clean.decide(wid, prev, line, pooled, opt)
            b = clean.decide(wid, prev, line, own, opt)
            x, y = clean.slot(a, line), clean.slot(b, line)
            c["lines"] += 1
            c["retained_pooled"] += x != 0
            c["retained_own"] += y != 0
            c["slot %d>%d" % (x, y)] += 1
            c["pooled %s" % (a or "kept")] += 1
            c["own %s" % (b or "kept")] += 1
            if x != y:
                c["moves"] += 1
                c["reason %s>%s" % (a or "kept", b or "kept")] += 1
            elif a != b:
                c["same_slot_reason_change"] += 1
            if x != y or a != b:
                changes.append((wid, bn, ln, x, y, a or "kept", b or "kept"))
        total.update(c)
        crossed = (c["retained_pooled"] >= 1000) != (c["retained_own"] >= 1000)
        witness.append((wid, c["lines"], c["moves"], "%.2f" % (100 * c["moves"] / c["lines"]),
                        c["retained_pooled"], c["retained_own"], c["slot 1>2"], c["slot 2>1"],
                        c["slot 1>0"] + c["slot 2>0"], c["slot 0>1"] + c["slot 0>2"],
                        c["reason kept>rare"], c["same_slot_reason_change"],
                        int(c["moves"] * 20 > c["lines"]), int(crossed)))
    write(os.path.join(outdir, "witnesses.csv"),
          ("id", "later_lines", "moves", "share_pct", "retained_pooled", "retained_own",
           "first_to_second", "second_to_first", "losses", "recoveries", "kept_to_rare",
           "same_slot_reason_change", "over_5pct", "crosses_1000"), witness)
    write(os.path.join(outdir, "totals.csv"), ("item", "count"),
          sorted(total.items()) + [("share_pct", "%.2f" % (100 * total["moves"] / total["lines"]))])
    write(os.path.join(outdir, "changes.csv"),
          ("id", "block", "line", "slot_pooled", "slot_own", "pooled", "own"), changes)
    for row in witness:
        print(*row)
    for k, v in sorted(total.items()):
        print(k, v)
    print("over 5%:", " ".join(r[0] for r in witness if r[12]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
