"""Measure unequal word spans on the frozen equal-count lines."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t847_gate as g


def score(repo, dl):
    raw, info, keys = g.sources(repo, dl)
    for stem, header, rows in (("parents", "page number section slots T653", keys),
                               ("sources", "reading sha256", info)):
        g.require((g.OUT / (stem + ".csv")).read_bytes() == g.table(header, rows), stem)
    summary, coverage, lines, offsets, groups = [], [], [], [], []
    for name in g.NAMES[1:]:
        for sample in ("T653", "T709"):
            stats = Counter()
            lost = Counter()
            for page, num, sec, n, retained in keys:
                if sample == "T653" and not retained:
                    continue
                left, right = (raw[k][page, num] for k in ("ZL3b", name))
                kind, changes = g.assess(left, right)
                g.require(kind != "count", "unequal count")
                rev = g.assess(right, left)
                g.require(rev[1] == tuple((i,r,s,u,v) for i,u,v,r,s in changes), "reversal")
                starts = sum(u != r for _, u, _, r, _ in changes)
                lines.append([sample, name, sec, page, num, n, kind, len(changes), starts])
                stats["parent"] += 1
                stats["parent_slots"] += n
                if kind not in ("same", "shift", "balanced"):
                    lost[kind, "lines"] += 1
                    lost[kind, "slots"] += n
                    continue
                offsets.extend([sample, name, page, num, kind, i+1, u, v, r, s]
                               for i, u, v, r, s in changes)
                for label in ("all", kind):
                    stats[label, "lines"] += 1
                    stats[label, "slots"] += n
                    stats[label, "changed"] += len(changes)
                    stats[label, "starts"] += starts
            for reason in ("left_unreadable", "right_unreadable", "both_unreadable", "stream"):
                coverage.append([sample, name, reason, lost[reason, "lines"], lost[reason, "slots"]])
            for label in ("same", "shift", "balanced"):
                groups.append([sample, name, label, *(stats[label, k] for k in
                                                     ("lines", "slots", "changed", "starts"))])
            count, n, changed, starts = (stats["all", k] for k in ("lines", "slots", "changed", "starts"))
            for key, parent in (("lines", "parent"), ("slots", "parent_slots")):
                g.require(stats["all", key] + sum(v for (_, k), v in lost.items() if k == key)
                          == stats[parent], "coverage")
            summary.append([sample, name, stats["parent"], count, count-stats["same", "lines"],
                            n, changed, f"{100*changed/n:.5f}" if n else "", starts,
                            f"{100*starts/n:.5f}" if n else "", int(g.flag(changed,n))])
    g.save("lines", "sample other section page number slots kind changed starts", lines)
    g.save("offsets", "sample other page number kind slot ZL_start ZL_end other_start other_end", offsets)
    g.save("coverage", "sample other reason lines slots", coverage)
    g.save("groups", "sample other kind lines slots changed starts", groups)
    g.save("score", "sample other parent eligible affected slots changed percent starts start_pct flag", summary)
    print((g.OUT / "score.csv").read_text(), end="")
    print("untestable" if min(r[5] for r in summary)<500 else
          "refuted" if any(r[-1] for r in summary) else "supported")


if __name__ == "__main__":
    score(Path(sys.argv[1]), Path(sys.argv[4]))
