"""T1575: the row table and T811's tallies from the frozen scorer's JSON files.
Usage: t1575_table.py FG_SCORES GC_SCORES OUTDIR"""
import json, sys
from collections import Counter
from pathlib import Path

ROWS = ("1a 1b 1c 1d 1e 1f 1g 1h 1i 2a 2b 3a 3b 4a 4b 4c 4d 4e 4f 5a 6a 6b 7a 7b 7c 8a 8b 8c "
        "9a 9b 9c 9d 9e 10a 10b 10c 11a 11b 11c 11d 11e 11f L1 L5").split()
TESTABLE = ("replicates", "weaker", "contradicts")


def kind(call): return call.split(",")[0]


def tally(calls):
    c = Counter(map(kind, calls.values())); n = sum(c[k] for k in TESTABLE); share = c["replicates"] / n
    return dict(testable=n, replicates=c["replicates"], weaker=c["weaker"], contradicts=c["contradicts"],
                not_testable=c["not testable"], not_run=c["not run"], share=share,
                call="replicated" if share >= .8 and not c["contradicts"] else "not replicated")


def summary(gc, fg):
    both = [k for k in ROWS if kind(gc[k]) == kind(fg[k]) == "replicates"]
    return dict(GC2a=tally(gc), FG2a=tally(fg), both=len(both),
                neither=[k for k in ROWS if "replicates" not in (kind(gc[k]), kind(fg[k]))],
                weaker=[k for k in ROWS if kind(fg[k]) == "weaker"],
                fg_only=[k for k in ROWS if kind(fg[k]) == "replicates" and kind(gc[k]) != "replicates"],
                newly_testable=[k for k in ROWS if kind(gc[k]) == "not testable" and kind(fg[k]) in TESTABLE])


def main():
    fg_path, gc_path, outdir = sys.argv[1:4]
    fg, gc = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (fg_path, gc_path))
    rows = {k: dict(zl=fg[k]["ZL"].get("value", "-"), gc=gc[k]["GC"].get("value", "-"), fg=fg[k]["GC"].get("value", "-"),
                    gc_call=gc[k]["GC"]["call"], fg_call=fg[k]["GC"]["call"]) for k in ROWS}
    s = summary({k: v["gc_call"] for k, v in rows.items()}, {k: v["fg_call"] for k, v in rows.items()})
    out = Path(outdir)
    (out / "table.json").write_text(json.dumps(dict(rows=rows, summary=s), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    L = ["| Row | ZL value | GC2a value | FG2a value | GC2a call | FG2a call |", "|---|---|---|---|---|---|"]
    L += [f"| {k} | {v['zl']} | {v['gc']} | {v['fg']} | {v['gc_call']} | {v['fg_call']} |" for k, v in rows.items()]
    L += ["", "| Reading | Testable | Replicates | Weaker | Contradicts | Not testable | Not run | Share | Call |", "|---|" + "---:|" * 7 + "---|"]
    L += [f"| {n} | {t['testable']} | {t['replicates']} | {t['weaker']} | {t['contradicts']} | {t['not_testable']} | {t['not_run']} | {t['share']:.0%} | {t['call']} |"
          for n, t in (("GC2a", s["GC2a"]), ("FG2a", s["FG2a"]))]
    L += ["", f"Replicate in both: {s['both']}. In neither: {', '.join(s['neither'])}. FG2a weaker: {', '.join(s['weaker'])}.",
          f"Replicate in FG2a and not GC2a: {', '.join(s['fg_only'])}. Testable in FG2a only: {', '.join(s['newly_testable'])}."]
    (out / "table.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[-6:]))


if __name__ == "__main__":
    main()
