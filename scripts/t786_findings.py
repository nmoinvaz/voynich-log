"""Join fixed physical page weights to the T763 inventory and subsequent findings."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t786_tags import RESULTS, OUT, args, check, prepare, measure, valid, save, legacy


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


# Role, tested axes and frozen reference population. A screen is before study filters.
assignments = {}


def assign(ids, units, axes="HL", population="all", role="screen"):
    for idx in ids:
        check(idx not in assignments, f"duplicate assignment {idx}")
        assignments[idx] = (units, axes, population, role)


assign([60], "allP", "H", role="input")
assign([168], "aligned", "H", role="input")
assign([169], "plain", "H", role="input")
assign([177], "pages", "H")
assign([178], "junctions", role="input")
assign([184], "pages words", population="B23", role="input")
assign([186], "pages words", population="herbal-B23", role="input")
assign([189], "longend", population="B23", role="input")
assign([204, 232, 253, 254, 295, 358, 539, 562, 583, 593], "pages")
assign([276, 447, 459, 461, 585], "pages", population="B")
assign([307, 308], "pages", population="herbal-A1")
assign([397], "rings", "H")
assign([400], "words", population="B")
assign([556], "lines", role="secondary")
assign([495], "continuing", role="secondary")
assign([594, 610], "words", population="herbal-B")
assign([680, 692], "words", role="secondary")
assign([683], "words", population="hand1")
assign([690], "loops", population="B2", role="input")
assign([706], "pages", role="secondary")
assign([712], "words", population="hands123")
assign([760, 770, 780], "later", role="input")
assign([775], "main", population="length", role="input")
assign([779], "matchedend endtokens", role="input")
assign([784], "lines words")
assign([798, 799, 873], "words junctions", role="input")
assign([831], "junctions", role="input")
assign([800], "later", population="quire", role="input")
assign([804], "vertical longwords")
assign([826], "vertical", role="control")
assign([805], "terminal", role="input")
assign([808], "six", role="input")
assign([809], "later gaps", role="input")
assign([818, 828], "gaps", role="secondary")
assign([824], "restart", role="input")
assign([827], "longwords", role="input")
assign([829], "restart", role="control")
assign([830], "lines junctions", population="hands123", role="secondary")
assign([745, 761], "pages", "L", role="external-hand")
assign([720], "pages", "L", role="control")
assign([705, 708, 715, 867], "later", "L")
assign([710, 713, 714, 716, 739, 763, 795, 857, 859, 862, 865], "later", "L")
assign([788, 852, 853], "cross heads", "L")
assign([732, 734, 738, 797, 803, 810, 813, 819], "lines", "L")
assign([744, 758, 762, 768, 771, 778, 786, 806, 807, 812, 816, 817, 820, 823], "main terminal", "L")
assign([765, 766, 801, 832, 834, 835, 836, 838, 841, 842, 843, 845, 846, 848, 849, 850, 869], "junctions", "L")
assign([796, 860, 861, 863, 866], "vertical", "L", "B")
assign([790, 833, 855], "lines words", "L", role="panel")
assign([864, 868, 870], "gaps", "L", role="secondary")
assign([871, 875], "labels words", "L", role="secondary")
assign([874], "pages", "L", "plant")
assign([872], "heads", "L", "stars", "fixed-section")
assign([7840], "cross", "HL", "outside-T", "task-only")


def include(tag, pop, c):
    h, lang, sec = tag.get("H"), tag.get("L"), tag.get("I")
    return {
        "all": True, "A": lang == "A", "B": lang == "B", "B2": lang == "B" and h == "2",
        "B23": lang == "B" and h in ("2", "3"),
        "herbal-B23": lang == "B" and sec == "H" and h in ("2", "3"),
        "herbal-A1": lang == "A" and sec == "H" and h == "1",
        "herbal-B": lang == "B" and sec == "H", "hand1": h == "1", "hands123": h in ("1", "2", "3"),
        "length": (lang == "A" and h == "1") or (lang == "B" and h in ("2", "3", "5")),
        "quire": (h == "1" and sec == "H") or h in ("2", "3"),
        "plant": sec == "H" and c["words"] >= 40, "stars": sec == "S" and tag.get("Q") == "T",
        "outside-T": tag.get("Q") != "T",
    }[pop]


def lookup():
    audit = read(RESULTS/"t763/finding_audit.csv")
    scripts = read(RESULTS/"t763/scripts.csv")
    sources = defaultdict(set)
    for row in scripts:
        for key in row["finding_candidates"].split():
            sources[key].add(row["script"][:-3])
    check(all(sources[r["id"]] == set(r["script_candidates"].split()) for r in audit), "T763 join")
    frozen = read(RESULTS.parent/"findings.csv")
    tasks = {r["id"]: r for r in read(RESULTS.parent/"tasks.csv")}
    check(len(audit) == 852 and len(frozen) == 876, "ledger snapshot")
    check([(r["id"], r["result_file"]) for r in frozen[:852]] ==
          [(r["id"], r["result_file"]) for r in audit], "frozen result paths")
    files = list((RESULTS.parent/"scripts").glob("*.py"))
    for r in frozen:
        key, task = r["id"], r["task_id"]
        if not sources[key]:
            sources[key].update(p.stem for p in files if re.match(task.lower()+r"(?!\d)", p.stem))
        yield key, int(key[1:]), task, r, tasks[task], " ".join(sorted(sources[key]))
    yield "-", 7840, "T784", {"finding":"", "result_file":""}, tasks["T784"], ""


def infer(finding, task):
    text = " ".join([finding["finding"], task["title"], task["rule"]])
    lang = re.search(r"\$L|Currier [AB]|language [AB]\b|\bA (?:and|vs\.?|or|versus|against) B\b|\bA/B\b|\bin [AB]\b",
                     text)
    if re.search(r"junction|word pair|gap before|division|between words|across a space", text, re.I):
        unit = "junctions"
    elif re.search(r"line|margin", text, re.I):
        unit = "lines"
    elif re.search(r"word|token|glyph", text, re.I):
        unit = "words"
    else:
        unit = "pages"
    return unit, "L", "all", "language-screen" if lang else "inventory-only"



def old_positions(editions, dl, fault):
    """Additional language coverage at the original T763 edge units."""
    import t763_units as old
    ref = editions["3b"]
    raw = (dl/"ivtff/ZL3b-n.txt").read_text().splitlines()
    lookup = {}
    for mode in ("normal", "braceless"):
        rows = old.parse(raw, braces=mode == "normal")
        lookup[mode] = old.positions(rows, False, hands={p: v.get("H") for p,v in ref.items()})
    totals = {(r["parser"], r["scope"], r["unit"]): int(r["union"])-int(r["added"])
              for r in read(RESULTS/"t763/positions.csv") if r["reading"]=="ZL3b"}
    report, explicit = [], set()
    for r in read(RESULTS/"t763/counts.csv"):
        mode, scope, unit = r["parser"], r["scope"], r["unit"]
        if unit in ("facing","turned","catch","catch-quire"):
            continue
        w = Counter(k[0] for k in lookup[mode].get(unit, {})
                    if scope in ("All",ref[k[0]].get("L")))
        check(sum(w.values()) == totals[mode,scope,unit], "T763 "+unit+" "+scope)
        if scope != "All":
            explicit.add(r["id"])
        for code, tags in editions.items():
            report.append((r["id"], r["task"], r["use"], unit, scope, code, *measure(ref, tags, w, "L")))
    save("positions.csv", "finding task role unit scope source pages switched_pages missing_pages units "
         "switched missing share comparable_share over_5", report)
    return explicit

def run(editions, inputs, fault):
    splits = old_positions(editions, Path(args[4]), fault)
    base = editions["3b"]
    inventory, results, flagged, registered, controls = [], [], [], [], []
    seen = set()
    cache = {}
    for key, idx, task, r, taskrow, script in lookup():
        units, axes, pop, role = assignments.get(idx, infer(r, taskrow))
        if key in splits and role == "inventory-only":
            role = "language-screen"
        seen.add(idx)
        inventory.append((key, task, role, axes, pop, units, r["result_file"], script))
        for unit in units.split():
            for code, tags in editions.items():
                selected = axes if code != "CD2a-n" else ("L" if "L" in axes else "")
                if not selected:
                    continue
                stress = code in legacy and "H" in selected
                kind = "legacy" if stress else "comparable"
                cachekey = (axes, pop, unit, code)
                if cachekey not in cache:
                    w = {p:c[unit] for p,c in inputs.items() if all(valid(k, base[p].get(k)) for k in axes)
                         and include(base[p], pop, c)}
                    cache[cachekey] = measure(base, tags, w, selected)
                stats = cache[cachekey]
                row = (key, task, role, selected, pop, unit, code, kind, *stats)
                results.append(row)
                if stats[-1] == "yes":
                    flagged.append(row)
                    if code not in ("1b","1c"):
                        registered.append(row)
    check(set(assignments) <= seen and fault != "inventory", "inventory coverage")
    for axis in ("H","L","HL"):
        for unit in sorted(set().union(*inputs.values())):
            for code, tags in editions.items():
                if code == "CD2a-n" and axis != "L":
                    continue
                w = {p:c[unit] for p,c in inputs.items() if all(valid(k,base[p].get(k)) for k in axis)}
                controls.append((axis,unit,code,*measure(base,tags,w,axis)))
    cols = "pages switched_pages missing_pages units switched missing share comparable_share over_5"
    full = "finding task role tags population unit source interpretation "+cols
    save("inventory.csv", "finding task role tags population units result_file producers", inventory)
    save("counts.csv", full, results)
    save("weights_by_tag.csv", "tags unit source "+cols, controls)
    save("flagged.csv", full, flagged)
    save("registered_flags.csv", full, registered)
    save("comparable_flags.csv", full, [r for r in flagged if r[7] == "comparable"])
    check(all(cache[k] == cache[k[:3]+("1b",)] for k in cache if k[3] in legacy), "legacy substitutions")
    stress_groups = [row for row in results if row[6]=="1b" and "H" in row[3]]
    check(all(any(rr[0]==row[0] and rr[5]==row[5] and rr[6]=="1r" and rr[8:]==row[8:]
                  for rr in results) for row in stress_groups), "registered 1r")
    lines = ["# Findings above 5% in the raw hand substitution", "",
             "The 1b, 1c and 1r substitutions have identical counts. Each row below represents all three.",
             "See [the separate rows](flagged.csv) and the [registered list including 1r](registered_flags.csv).",
             "", "| Finding | Task | Scope | Population | Unit | Pages moved | Units moved | Missing units | Share |",
             "|---|---|---|---|---|---:|---:|---:|---:|"]
    for r in flagged:
        if r[6] != "1b":
            continue
        key, task, role, _, pop, unit, _, _, n, p, _, total, changed, missing, frac, _, _ = r
        lines.append(f"| {key} | {task} | {role} | {pop} | {unit} | {p}/{n} | {changed}/{total} | {missing} | {float(frac):.2%} |")
    (OUT/"flagged.md").write_text("\n".join(lines)+"\n")
    print("Inventory", len(inventory), "rows", len(results))
    print("Raw flags", Counter(r[2] for r in flagged if r[6]=="1b"))
    print("Distinct findings",len({r[0] for r in flagged if r[0]!="-"}))
    print("Comparable",sum(r[7]=="comparable" for r in flagged))


if __name__ == "__main__":
    fault = args[5] if len(args) > 5 else ""
    run(*prepare(Path(args[1]), Path(args[4]), fault), fault)
