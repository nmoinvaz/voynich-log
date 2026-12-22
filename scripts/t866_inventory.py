"""Map parser exposure to direct and indirect finding candidates. No scoring."""
import ast
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t442_ivtff as iv
import t763_index as old
from t866_gate import OUT, ROOT, check, save

# Exclusions apply to the input at the indicated call site, before word filters.
OTHER = {
    "t088":"L only", "t093":"L only", "t144":"f103r", "t434_load.vlabels":"labels",
    "t434f":"R/C only", "t456_gates":"v101", "t482":"diagram labels",
    "t527":"ring labels", "t734":"GC", "t779_lead.read_none":"untagged only",
    "t781":"quire 20 stars", "t788":"GC", "t791":"GC", "t801":"IT audit",
    "t802":"IT audit", "t840":"L only",
}


def inputs():
    rows, cuts = [], []
    for name in ("ZL3b","IT2a"):
        path = Path(sys.argv[1])/"voynich_20261028/data"/(name+"-n.txt")
        _, loci = iv.read(path)
        for kind in ("all", "P", "L", "Lz", "Lp", "Lf", "Ls"):
            subset = [r for r in loci if kind == "all" or r["ltype"].startswith(kind)]
            for marker in ("<->","<~>"):
                hits = [r for r in subset if marker in r["raw"]]
                rows.append((name, kind, marker, len(hits), sum(r["raw"].count(marker) for r in hits)))
                if kind == "all" and marker == "<~>":
                    for r in hits:
                        raw = r["raw"]
                        before, after = iv.tokens(raw.replace(marker,""))[0], r["toks"]
                        check(len(before)+1 == len(after), "tilde slot")
                        i = next(i for i in range(len(before)) if before[i] != after[i])
                        check(before[i] == after[i]+after[i+1], "tilde neighbors")
                        cuts.append((name, r["page"], r["num"], r["ltype"], i+1, len(before), len(after)))
    check([(n,p,i) for n,p,i,*_ in cuts] == [("ZL3b","f34r",i) for i in range(4,10)], "tilde keys")
    save("markers","reading kind marker lines marks",rows)
    save("cuts","reading page line kind joined_slot joined_words split_words",cuts)
    return len(cuts)


def links():
    sources = {f.stem:f.read_text() for f in sorted(HERE.rglob("*.py")) if not f.stem.startswith("t866_")}
    users = defaultdict(set)
    for module, text in sources.items():
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Import):
                for a in node.names:
                    users[a.name].add(module)
            if isinstance(node, ast.ImportFrom):
                users[node.module].add(module)
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                other = Path(node.value).stem if node.value.endswith(".py") and len(node.value)<160 else ""
                if other in sources:
                    users[other].add(module)
    tasks = {r["id"]:r for r in old.read("tasks.csv")}
    related = defaultdict(set)
    for r in old.read("findings.csv"):
        t = tasks.get(r["task_id"])
        if t:
            for mod in old.producers(sources, t, r["result_file"]):
                related[mod].add(r["id"])
    for r in old.read("results/t809/scripts.csv"):
        related[r["script"]].update(re.findall(r"F\d+", r["findings"]))
    return users, related


def inventory():
    n = inputs()
    users, ids = links()
    def names(modules):
        return " ".join(sorted(set().union(*(ids[m] for m in modules))))
    tilde, graph = [], []
    with (OUT/"fixtures.csv").open() as f:
        for r in csv.DictReader(f):
            if r["scope"] != "tilde only":
                continue
            mod, part = r["module"], r["path"]
            key = mod+"."+part
            limit = OTHER.get(key, OTHER.get(mod, OTHER.get(mod.split("_")[0])))
            count = 0 if limit else n
            reached, wave = {mod}, {mod}
            while wave:
                wave = set().union(*(users[m] for m in wave))-reached
                reached.update(wave)
            direct = users[mod]-{mod}
            indirect = reached-direct-{mod}
            for level, group in (("direct",direct), ("indirect",indirect)):
                for m in sorted(group):
                    graph.append((mod, level, m, names([m])))
            tilde.append((mod,part,limit or "P0 input",count,2*count,0,names([mod]),
                          names(direct),names(indirect)))
    check(tilde and any(r[0]=="vx" and r[3]==6 and "F" in r[7] for r in tilde), "import links")
    save("tilde","module path input ZL_joins ZL_words_touching IT_joins own_candidates "
         "direct_candidates indirect_candidates",tilde)
    save("imports","source reach consumer finding_candidates",sorted(set(graph)))
    print(len(tilde),Counter(r[3] for r in tilde),len(set(graph)))


if __name__ == "__main__":
    inventory()
