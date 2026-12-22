"""Count gallows only after the slot and margin controls pass."""
from collections import Counter
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t853_gate as g


def score(repo, dl):
    with (g.OUT/"gate.csv").open() as f:
        gates = list(csv.DictReader(f))
    g.require([(r["reading"],r["status"]) for r in gates] ==
              [(name,"pass") for name in g.NAMES], "controls")
    summary, paired, draws, calls = [], [], [], []
    for name, gate in zip(g.NAMES, gates):
        keys,margins,cells,digest = g.inventory(repo,dl,name,True)
        g.require(digest==gate["sha256"], "source changed")
        hits = Counter()
        for section,page,fifth,parity,a,b,pos in keys:
            if cells[page,a][0][pos] and cells[page,b][0][pos]:
                hits[section] += 1
                paired.append([name,section,page,fifth,parity,a,b,pos])
        samples = {}
        for j,sec in enumerate(("A","B")):
            rows = [r for k,r in margins.items() if k[0]==sec]
            samples[sec] = g.null(rows,9999,g.rng(name,2,0,j))
        samples["pooled"] = samples["A"]+samples["B"]
        hits["pooled"] = hits["A"]+hits["B"]
        draws.extend([name,i+1,a,b,a+b] for i,(a,b) in enumerate(zip(samples["A"],samples["B"])))
        for sec in ("pooled","A","B"):
            values = samples[sec]
            observed = hits[sec]
            rows = [r for k,r in margins.items() if sec in ("pooled",k[0])]
            expected = g.expectation(rows)
            g.require(expected>0,"no expectation")
            p = g.upper_tail(values, observed)
            summary.append([name,sec,sum(r[0] for r in rows),len(rows),observed,
                            f"{float(expected):.6f}",f"{float(observed/expected):.6f}",
                            f"{values.mean():.6f}",int((values>=observed).sum()),
                            int((values==observed).sum()),f"{p:.4f}"])
            if sec=="pooled":
                calls.append(p<=.05)
    g.save("hits","reading section page fifth parity upper lower offset",paired)
    g.save("draws","reading draw A B pooled",draws)
    g.save("score","reading scope slots strata observed expected ratio draw_mean upper_eq ties p",summary)
    print((g.OUT/"score.csv").read_text(),end="")
    print(("refuted","undecided","supported")[sum(calls)])


if __name__=="__main__":
    score(Path(sys.argv[1]),Path(sys.argv[4]))
