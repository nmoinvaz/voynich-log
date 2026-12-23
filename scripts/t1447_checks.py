"""Test both reports against the targets frozen in the plan."""
import csv
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1447_blind import require, write


def targets(path):
    for line in path.read_text().splitlines():
        if line.startswith("Voynich, "):
            group = "letters" if "EVA" in line else "benches"
        if line.startswith("| Glyph | Count"):
            group = "distribution"
        if line.startswith("| ") and not line.startswith("| Glyph"):
            yield group, [s.strip() for s in line.split("|")[1:-1]]


def compare(expected, found, kind):
    if kind=="exact" or expected=="-":
        return 0, str(found)==expected
    if found=="-":
        return 0, False
    if kind=="percent":
        return .5, f"{float(found):.0f}"==expected
    value = Decimal(expected)
    tol = Decimal(5).scaleb(value.as_tuple().exponent-1) if value else Decimal(0)
    return str(tol), abs(Decimal(str(found))-value)<=tol


def checks(out, mode):
    def load(name):
        with (out/(name+".csv")).open() as stream:
            return [r for r in csv.DictReader(stream) if r["braces"]==mode]
    data = {(r["alphabet"],r["glyph"]):r for r in load("modifier")}
    dist = {r["glyph"]:r for r in load("distribution")}
    pos = {(r["alphabet"],r["glyph"]):r for r in load("positions") if r["language"]=="pooled"}
    total = next(r for r in load("totals") if r["language"]=="pooled" and r["alphabet"]=="benches")
    results = []

    def add(name, target, actual, source, kind="exact"):
        tol, passed = compare(str(target), actual, kind)
        results.append({"name":name, "target":target, "recount":actual, "tolerance":tol,
                        "deciding":1, "pass":int(passed), "source":source})

    root = Path(__file__).resolve().parents[1]
    plan = root/"results/t1447/plan.md"
    printed = (root/"scripts/modifier_test_result.md").read_text().splitlines()
    starts = dict(letters=7, benches=28)
    indexes = dict(letters=0, benches=0)
    expected_sets = {k:[] for k in ("letters","benches","distribution")}
    for group, fields in targets(plan):
        g, *cells = fields
        expected_sets[group].append(g)
        if group == "distribution":
            for key, target in zip(("count","A","B"),cells,strict=True):
                add(f"T019.{g}.{key}",target,dist[g][key],"scripts/glyph_dist.json:1",
                    "exact" if key=="count" else "share")
            continue
        line = starts[group]+indexes[group]
        indexes[group] += 1
        source = f"scripts/modifier_test_result.md:{line}"
        require(fields==[s.strip() for s in printed[line-1].split("|")[1:-1]], "frozen table")
        row = data.get((group,g), {})
        prefix = f"T017.{group}.{g}."
        for key, pair in zip(("share","inclusive_first","inclusive_last"),cells[:3],strict=True):
            for lang, target in zip("AB",pair.split(" / "),strict=True):
                actual = row.get(lang+"_"+key,"-")
                add(prefix+lang+"."+key,target.rstrip("%"),"-" if actual=="-" else 100*float(actual),
                    source,"percent")
        add(prefix+"classification",cells[-1],row.get("classification","-"),source)
    for group, glyphs in expected_sets.items():
        if group == "distribution":
            actual = list(dist)
            source = "scripts/glyph_dist.json:1"
        else:
            actual = [g for k,g in data if k==group]
            source = "scripts/modifier_test_result.md:4–46"
        add("glyphs."+group," ".join(sorted(glyphs))," ".join(sorted(actual)),source)

    src = "findings.csv:18"
    for alphabet in ("letters","benches"):
        add("F017."+alphabet+".i","yes, inside words only",
            data[alphabet,"i"]["classification"],src)
        for g, side in (("q","first"),("n","last"),("m","last")):
            shares = [r["inclusive_"+side] for r in load("positions")
                      if r["alphabet"]==alphabet and r["language"]!="pooled" and r["glyph"]==g]
            major = len(shares)==2 and all(float(v)>.5 for v in shares)
            add("F017."+alphabet+"."+g+".dominant",side,side if major else "other",src)
    add("F017.h.starts",0,int(pos["letters","h"]["first"])+int(pos["letters","h"]["alone"]),src)
    add("F017.h.class","yes, or end-of-word form",data["letters","h"]["classification"],src)
    ok = all(r["pass"] for r in results if r["name"].startswith(("F017.","T017.")))
    add("F017.call","supported","supported" if ok else "unreproduced",src)

    src = "findings.csv:20"
    for key, target in (("glyphs",152256),("words",34271),("above",21)):
        add("F019."+key,target,total[key],src)
    add("F019.top5",52,100*float(total["top5"]),src,"percent")
    for g, target in (("e",68),("o",-30)):
        add("F019."+g+".change",target,dist[g]["change_pct"],src,"percent")
    for g, key in (("n","last"),("q","first")):
        add("F019."+g+"."+key,99,100*float(pos["benches",g][key+"_share"]),src,"percent")
    ok = all(r["pass"] for r in results if r["name"].startswith(("T019.","F019.","glyphs.distribution")))
    add("F019.exploratory_summary","reproduced","reproduced" if ok else "unreproduced",src)
    return results


def run(out):
    rows = checks(out,"delete")
    kept = checks(out,"keep")
    for r, alt in zip(rows,kept,strict=True):
        require(r["name"]==alt["name"],"alignment")
        r["retained"] = alt["recount"]
    require(len(rows)==len({r["name"] for r in rows}),"duplicate")
    write(out/"checks.csv",rows)
    print(len(rows),"deciding",sum(1-r["pass"] for r in rows),"failed")
    for r in rows:
        if not r["pass"]:
            print(r)


def test(mutate):
    require(compare("99",98.57,"percent")[1] and not compare("99",98.48,"percent")[1],"percent")
    require(compare("0.0",0,"share")[1] and not compare("0.0",.000001,"share")[1],"zero")
    require(compare("1.27e-5","0.000012749","share")[1] != mutate,"exponent")
    require(not compare("1.27e-5","0.000012751","share")[1],"precision")
    require(compare("-","-","percent")[1] and not compare("-",0,"percent")[1],"missing")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(Path(sys.argv[2]))
