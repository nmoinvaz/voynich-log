"""T792: which findings were logged before vx.lines and zl_lines began keeping brace letters (T155)?
Static call graph of scripts/*.py from the two changed readers, the pre-fix findings they produced, and
shifted-unit counts between the two brace readings in ZL3b and IT2a. Reruns no finding.
Usage: t792_audit.py REPO OUTDIR"""
import ast, csv, collections, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.argv = [sys.argv[0], str(REPO), "", "", ""]
sys.path.insert(0, str(HERE))
OUT.mkdir(parents=True, exist_ok=True)
SEEDS = {("vx", "lines"), ("t130_133", "zl_lines")}


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


# 1. call graph
mods = {p.stem: p for p in HERE.glob("*.py")}
defs, edges, imports_of = {}, collections.defaultdict(set), collections.defaultdict(set)


def refs(node, alias, froms, local):
    for n in ast.walk(node):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias:
            yield alias[n.value.id], n.attr
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
            if n.id in froms:
                yield froms[n.id]
            elif n.id in local:
                yield None, n.id


for name, path in mods.items():
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        continue
    alias, froms = {}, {}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name in mods: alias[a.asname or a.name] = a.name
        elif isinstance(n, ast.ImportFrom) and n.module in mods:
            for a in n.names: froms[a.asname or a.name] = (n.module, a.name)
    local = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    defs[name] = local
    imports_of[name] = set(alias.values()) | {m for m, _ in froms.values()}
    main, script = [], []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for m, f in refs(n, alias, froms, local):
                edges[(name, n.name)].add((m or name, f))
        elif isinstance(n, ast.If) and "__name__" in ast.dump(n.test):
            script.append(n)
        else:
            main.append(n)
    for key, body in (((name, "<main>"), main), ((name, "<script>"), script)):
        for n in body:
            for m, f in refs(n, alias, froms, local):
                edges[key].add((m or name, f))
    for imp in imports_of[name]:
        edges[(name, "<main>")].add((imp, "<main>"))
    edges[(name, "<script>")].add((name, "<main>"))

# resolve a (module, attr) to a node: functions or classes' attributes not tracked
def reach(start):
    """Shortest path from start to a seed, or None."""
    seen, queue = {start: None}, collections.deque([start])
    while queue:
        cur = queue.popleft()
        if cur in SEEDS:
            path = []
            while cur is not None: path.append(cur); cur = seen[cur]
            return path[::-1]
        for nxt in edges.get(cur, ()):
            if nxt not in seen:
                seen[nxt] = cur; queue.append(nxt)
    return None


rows = []
for name in sorted(mods):
    p = reach((name, "<script>")) or reach((name, "<main>"))
    if p:
        hops = [f"{m}.{f}" for m, f in p]
        mode = "direct" if len(p) <= 2 else "wrapper"
        rows.append([name + ".py", mode, p[-1][0] + "." + p[-1][1], " > ".join(hops)])
write("scripts.csv", ["script", "reach", "seed", "path"], rows)
tainted = {r[0][:-3] for r in rows}
print("scripts reaching a changed reader:", len(rows), collections.Counter(r[1] for r in rows))

# 2. pre-fix findings
tasks = {r["id"]: r for r in csv.DictReader(open(ROOT / "tasks.csv"))}
audit = {r["id"]: r for r in csv.DictReader(open(ROOT / "results/t763/finding_audit.csv"))}
fnd = list(csv.DictReader(open(ROOT / "findings.csv")))
fix_index = [r["id"] for r in fnd].index("F152")
out, tier_n = [], collections.Counter()
for i, r in enumerate(fnd):
    if i >= fix_index: break
    tsk = tasks.get(r["task_id"], {})
    task_scripts = {s[:-3] for s in tsk.get("script", "").split() if s.endswith(".py")}
    cand = set(audit.get(r["id"], {}).get("script_candidates", "").split())
    stem = Path(r["result_file"].split(",")[0].strip()).stem
    named = {s for s in task_scripts | cand if s in mods}
    direct = {s for s in named if stem and (stem == s or stem.startswith(s) or s.startswith(stem))}
    for s in list(named):
        if s in mods and stem and stem in mods[s].read_text(encoding="utf-8", errors="ignore"):
            direct.add(s)
    hit_direct, hit_any = sorted(direct & tainted), sorted(named & tainted)
    tier = "A" if hit_direct else "B" if hit_any else "-"
    tier_n[tier] += 1
    out.append([r["id"], r["task_id"], r["verdict"], r["result_file"], " ".join(sorted(task_scripts)), " ".join(sorted(cand)),
                tier, " ".join(hit_direct or hit_any)])
