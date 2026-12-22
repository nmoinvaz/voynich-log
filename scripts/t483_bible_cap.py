"""T483: which findings come from a task whose script can call the Bible loader that stops at 60,000 words.

Follows calls in the source, without running anything, from each script's top level to slot_types.bible (vx.bible wraps it).
A chain shows the script can reach the loader. It does not show how many of the 60,000 words the script then uses.
Usage: t483_bible_cap.py LEDGER_DIR CORRECTIONS.csv OUT.csv"""
import ast, collections, csv, fnmatch, re, sys
from pathlib import Path

SC = Path(__file__).resolve().parent
mods={p.stem:p for p in SC.glob('*.py')}
info={}
class V(ast.NodeVisitor):
    def __init__(s,m): s.m=m; s.alias={}; s.names={}; s.defs={}; s.assign=[]; s.cur='<main>'; s.calls={'<main>':[]}
    def visit_Import(s,n):
        for a in n.names:
            if a.name in mods: s.alias[a.asname or a.name]=a.name
    def visit_ImportFrom(s,n):
        if n.module in mods:
            for a in n.names: s.names[a.asname or a.name]=(n.module,a.name)
    def visit_Assign(s,n):
        if s.cur=='<main>':
            T=n.targets[0]; tg=T.elts if isinstance(T,ast.Tuple) else [T]
            vs=n.value.elts if isinstance(n.value,ast.Tuple) and isinstance(T,ast.Tuple) else [n.value]
            if len(tg)==len(vs):
                for a,b in zip(tg,vs):
                    parts=[];x=b
                    while isinstance(x,ast.Attribute): parts.append(x.attr);x=x.value
                    if isinstance(a,ast.Name) and isinstance(x,ast.Name): s.assign.append((a.id,[x.id]+parts[::-1]))
        s.generic_visit(n)
    def visit_FunctionDef(s,n):
        old=s.cur
        if old=='<main>': s.cur=n.name; s.calls.setdefault(n.name,[])
        for x in ast.iter_child_nodes(n): s.visit(x)
        s.cur=old
    def visit_ClassDef(s,n):
        old=s.cur
        if old=='<main>': s.cur=n.name; s.calls.setdefault(n.name,[])
        for x in ast.iter_child_nodes(n): s.visit(x)
        s.cur=old
    def visit_Name(s,n):
        if isinstance(n.ctx,ast.Load): s.calls[s.cur].append(('N',n.id,n.lineno))
    def visit_Attribute(s,n):
        # module alias chains such as Q.vx.bible
        parts=[];x=n
        while isinstance(x,ast.Attribute): parts.append(x.attr);x=x.value
        if isinstance(x,ast.Name): parts.append(x.id); s.calls[s.cur].append(('A',tuple(reversed(parts)),n.lineno))
        s.generic_visit(n)
for m,p in mods.items():
    try: t=ast.parse(p.read_text())
    except Exception as e: print('PARSE',m,e); continue
    v=V(m); v.visit(t); info[m]=v
def modof(m,parts):
    cur=m
    for q in parts:
        a=info.get(cur)
        if a and q in a.alias: cur=a.alias[q]
        else: return None
    return cur
for _ in range(6):
    for m,v in info.items():
        for name,parts in v.assign:
            if name not in v.alias:
                r=modof(m,parts)
                if r: v.alias[name]=r
                elif len(parts)==1 and parts[0] in v.calls and parts[0]!=name and parts[0]!='<main>': v.names.setdefault(name,(m,parts[0]))
                elif len(parts)>1:
                    r=modof(m,parts[:-1])
                    if r and info[r].calls.get(parts[-1]) is not None: v.names.setdefault(name,(r,parts[-1]))
def resolve(m,ref):
    v=info[m]
    if ref[0]=='N':
        if ref[1] in v.names: return norm(*v.names[ref[1]])
        if ref[1] in v.calls: return (m,ref[1])
        return None
    parts=list(ref[1]); cur=m
    # follow module aliases
    i=0
    while i<len(parts)-1:
        a=info.get(cur)
        if a and parts[i] in a.alias: cur=a.alias[parts[i]]; i+=1
        elif a and parts[i] in a.names and a.names[parts[i]][1] in mods: cur=a.names[parts[i]][1]; i+=1
        else: break
    if i==0: return None
    return norm(cur,parts[i])
def norm(m,f):
    v=info.get(m)
    if not v: return None
    if f in v.calls: return (m,f)
    if f in v.names: return norm(*v.names[f])
    return (m,f)
TARGET=('slot_types','bible')
memo={}
def edges(node):
    m,f=node; v=info.get(m); out=[]
    if not v or f not in v.calls: return out
    for r in v.calls[f]:
        t=resolve(m,r)
        if t and t!=node: out.append((t,r[2]))
    return out
def reach(m,start='<main>'):
    st=[((m,start),[])]; seen=set(); paths=[]
    while st:
        n,path=st.pop()
        if n in seen: continue
        seen.add(n)
        for t,ln in edges(n):
            if t==TARGET: paths.append(path+[f'{n[0]}.{n[1]}:{ln}'])
            else: st.append((t,path+[f'{n[0]}.{n[1]}:{ln}']))
    return paths


LEDGER, FIX, OUT = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
read = lambda p: list(csv.DictReader(open(p, newline="", encoding="utf-8")))
T = {r["id"]: r for r in read(LEDGER / "tasks.csv")}; fixed = {r["id"] for r in read(FIX) if "slot_types.py" in r["evidence"]}
REASON = {"F044": "caveat already names the 60,000-word cap", "F108": "says only that the Bible files have no punctuation", "F220": "says the model and the plaintext come from different parts",
          "F599": "the Bible side is t454's loader, which has no cap; this one only sets letter frequencies", "F653": "openings come from the whole Bible, read separately",
          "F666": "says Genesis", "F686": "reads the whole Bible itself"}
REASON.update({f: "says the first 56,000 letters of Genesis" for f in ("F558", "F567", "F572", "F575")})
reached = {m: reach(m) for m in mods if m != "slot_types"}; rows = []; count = collections.Counter()
for r in read(LEDGER / "findings.csv"):
    t = T[r["task_id"]]; n = t["id"][1:].lower(); own = set()
    for p in re.findall(r"([A-Za-z0-9_*]+)\.py", t["script"]): own |= set(fnmatch.filter(mods, p.replace("tNNN", "t" + n)))
    if not own: own = {m for m in mods if re.match(rf"t{n}[a-z]?_", m)}
    hit = sorted(m for m in own if reached.get(m))
    if not hit: continue
    txt = " ".join(r[k] for k in ("finding", "key_numbers", "controls", "caveats"))
    names = "Bible" if re.search(r"Bible|Genesis", txt) else "a language" if re.search(r"Latin|Italian|German|Finnish|Vietnamese|languages", txt) else "neither"
    act = "note added" if r["id"] in fixed else REASON.get(r["id"], "CHECK") if names == "Bible" else "none; the finding does not say Bible"
    rows.append(dict(finding=r["id"], task=t["id"], verdict=r["verdict"], script=hit[0] + ".py", chain=" > ".join(min(reached[hit[0]], key=len)) + " > slot_types.bible", names=names, action=act)); count[names, act] += 1
with open(OUT, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print("| Finding names | Action | Findings |\n|---|---|---:|"); [print(f"| {a} | {b} | {n} |") for (a, b), n in sorted(count.items())]; print(f"| All | | {len(rows)} |")
print("noted but not reached:", sorted(fixed - {r["finding"] for r in rows}))
