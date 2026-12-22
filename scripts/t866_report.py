"""Compare fixed decisions and prepare proposed ledger caveats."""
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t866_gate import ROOT, OUT, check, save

RESULTS = ROOT/"results"


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def headline():
    ledger = {r["id"]:r["verdict"] for r in rows(ROOT/"findings.csv")}
    records = []
    def add(key, task, scope, metric, old, new, verdict):
        records.append((key, task, scope, metric, old, new, ledger[key], verdict))
    def md(path):
        return [[x.strip() for x in line.strip("|").split("|")] for line in path.read_text().splitlines()
                if line.startswith("| ")][1:]
    for a,b in zip(md(RESULTS/"t294.md"),md(OUT/"t294.md"), strict=True):
        check(a[0] == b[0], "T294 row key")
        add("F296","T294",a[0],"n exact within_one_edit", " ".join([a[1],a[2],a[4]]),
            " ".join([b[1],b[2],b[4]]),"exploratory")
    for name in ("ZL3b","IT2a"):
        fn = f"t322_{name}-n.md"
        verdict = re.search(r"- Verdict: (\w+)", (OUT/fn).read_text())[1]
        for a,b in zip(md(RESULTS/fn),md(OUT/fn), strict=True):
            check(a[0] == b[0], "T322 row key")
            add("F355","T322",name+" "+a[0],"n same expected ratio"," ".join(a[1:])," ".join(b[1:]),verdict)
    for task, key, fields in [(828,"F916","F R D p"), (831,"F919","tokens S S0 Q"),
                              (843,"F931","rho p_neg rho_restricted"), (848,"F936","tokens types rho p_neg")]:
        src = RESULTS/f"t{task}"
        verdict = rows(OUT/f"t{task}_verdicts.csv")[0]["verdict"]
        check(ledger[key] == rows(src/"verdicts.csv")[0]["verdict"], "original call")
        old, new = rows(src/"scores.csv"), rows(OUT/f"t{task}_scores.csv")
        for a,b in zip(old, new, strict=True):
            label = next(iter(a.values()))
            check(label == next(iter(b.values())), "score keys")
            if task != 828 or label in ("ZL3b","IT2a"):
                add(key,f"T{task}",label,fields,*(" ".join(r[k] for k in fields.split()) for r in (a,b)),verdict)
    for task,key in [(763,"F876"),(807,"F897"),(808,"F896")]:
        data = rows(OUT/f"t{task}.csv")
        for r in data:
            left, right = list(r.values())[2:5], list(r.values())[5:]
            check(left == right, "reassess the changed audit rows")
        add(key,f"T{task}","affected frames","rows equal to archive",len(data),len(data),ledger[key])
    save("comparison","id task scope measures original corrected old_verdict new_verdict",records)
    check(len(records)==22, "headline coverage")
    print("supported" if any(r[-1]!=r[-2] for r in records) else "refuted")


if __name__ == "__main__":
    headline()
    save("caveats","id text",[
        ("F296","T866 splitting both drawing markers leaves the page and quire hits fixed. Random comparison hits change from 45 to 50 exact and 286 to 298 within one edit."),
        ("F355","T866 splitting drawing markers gives 227 instead of 228 stacked ZL matches. Ratios still round to .55 for both groups. IT2a is unchanged."),
        ("F916","T866 splitting drawing markers gives IT2a forward/reverse 23/17 instead of 24/18. D stays 6 and the simulated p becomes .1975."),
        ("F919","T866 splitting drawing markers gives Q .286 in each reading. Both stay below the refutation band."),
        ("F931","T866 reran the registered score with both drawing marks as spaces. ZL and IT2a rho are -.2062 and -.1965 with p .0015 and .0023. The restricted values are -.2377 and -.2479. The call holds. See F951 for the other limitations."),
        ("F936","T866 splitting both drawing marks gives rho -.2477 and -.2345 in ZL A and B, -.2498 and -.2408 in IT2a A and B. All four cells retain the call. See F949."),
        ("F955","T864 uses T859.load, whose parser joins words at drawing markers. The indirect consumer was outside T866 reruns. Its numerical sensitivity remains unknown.")])