write("prefix_findings.csv", ["id", "task", "verdict", "result_file", "task_scripts", "audit_candidates", "tier", "reaching_scripts"], out)
print("pre-fix findings:", len(out), dict(tier_n))

# 3. shifted units between the two brace readings
import t763_units as U  # noqa: E402
import t328_gap_junction as legacy  # noqa: E402

tokens = lambda w: (w[0], w[1])
U.selected = lambda line, rare: (((j, w), w, gap) for j, w, gap in _orig(line, rare))
_orig = None


def orig_selected(line, rare):
    gap = None
    for j, w, marker in line.words:
        if marker is not None: gap = marker
        if rare or "@" not in w:
            yield j, w, gap; gap = None


_orig = orig_selected
profile, words = {}, {}
for lang_file in ("ZL3b", "IT2a"):
    raw = (REPO / f"voynich_20261028/data/{lang_file}-n.txt").read_text().splitlines()
    keep, drop = U.parse(raw, True), U.parse(raw, False)
    assert [r.key for r in keep] == [r.key for r in drop]
    for k, d in zip(keep, drop): d.marked = k.marked
    if lang_file == "ZL3b":
        old = re.compile(r"<[^>]*>|\{[^}]*\}")
        # reader check: the keep reading is the repo's own plain loader
        assert legacy.lines(REPO / "voynich_20261028/data/ZL3b-n.txt") == U.standard(keep, False), "keep reading"
    tok_union = tok_diff = tok_add = tok_lost = line_diff = 0
    types = set(); types_k = set()
    for k, d in zip(keep, drop):
        kw = {j: w for j, w, _ in k.words if "@" not in w}; dw = {j: w for j, w, _ in d.words if "@" not in w}
        union = set(kw) | set(dw)
        tok_union += len(union)
        diff = [j for j in union if kw.get(j) != dw.get(j)]
        tok_diff += sum(1 for j in diff if j in kw and j in dw); tok_add += sum(1 for j in diff if j in kw and j not in dw)
        tok_lost += sum(1 for j in diff if j not in kw and j in dw); line_diff += bool(diff)
        types |= set(kw.values()); types_k |= set(dw.values())
    words[lang_file] = (len(keep), line_diff, tok_union, tok_diff, tok_add, tok_lost, len(types), len(types - types_k))
    order = [m[1] for s in raw if (m := re.match(r"<(f\d+[rv]\d?)>", s))]
    hands = {r.key[0]: r.hand for r in keep}
    tagged = {r.key[0] for r in keep}
    untag = [r for r in U.parse(raw, True, True) if r.key[0] not in tagged]
    a = U.positions(drop, False, order, hands, untag); b = U.positions(keep, False, order, hands, untag)
    for scope in ("All", "A", "B"):
        pages = {r.key[0] for r in keep if scope in ("All", r.lang)}
        if scope == "All": pages.update(order)
        for kind in sorted(set(a) | set(b)):
            profile[lang_file, scope, kind] = U.compare(a[kind], b[kind], pages)
write("words.csv", ["transcription", "lines", "lines_with_difference", "token_union", "spelled_differently", "only_with_letters",
                    "only_without_letters", "word_types_kept", "word_types_new_with_letters"],
      [[k, *v] for k, v in words.items()])
write("units.csv", ["transcription", "scope", "unit", "union", "shifted", "added", "lost", "share_pct", "over_2"],
      [[t, s, k, v[0], v[1], v[2], v[3], f"{100 * sum(v[1:]) / v[0]:.2f}" if v[0] else "", int(v[0] > 0 and U.flag(v))]
       for (t, s, k), v in sorted(profile.items())])
print({k: v for k, v in words.items()})
