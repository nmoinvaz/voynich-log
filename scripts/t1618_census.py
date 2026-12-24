"""T1618 step 1: which scripts use anomaly_map's scores, and which findings they back.
Usage: t1618_census.py REPO OUTDIR"""
import ast, csv, re, sys
from pathlib import Path

repo, out = Path(sys.argv[1]), Path(sys.argv[2])
SCORE_NAMES = {"odd", "pos", "pmi", "build", "ratio"}

# readers of anomaly_map.py's JSON output, reviewed by hand
READERS = {
    "t153_odd.py": ("per-word odd (t[5])", "yes"),
    "t170_176.py": ("page repobs, repexp, n, sec, hand (T175 only)", "no"),
    "t184_192.py": ("per-word odd (t[5]) in t190", "yes"),
    "t193_200.py": ("per-word odd (t[5]) in t195", "yes"),
    "t1400_recount.py": ("per-word odd (t[5]), artifact/data.json", "yes"),
    "t1400_reviewed.py": ("per-word odd through t190 and t195, artifact/data.json", "yes"),
    "t1402_wrap.py": ("per-word odd through results/t153.md only; reruns no Voynich row", "no"),
    "t1432_checks.py": ("page repobs, repexp, n, artifact/data.json", "no"),
}
DECIDING = [
    ("F148", "T153", "t153_odd.py", "flag shares, odd vs other: any flag 58.5/44.0%; IT differs 13.4/4.7%; alternatives 7.2/1.4%; ligature dropped 5.5/0.8%",
     "no numeric bar; the finding holds while odd words carry these flags more often than other words", "supported"),
    ("F149", "T153", "t153_odd.py", "Dioscorides chapter-first p .11 (no Voynich score); exploratory Voynich herbal odd 11.9 vs 5.0%, p .028",
     "control p < .01, else abstain; then Voynich clean title words p < .01", "control-failed"),
    ("F152", "T155", "t153_odd.py", "any flag 60.2% (from 58.5%); ligature 7.3% odd vs 0.5%; T153 conclusions unchanged",
     "no numeric bar", "made"),
    ("F192", "T190", "t184_192.py", "first-line odd share 6.6% vs 4.8% random line, p .002", "p < .01", "supported"),
    ("F197", "T195", "t193_200.py", "first-line odd share without p, f words 5.1% vs 4.3%, p .004", "p < .01 beyond p/f; p >= .05 just p/f", "supported"),
    ("F1491", "T1400", "t1400_recount.py; t1400_reviewed.py", "9 values of F192 and F197", "every deciding value matches and both calls follow", "supported"),
    ("F1544", "T1402", "t1402_wrap.py (reads results/t153.md)", "F149 without footnotes: control p 1.1e-15; Voynich herbal 12.1 vs 5.0%, p .025",
     "F149 reads refuted if Voynich p >= .01; T1402 supported if at least one call changes", "supported (F149 without footnotes: refuted)"),
]

def uses(tree):
    names, aliases = set(), set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module == "anomaly_map":
            names |= {a.name for a in n.names}
        if isinstance(n, ast.Import):
            aliases |= {a.asname or a.name for a in n.names if a.name == "anomaly_map"}
    for n in ast.walk(tree):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in aliases:
            names.add(n.attr)
    return names, bool(aliases)

rows = lambda name: list(csv.DictReader(open(repo / name, encoding="utf-8", newline="")))
tasks, findings = rows("tasks.csv"), rows("findings.csv")

def backs(script):
    stem = script[:-3]
    own = {t["id"] for t in tasks if re.search(rf"\b{re.escape(stem)}(\.py)?\b", t["script"])}
    m = re.match(r"t(\d+)", stem)
    if m and not re.match(r"t\d+_\d", stem): own |= {t["id"] for t in tasks if int(t["id"][1:]) == int(m[1])}
    hits = [f for f in findings if f["task_id"] in own or re.search(rf"results/{re.escape(stem)}[./_]", f["result_file"])]
    return " ".join(sorted({f["task_id"] for f in hits} | own, key=lambda x: int(x[1:]))), " ".join(f["id"] for f in hits)

census = []
for path in sorted((repo / "scripts").rglob("*.py")):
    if path.name == "anomaly_map.py" or path.name.startswith("t1618_"): continue
    text = path.read_text(encoding="utf-8", errors="replace")
    reader = path.name in READERS and path.parent.name == "scripts"
    if "anomaly_map" not in text and not reader: continue
    names, imported = uses(ast.parse(text))
    if not (names or imported or reader): continue
    how, scores = READERS.get(path.name, ("", "no"))
    if names & SCORE_NAMES: scores = "yes"
    ids, fids = backs(path.name)
    census.append([str(path.relative_to(repo)), " ".join(sorted(names)) or "-", how or "-", scores, ids, fids])
census.append(["artifact/index.html", "-", "every field of data.json", "yes", "-", "-"])

out.mkdir(parents=True, exist_ok=True)
def write(name, head, body):
    with open(out / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(body)
write("census.csv", ["script", "names_imported", "reads_from_output", "uses_scores", "tasks", "findings"], census)
have = {f["id"]: f for f in findings}
for d in DECIDING: assert have[d[0]]["task_id"] == d[1], d
write("census_findings.csv", ["finding", "task", "script", "deciding_values_as_logged", "bar", "call_as_logged"], DECIDING)
print(len(census), "rows;", sum(r[1] != "-" for r in census), "import anomaly_map;",
      sum(r[3] == "yes" for r in census), "use the scores")
print("names imported:", sorted({n for r in census for n in r[1].split() if n != "-"}))
for r in census:
    if r[3] == "yes": print("  uses:", r[0], r[5])
