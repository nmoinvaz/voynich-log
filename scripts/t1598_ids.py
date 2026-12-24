"""Finding IDs, verdicts and result files by task ID, for the census. Usage: t1598_ids.py ID ..."""
import csv, sys

F = list(csv.DictReader(open("findings.csv")))
T = list(csv.DictReader(open("tasks.csv")))
for i in sys.argv[1:]:
    if i.startswith("script:"):
        print(i, [(r["id"], r["finding_ids"], r["script"][:80]) for r in T if i[7:] in r["script"]])
        continue
    print(i, [(f["id"], f["verdict"], f["result_file"]) for f in F if f["task_id"] == i])
