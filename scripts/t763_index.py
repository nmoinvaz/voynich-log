"""Static inventory of paragraph-reader paths. Never import the scanned modules."""
import ast
from collections import defaultdict
import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/t763"
DIRECT = "t328_gap_junction"
# Rule copies in the frozen tree. Separate label-only filters from running text.
ROOTS = """
t328_gap_junction.lines vx.lines t086_087_line_shape.rows t127_129_092.para_lines
t130_133.zl_lines t144_b_piano.page_lines t201_205.zl_fixed_by_language
t294_catchwords.loci t322_stacked_margin.lines t385_ax_minims.lines
t385_common.paragraphs t409_label_closers.words t414_load.lines_any
t414_load.vx_lines_any t434_load.vlines t456_replicate.loci
t476_key_order.read_zl t638_marks.parse t640_line_copy.lire_ivtff
t651_openings.keyed t656_vocab.ivtff t732_transfer.zl_records
chant_match.voynich_lines nulls_hapax_confirm.lines_from repeat_screen.voynich_by_language
sonify.lines_of
""".split()


def read(name):
    with (ROOT / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def save(name, columns, rows):
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = dotted(node.value)
        return prefix+"."+node.attr if prefix else ""


def index(sources, seeds):
    aliases, edges, imports, literals = defaultdict(dict), defaultdict(set), set(), defaultdict(list)
    for module, text in sources.items():
        tree = ast.parse(text, filename=module)
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                for a in n.names:
                    if n.module == DIRECT:
                        imports.add(module)
                    if n.module in sources:
                        aliases[module][a.asname or a.name] = n.module+"."+a.name
            if isinstance(n, ast.Import):
                for a in n.names:
                    if a.name == DIRECT:
                        imports.add(module)
                    if a.name in sources:
                        aliases[module][a.asname or a.name] = a.name
            if isinstance(n, ast.Constant) and n.value == "[a-z]+":
                literals[module].append(n.lineno)
        for part in tree.body:
            if isinstance(part, ast.Assign):
                for left in part.targets:
                    pairs = [(left, part.value)]
                    if isinstance(left, ast.Tuple) and isinstance(part.value, ast.Tuple):
                        pairs = zip(left.elts, part.value.elts)
                    for dest, obj in pairs:
                        if isinstance(dest, ast.Name) and dotted(obj) and dest.id != dotted(obj):
                            aliases[module][dest.id] = module+"."+dotted(obj)
            symbol = part.name if isinstance(part, (ast.ClassDef, ast.FunctionDef)) else "__run__"
            for obj in ast.walk(part):
                if isinstance(obj, ast.Call):
                    ref = dotted(obj.func)
                    if ref:
                        edges[module+"."+symbol].add((ref, obj.lineno))
    reached = {s: {s} for s in seeds}
    links = defaultdict(set)
    for src, calls in edges.items():
        mod = src.split(".")[0]
        for ref, lineno in calls:
            parts = ref.split(".")
            target = mod
            seen = set()
            while parts and (target, parts[0]) not in seen:
                seen.add((target, parts[0]))
                name = parts.pop(0)
                via = aliases[target].get(name)
                if not via:
                    target += "."+name
                    break
                target, *extra = via.split(".")
                parts = extra+parts
            links[src].add((target, lineno))
    changed = True
    while changed:
        changed = False
        for src, calls in links.items():
            for target, _ in calls:
                if target in reached and not reached[target] <= reached.get(src, set()):
                    reached.setdefault(src, set()).update(reached[target])
                    changed = True
    by_script = defaultdict(set)
    traces = defaultdict(set)
    for sym, paths in reached.items():
        name = sym.split(".")[0]
        by_script[name].update(paths)
        for target, number in links[sym]:
            if target in reached and not target.startswith(name+"."):
                traces[name].add(f"{number} {target}")
    return by_script, imports, literals, traces


def producers(sources, task, result):
    script = task["script"]
    number = task["id"].lower()
    explicit = re.findall(r"[\w*?]+\.py", script)
    candidates = set()
    for pattern in explicit:
        expr = re.escape(pattern[:-3]).replace(r"\*", ".*").replace(r"\?", ".")
        candidates.update(name for name in sources if re.fullmatch(expr, name))
    candidates.update(name for name in sources if re.match(number+r"(?!\d)", name))
    folders = re.findall(r"(?:^|/)t(\d{3})(?:/|[a-z]*/)", result.lower())
    for folder in set(folders):
        if number != "t"+folder:
            candidates.update(name for name in sources if re.match("t"+folder+r"(?!\d)", name))
    tags = re.findall(number+r"[a-z](?:\d+)?", result.lower())
    if tags:
        relevant = {name for name in candidates if any(name.startswith(tag.rstrip("0123456789")) for tag in tags)}
        if relevant:
            candidates = relevant
    return candidates


def collect():
    sources = {p.stem: p.read_text() for p in sorted((ROOT/"scripts").rglob("*.py"))
               if not p.name.startswith("t763_")}
    by_script, imports, literals, traces = index(sources, ROOTS)
    tasks = {t["id"]: t for t in read("tasks.csv")}
    findings = read("findings.csv")
    codes = set(by_script) | imports
    linked = {}
    for f in findings:
        names = producers(sources, tasks.get(f["task_id"], {"script": "", "id": "missing"}), f["result_file"])
        hits = names & codes
        if hits:
            linked[f["id"]] = hits
    # The panel dispatches script filenames through runpy rather than importing them.
    jobs = {s[:-3] for s in re.findall(r'"(t\w+\.py)"', sources["t646_run"])}
    for module in ("t646_run", "t734_rows"):
        targets = {name for name in jobs if name in by_script}
        traces[module].update("dispatch "+name for name in targets)
        by_script[module].update(*(by_script[name] for name in targets))
    linked.setdefault("F833", set()).add("t734_rows")
    return sources, by_script, imports, literals, traces, findings, linked


if __name__ == "__main__":
    sources, by_script, imports, literals, traces, findings, linked = collect()
    print(len(sources), len(by_script), len(imports), len(literals), len(linked))
    for f in findings:
        if f["id"] in linked:
            print(f["id"][1:], f["task_id"][1:], f["finding"][:53])
