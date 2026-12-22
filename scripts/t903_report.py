"""Summarize all registered parser contrasts without treating stops as flips."""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t903_gate as g


def main():
    plans = g.plans()
    summary, guards, effects = [], [], []
    for n, (code,evidence,fields) in plans.items():
        if n in (867,874,881):
            continue
        modes = [m for m,c in zip(g.STEPS,code) if c in "DS"]
        if not modes:
            g.require(n in (885,886), "structural")
            summary.append((n,"no lexical input","","","",""))
            continue
        rows = g.read(g.OUT/f"t{n}.csv")
        g.require([r["change"] for r in rows]==["native"]+modes,"coverage")
        start = rows[0]
        groups = {k:[] for k in ("moved","same","guard","flip")}
        for row in rows[1:]:
            tag = row["change"]
            groups[row["result"]].append(tag)
            if row["result"] == "guard":
                guards.append((n,tag,row["values"]))
                continue
            if row["call"] != start["call"]:
                groups["flip"].append(tag)
            if row["result"]=="moved":
                effects.append((n,tag,fields,start["values"],row["values"],start["call"],row["call"]))
        summary.append((n,start["call"],*(" ".join(v) for v in groups.values())))
    g.save("census","producer native moved unchanged guarded flipped",summary)
    g.save("guards","producer step guard",guards)
    g.save("effects","producer step fields native variant old_call new_call",effects)
    print(len(effects),len(guards))
    print(*summary,sep="\n")


if __name__=="__main__":
    main()
