"""Recount Lz glyph totals while keeping rings and controls fixed."""
import random
import inspect
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t904_core as base
from t904_core import g, BASE, require, edges, audit, units, R
import t432_zodiac_count as m


def rings(path):
    source = inspect.getsource(m.rings)
    old = 'g = G.findall(re.sub(r"[^a-z]", "", t))'
    require(source.count(old) == 1, "ring hook")
    source = source.replace(old,'g = restore(t)')
    ids = g.count()
    def restore(t):
        # Retain the source's removal of separators before compound parsing.
        parts = [g.encode(w,ids) if "?" in w and g.re.fullmatch("[a-z?]+",w) else w.replace("?","")
                 for w in g.re.split(r"[.,]", t)]
        return units("".join(parts))
    ns = dict(vars(m),restore=restore)
    exec(source,ns)
    return ns["rings"](path)


def evaluate(restore):
    rng = random.Random(m.SEED)
    native = {v:m.rings(BASE/path) for v,path in m.FILES.items()}
    data = {v:rings(BASE/path) for v,path in m.FILES.items()} if restore else native
    # Each control takes one uniform per label and draws 2,000 ring permutations.
    for _ in range(m.NCTL):
        for p,labels in native["ZL"]:
            for _ in labels:
                rng.random()
        for _ in range(2000):
            for p,labels in native["ZL"]:
                rng.sample(labels,len(labels))
    ref = (R/"t432/t432.md").read_text()
    outcomes, stats = {}, {}
    for name, groups in data.items():
        stats[name] = []
        for k, measure in m.COUNTS.items():
            a,s,p = m.test(groups,measure,rng)
            text = f"| {name} | {k} | {a:.3f} | {s:+.3f} | {p:.4f} |"
            require(restore or text in ref,text)
            outcomes[name,k] = a,p
            stats[name].append(f"{k} {a:.3f} p={p:.4f}")
    positive = any(all(outcomes[n,k][0] >= .3 and outcomes[n,k][1] < .05/3 for n in m.FILES)
                   for k in m.COUNTS)
    verdict = "supported" if positive else "refuted" if all(p>.2 for a,p in outcomes.values()) else "undecided"
    return [(name,edges(w for _,row in groups for w in row)," / ".join(stats[name]),verdict)
            for name, groups in data.items()]


if __name__ == "__main__":
    g.fixture()
    audit(evaluate,488)
