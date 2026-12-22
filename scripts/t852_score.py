"""Compare readings of the same native tokens with their quire omitted."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t852_gate as g


def score(dl):
    g.save("gate", "mapped words unreadable self_changes status", [[54,36663,685,0,"pass"]], True)
    native, training, _, folds, quire = g.inventory(dl, True)
    pooled = g.tables()["GC"]
    total, summary, changes, units = Counter(), [], [], []
    for q, indices in folds.items():
        local = {k:r for k,r in native.items() if quire.get(k[0])==q}
        refit = g.fit(training,indices)
        diff = [[q,u,pooled.get(u,"?"),refit.get(u,"?")] for u in sorted(pooled.keys()|refit.keys())
                if pooled.get(u,"?") != refit.get(u,"?")]
        units.extend(diff)
        before, after = g.render(local, pooled), g.render(local, refit)
        kinds = g.differences(before, after)
        g.require(not (total.keys() & before.keys()), "overlap between folds")
        total.update(before.keys())
        c = Counter(kinds.values())
        for k in sorted(kinds):
            changes.append([q,*k,kinds[k]])
        g.save("folds/"+q, "page number word before_readable after_readable change",
               [[*k,int(before[k] is not None),int(after[k] is not None),kinds.get(k,"same")]
                for k in sorted(before)])
        unknown = sum(v is None for v in before.values())
        g.require(unknown+c["loss"]-c["gain"] == sum(v is None for v in after.values()),
                  "unreadable reconciliation")
        summary.append([q,len(before),unknown,c["spelling"],c["loss"],c["gain"],len(kinds)])
        print(summary[-1],flush=True)
    expected = {k for k in g.render(native,pooled) if quire.get(k[0])}
    g.require(set(total)==expected and max(total.values())==1, "fold coverage")
    summary.append(["all", *(sum(col) for col in list(zip(*summary))[1:])])
    for row in summary:
        row.append(f"{100*row[6]/row[1]:.6f}" if row[1] else "")
    g.save("units", "quire native pooled omitted", units)
    g.save("changes", "quire page number word change", changes)
    g.save("score", "quire words pooled_unreadable spelling loss gain changed percent", summary)
    g.require(len(changes) == summary[-1][6], "change total")
    print(summary[-1],g.verdict(len(changes),len(total)))


if __name__ == "__main__":
    score(Path(sys.argv[4]))
