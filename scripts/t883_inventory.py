"""Crosswalk parser expressions, task ownership and deferred consumers."""
from collections import defaultdict
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from t883_gate import OUT, check, save
from t866_inventory import links, old


def read(file):
    with file.open() as src:
        return list(csv.DictReader(src))


# Findings sharing a source file do not necessarily share its affected procedure.
REASONS = {
    "010 038 149 154 157 395 397 400 401 404 405 406 451 499 502 507 547 612 737 745 751 895 915 917 927 945 497 828":
        "Stopped, failed or untestable control. No registered score to reopen.",
    "028 029 033 039 407 416 422 583 642 924":"Chant mapping, key or decoding study outside scope.",
    "046":"T051 defines its five groups by numeric folio ranges.",
    "124 125 126":"The local paragraph regex feeds only T092. Other rows call shared mx or vx.",
    "148":"T153 iterates a frozen map of folios. Adding an unmatched raw key cannot add a folio.",
    "152":"The existing heat map is a separate derived artifact. No manuscript score.",
    "153 155 156":"The local label parser feeds T094 only. Other rows delegate to imported text readers.",
    "164 165 170 171":"Local raw_lines supplies T164 to T167 only. Other rows use imported loaders.",
    "203 204 205 206":"Local parser supplies T205 only. T201 to T204 use other modules.",
    "355":"Stacked P0/P1 lines only. Pb cannot pass either pair selector.",
    "396":"T384b imports its lines. The local page expression in T384c serves a stopped ring test.",
    "398 399":"T383a imports its lines. The T383b header test selects hands 2, 3 and 5, excluding hand 4.",
    "403":"Recipe section S only. The rosettes page has illustration code C.",
    "415":"Herbal heads only. Illustration C is outside the unit.",
    "417":"Deferred under the decoding exclusion after automatic approval review. C could include fRos.",
    "462 463 464 465 466 467":"T414.use restores the imported readers for ZL. Local alternate parsers supply IT and a joined sensitivity. No new quire analysis.",
    "488 491":"Zodiac ring labels only. No Lz on fRos.",
    "494 495 496 498 500 501 503 504 505 508":"T434 own units require P0 or P0/P1. No such locus here.",
    "520 521 522 523 524":"Additional transcriptions. ZL-only keys cannot supply an aligned new reference pair.",
    "544":"External language and corpus sensitivity. No direct manuscript score beyond T001.",
    "631 790 818 822 833 837 890 903 904":"Other reading, aligned lines or transferred gaps. No eligible new paired Pb drawing gap.",
    "730 940":"Document number audit. The pattern identifies references in prose.",
    "741":"RF1b-e numeric Currier leaf lists, outside ZL.",
    "792":"The local parser is a generator adapter. The manuscript step uses imported readers.",
    "834":"The leaf edge definition itself requires a recto or verso.",
    "853":"T762 inventory rerun separately. Its rare-word patches invoke earlier head studies with their own gates.",
    "855":"Numeric coverage check. Panel scores come from other tasks.",
    "868 870":"Local regex handles GC only. ZL is imported.",
    "874":"Plant notes on herbal leaves. No eligible herbal leaf added.",
    "876 882 885 896 897 900 902 910":"Frozen prior audit units, patch strings, or sensitivity inputs. Reframing the target task would change the audit.",
    "879":"A sheet needs four named recto and verso sides.",
    "884 893":"T790 requires at least 40 readable words. The 37-word page also misses T799.",
    "949 951":"The inclusive review readers already admit fRos. Numeric variants deliberately reproduce the disputed filter.",
    "960 962":"T874 and T876 specify numeric P loci in their plans.",
    "966":"T877 is the inclusive recount. Its deliberate exclusion is the comparator.",
}
WHY = {"F"+num:reason for ids,reason in REASONS.items() for num in ids.split()}


def build():
    users,ids = links()
    fixtures = read(OUT/"fixtures.csv")
    candidates = {r["module"] for r in fixtures if r["result"]!="accepts"}
    ledger = {r["id"]:r for r in old.read("findings.csv")}
    tasks = {r["id"]:r for r in old.read("tasks.csv")}
    # Trace shared modules even where the result path names a subtest.
    for k,r in ledger.items():
        for mod in candidates:
            if mod.startswith(r["task_id"].lower()+"_"):
                ids[mod].add(k)
    direct,indirect = defaultdict(set),defaultdict(set)
    graph = []
    summary = []
    for src in sorted(candidates):
        reached,wave = {src},{src}
        while wave:
            wave = {m for w in wave for m in users[w] if not m.startswith("t883_")}-reached
            reached.update(wave)
        for k in ids[src]:
            direct[k].add(src)
        summary.append((src," ".join(sorted(ids[src])),len(reached)-1))
        for mod in sorted(reached-{src}):
            graph.append((src,"import" if mod in users[src] else "transitive",mod," ".join(sorted(ids[mod]))))
            for k in ids[mod]:
                indirect[k].add(mod)
    done = {r["id"] for r in read(OUT/"comparison.csv")}
    rows,unmapped = [],[]
    for k,f in sorted(ledger.items()):
        d = " ".join(sorted(direct[k]))
        i = " ".join(sorted(indirect[k]))
        if k in done:
            status,why = "reported","See comparison.csv and the guard table."
        elif k in WHY:
            status,why = "deferred",WHY[k]
        elif d:
            status,why = "review",""
            unmapped.append((k,d))
        elif i:
            status,why = "indirect","Imports another task's code. No local dropping parser assigned to this score."
        else:
            status,why = "outside","No dropping parser linked by this inventory."
        rows.append((k,f["task_id"],f["verdict"],d,i,status,why))
    save("parsers","module candidate_findings consumers",summary)
    save("imports","parser link consumer candidate_findings",graph)
    save("coverage","id task ledger direct_candidates importer_candidates scope reason",rows)
    print(len(rows),len(candidates),len(graph),"unmapped",unmapped)
    check(not unmapped,"unclassified parser links")


if __name__=="__main__":
    build()
