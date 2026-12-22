"""Summarize paired score steps and mark any change to the original decision rule."""
import csv
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from t883_gate import check, ROOT, OUT, save


def rows(file):
    with file.open() as src:
        return list(csv.DictReader(src))


def build():
    ledger = {r["id"]:r for r in rows(ROOT/"findings.csv")}
    results, notes = [], []

    def add(num,step,label,a,b,decision=None,after=None,scope="direct"):
        key = f"F{num:03}"
        f = ledger[key]
        if not decision:
            decision = f["verdict"]
        if not after:
            after = decision
        change = scope=="direct" and decision!=after
        evidence = "t294.md" if step==294 else f"t{step:03}_scores.csv" if step in (828,831,843,848,865) else f"t{step:03}_paired.csv"
        check((OUT/evidence).is_file(),evidence)
        results.append((key,f["task_id"],scope,label,a,b,decision,after,int(change),f["verdict"],evidence))
        if a!=b or change:
            text = f"T883, adding fRos alone ({label}) gives {b} against {a} in the baseline."
            if change:
                text += f" The original rule changes from {decision} to {after}."
            if num==877:
                text += " The stored page-held bar is 43.45. The ledger category remains exploratory."
            if num==950:
                text += " C1 counts rejected paragraphs. The scored T841 and T850 samples are unchanged."
            if num==821:
                text += " The registered sample guard stops. Only a descriptive comparison is available."
            if num==853:
                text += " Inventory only. Earlier head scores were not rerun."
            if num==542:
                text += " Only the manuscript reference was recomputed."
            notes.append((key,text))

    add(1,1,"B lag 1 / lag 2, passing rows","1.243727 / 1.569727, 2 of 540","1.237785 / 1.562228, 2 of 540")
    add(43,43,"B step pairs / shuffled mean","71 / 66","71 / 65")
    add(60,65,"hand 4 words, edge excess, reuse excess","502, .127, 1.4%","539, .130, 2.0%")
    add(67,72,"B uncertain / clear R","2.6","2.5")
    add(84,86,"B gallows at starts / other line starts","87% of 467 / 10% of 2000","87% of 467 / 10% of 2011")
    add(85,86,"B lines and mean final gap","2439, +.17","2449, +.17")
    add(91,88,"label count and off-page recurrence","1013, 60.6%","1162, 60.3%")
    add(127,92,"B paragraph-final vs other m ratio",".41",".40")
    add(128,130,"B non-initial pairs and opening ratio","1379, .66","1381, .66")
    add(129,130,"B m ratios by increasing length bin",".84 / .51 / .69",".86 / .51 / .69")
    add(130,130,"B odd/even line ratio, percentile",".62, 7%",".60, 4%")
    add(131,130,"B odd/even word ratio, percentile","2.55, 100%","2.50, 100%")
    add(166,164,"comma sites and r","2420, .27","2423, .28")
    add(167,164,"disputed sites and r","796, .27","796, .27")
    add(168,164,"hand / section p",".006 / .002",".006 / .002")
    add(169,164,"hand 4 ligature share, position p","1.20%, .014","1.11%, .016")
    add(207,205,"fixed B lag 1 / lag 2, passing rows","1.24 / 1.54, 2 of 540","1.25 / 1.57, 2 of 540")
    check("| page -> next page | 226 | 6 | 2.7% | 26 |" in (OUT/"t294.md").read_text(),"T294")
    add(296,294,"page hits exact / one edit, quire hits","5 / 25 of 225, 0","6 / 26 of 226, 0")
    add(337,328,"gap pairs and junction z","732, 1.3074","732, 1.3074")
    add(360,338,"B excess and p","-1.13, .9400","-1.09, .9328")
    add(361,338,"any flag ratio and p",".93, .9162",".92, .9214")
    add(414,386,"triples, copy-run K","2600, -.005789","2603, -.005763")
    add(441,413,"ZL events and upper p","695, .8064","700, .8743")
    add(506,434,"B H and interval","+.022 [.005,.037]","+.022 [.006,.037]")
    add(542,456,"32747-token reference MI / singleton share",".18615 / .676840",".185852 / .676444",scope="reference")
    add(691,621,"rare final z / ch z","2.68 / 4.56","2.60 / 4.64")
    add(717,638,"ZL difference, p",".075, .0788",".075, .0788")
    add(750,672,"mirror lower percentiles","-.005278 / -.002124 / -.000187","-.005479 / -.002055 / -.000181")
    a = rows(OUT/"t726_paired.csv")
    check("gate 643 stop" in a[0]["expanded"],"T726 identity check")
    add(821,726,"labels, hits / pairs and O/E","39 / 643, 1.229","45 / 759, 1.213","labels carry it","guard stop","descriptive")
    a = rows(OUT/"t754_paired.csv")
    check(a[-1]["original"]==a[-1]["expanded"]=="mixed","T754 decision")
    add(850,754,"ZL joined minus read MI z / same z","-14.157 / +2.540","-19.962 / +2.771","mixed")
    add(852,760,"B pairs and O/E","393, 1.044","396, 1.040","independent")
    add(853,762,"written ZL head lines / words","712 / 6740","716 / 6753","inventory only",scope="inventory")
    add(871,779,"labels, D","61, .027432","64, .027330","lexical")
    t = rows(OUT/"t784_paired.csv")[0]
    check(t["original"].endswith("43.45 page scale") and t["expanded"].endswith("43.45 untestable"),"T784")
    add(877,784,"ZL equal / adjacent pairs","43 / 251","44 / 254","page scale","untestable")
    for num,step,key,fields in [(916,828,"ZL3b","D p"),(919,831,"ZL3b","tokens Q"),
                                (931,843,"ZL3b","n rho"),(936,848,"ZL3b-B","tokens rho"),
                                (959,865,"ZL3b-B","tokens pairs delta")]:
        def get(file):
            d = next(row for row in rows(file) if next(iter(row.values()))==key)
            return " / ".join(f"{float(d[k]):.5f}" if k=="p" else d[k] for k in fields.split())
        old = get(ROOT/f"results/t{step}/scores.csv")
        new = get(OUT/f"t{step}_scores.csv")
        v = ledger[f"F{num}"]["verdict"]
        report = OUT/f"t{step}_verdicts.csv" if step!=865 else OUT/"t865_scores.csv"
        check(v in report.read_text(),(step,v))
        add(num,step,key+" "+fields.replace(" "," / "),old,new)
    a = rows(OUT/"t856_paired.csv")[0]
    check("452 0 258 pass" in a["original"] and "456 0 258" in a["expanded"],"T856 C1")
    add(950,856,"C1 short / scored paragraphs","452 / 258","456 / 258","supported","refuted")
    save("comparison","id task scope measure original expanded old_call new_call changed ledger evidence",sorted(results))
    save("caveats","id text",sorted(notes))
    print(len(results),len(notes),[r[0] for r in results if r[8]])


if __name__=="__main__":
    build()
