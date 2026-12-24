"""Findings and task rows that cite a listed script or its task ID. Usage: t1598_search.py [ID ...]"""
import csv, re, sys

SCRIPTS = """scan t066_stream t177_183 t247_huffman t299_nest t300_nest2 t305_seriate t384_memorized t392_cv_language
t432_zodiac_count t439b_paragraph_end_mass t441d_brevity t487_sweep t498_sheet_mutate t534_spelling_change
t563_inner_lift_rerun t571_y_to_q t600_practice_hand t614_practice_perm t702_rho t708_glance t712_quires t716_room
t745_exchange t761_trend t765_len t843_menzerath t938_run""".split()

tasks = list(csv.reader(open("tasks.csv")))
finds = list(csv.reader(open("findings.csv")))
print("TASK COLS", tasks[0]); print("FINDING COLS", finds[0])
want = sys.argv[1:] or SCRIPTS
for s in want:
    m = re.match(r"t(\d+[a-z]?)_?(\d+)?", s)
    ids = []
    if m:
        ids = [f"T{m[1]}"]
        if s == "t177_183": ids = [f"T{n}" for n in range(177, 184)]
    print(f"\n######## {s} {ids}")
    pat = re.compile("|".join([re.escape(s + ".") ] + [rf"\b{i}\b" for i in ids]))
    for r in tasks[1:]:
        if r[0] in ids: print("  TASK", " | ".join(r)[:600])
    for r in finds[1:]:
        line = " | ".join(r)
        if pat.search(line) and re.search(r"rho|spearman|rank", line, re.I):
            print("  FIND", line[:700])
