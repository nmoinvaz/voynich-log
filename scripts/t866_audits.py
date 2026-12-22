"""Recompute only affected exposure rows in three earlier audits."""
from collections import defaultdict
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t866_gate import ROOT, check, save
from t866_score import scratch_source

RESULTS = ROOT / "results"
REPO = Path(sys.argv[1])
DATA = REPO/"voynich_20261028/data"


def read(name):
    with (RESULTS/name).open() as f:
        return list(csv.DictReader(f))


def patch(tmp, stem, old, new):
    src = (HERE/(stem+".py")).read_text()
    check(src.count(old) == 1, stem)
    (tmp/(stem+".py")).write_text(src.replace(old, new))


def rare():
    import t763_units as u
    rows = []
    for name in ("ZL3b", "IT2a"):
        raw = (DATA/(name+"-n.txt")).read_text().splitlines()
        a, b = [u.catchwords(raw, keep) for keep in (False, True)]
        for r in read("t763/positions.csv"):
            k = r["unit"]
            if r["reading"] == name and k.startswith("catch"):
                c = u.compare(a[k], b[k], {p for p, q in a[k].keys() | b[k].keys()})
                rows.append((name, k, r["union"], r["total_shifted"], r["over_2"],
                             c[0], sum(c[1:]), int(u.flag(c))))
    check(len(rows) == 4, "rare frames")
    save("t763", "reading unit old_n old_shift old_flag n shift flag", rows)


def turns():
    import t808_order as order
    z = order.Pages(DATA/"ZL3b-n.txt")
    def frames(leaves):
        f = {}
        order.turns(f, {"ZL3b":z}, leaves)
        return {k:v for (ids, k),v in f.items() if ids == "296"}
    base = frames(range(75, 85))
    old = {(r["order"],r["frame"]):r for r in read("t808/exposure.csv") if r["findings"] == "296"}
    rows = []
    for case in read("t808/orders.csv"):
        label = case["order"]
        new = frames(list(map(int, case["leaves"].split())))
        for k in sorted(base):
            r = old[label, k]
            d = order.delta(base[k], new[k])
            rows.append((label, k, r["original"], r["changed"], r["flag"], d[0], d[5], d[7]))
    check(len(rows) == len(old) and rows, "turn frames")
    save("t808", "order frame old_n old_changed old_flag n changed flag", rows)


def alternatives():
    import t807_units as units
    import t807_findings as report
    raw = (Path(sys.argv[4])/"ivtff/ZL3b-n.txt").read_text().splitlines()
    base = units.catches(raw)
    totals = {k:len(v) for k,v in base.items()}
    states = defaultdict(lambda:defaultdict(set))
    for i, key, typ, num, b, new in units.variants(raw):
        old = raw[i]
        raw[i] = new
        for k, pair, state, field in units.update(base, units.catches(raw)):
            for branch in (str(b), "any"):
                states[k, branch][state].add(units.keytext(pair))
        raw[i] = old
    sizes, events = report.page_units()
    totals.update({n:size for _,_,n,size in sizes if n.startswith("foot")})
    for _,_,b,_,k,_,pair,_,state in events:
        if k.startswith("foot"):
            for branch in (str(b), "any"):
                states[k, branch][state].add(pair)
    rows = []
    for r in read("t807/units.csv"):
        key, branch = r["unit"], r["branch"]
        if key in totals:
            result = report.count(totals[key], states[key, branch])
            rows.append((key, branch, r["original"], r["affected"], r["flag"], result[0], result[4], result[6]))
    check(len(rows) == 12, "branch frames")
    save("t807", "unit branch old_n old_affected old_flag n affected flag", rows)


def run(tmp):
    sys.path.insert(0, str(tmp))
    split = '.replace("<->",".").replace("<~>",".")'
    patch(tmp, "t763_units", 'text = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", text))',
          'text = re.sub(r"\\{([^}]*)\\}", r"\\1", re.sub(r"<[^>]*>", "", text'+split+'))')
    patch(tmp, "t808_order", 'clean(t).split(".")', 'clean(t'+split+').split(".")')
    patch(tmp, "t807_units", "choose(m[4])))", "choose(m[4])"+split+"))")
    src = (HERE/"t807_findings.py").read_text()
    src = src.replace('if a:\n                t = t.replace("<->",".")',
                      'if a:\n                t = t.replace("<->",".")\n            else:\n                t = t'+split)
    # Stop after the two affected page frames, before unrelated plant and opening screens.
    src = src[:src.index("    # Keep page pairs fixed")]+"    return totals,events\n"+src[src.index("def matrix()"):]
    (tmp/"t807_findings.py").write_text(src)
    (tmp/"t294_catchwords.py").write_text(scratch_source(294))
    rare()
    sys.path.insert(0, str(tmp))
    turns()
    sys.path.insert(0, str(tmp))
    import t294_catchwords
    import t807_units
    sys.path.insert(0, str(tmp))
    import t807_findings
    for m in ("t294_catchwords", "t763_units", "t807_units", "t807_findings", "t808_order"):
        check(Path(sys.modules[m].__file__).parent == tmp, m+" scratch import")
    alternatives()


if __name__ == "__main__":
    with TemporaryDirectory() as scratch:
        run(Path(scratch))
