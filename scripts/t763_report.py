"""Reconcile the static reader inventory with result paths and physical input units."""
from collections import defaultdict
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t763_index as idx
from t763_units import ARGS, check, flag, profiles

# Each entry gives the physical unit before later study-specific conditioning.
# Grouped IDs share a frame, not necessarily an estimator or a verdict.
FRAMES = {}


def use(numbers, kinds, scope="A B", role="screen", mode="normal"):
    for number in numbers:
        FRAMES.setdefault(number, []).append((kinds, scope, role, mode))


use([50, 95, 119, 138, 190, 389, 428, 430], "break")
use([71, 72, 101, 102, 115, 116, 208, 249], "first last")
use([84], "marked-head unmarked", role="input", mode="braceless")
use([85], "three-last", role="input", mode="braceless")
use([86, 87, 88, 107, 110, 121, 129, 156, 188, 189, 195, 196, 395, 470, 779, 851], "last")
use([106, 112], "adjacent-last")
use([123], "page-adjacent", role="control")
use([124], "page-adjacent", role="input")
use([125], "page-break", role="input")
use([127], "paraend continuing", mode="braceless")
use([128, 135, 137, 141], "long-inside")
use([136, 139, 140, 385], "paraend continuing")
use([150], "pf-head tk-head", role="input")
use([158], "start-form")
use([159], "title", role="input")
use([162], "recipe-first", "B", "input")
use([163], "recipe-last", "B", "input")
use([164, 310, 324, 326, 339], "later")
use([170, 171, 172], "continuing")
use([203], "second", role="input")
use([296], "catch catch-quire", "All", "input")
use([297, 298, 299, 355], "first")
use([685, 699, 710, 713, 714, 716, 718, 727, 740, 757, 760, 763, 780, 783, 800], "pair")
use([319], "inside")
use([320, 321], "distinct-1 distinct-2", role="input")
use([322], "distinct-3", role="input")
use([323, 325], "pair adjacent-last break")
use([337], "gap gap-page-break", "All A B", "input")
use([343, 350], "post-pair pair")
use([351, 352, 353, 354, 381, 414, 464, 785, 796, 804, 826], "first last", role="alignment")
use([356], "later", "All")
use([359], "second-once", "B", "control")
use([371], "page", role="input")
use([373], "section-H-first section-H-last section-P-first section-P-last", "A", "input")
use([373], "section-B-first section-B-last section-H-first section-H-last section-S-first section-S-last", "B", "input")
use([380], "plant-page plant-later", "All A B", "input")
use([382, 383, 388, 391, 392, 467], "start-form end-form after-form before-form")
use([415], "herb-1 herb-2 other-1", "All", "input")
use([415], "herb-1-window herb-2-window other-1-window", "All", "window")
use([434], "gap")
use([438], "last-pair-words")
use([442], "decline decline-page decline-later", role="control")
use([443], "start-form")
use([454, 455, 462, 790, 833], "first last break after", role="panel")
use([480], "untouched", "B", "control")
use([481], "recipe-page recipe-later other-page other-later", "B", "control")
use([594, 610], "last", "B", "reference")
use([679, 687, 700, 721, 736, 742, 777, 792], "first", role="reference")
use([764], "later", role="saved")
use([691, 828], "last", role="validation")
use([692, 708], "later", role="input")
use([692, 708], "head", role="beside")
use([698], "star-head", "All", "input")
use([705, 707], "later", role="control")
use([705], "head pair", role="control")
use([715, 717, 729, 739, 767, 773, 774, 787, 821, 825, 837, 847], "first pair", role="reference")
use([743], "facing turned", "All", "control")
use([770], "later-1 later-2 later-3 later-5", "All", "input")
use([788], "cross", "All", "input")
use([788], "on-break-page", "All", "beside")
use([795], "opening", "All", "beside")
use([795], "second-pair middle-pair last-pair", "All", "input")
use([808], "later pair")
use([809], "gap break")
use([811, 814, 822, 824, 829, 840], "first after post-pair")

RESERVED = {732, 734, 738, 775, 817, 823, 839, 852}
EXCLUDED = {440, *range(448, 454)}


def fixtures(fault):
    files = {"base": "def read(): pass", "helper": "from base import read as load",
             "t001_one": "import helper as H\nA = H\ndef sample(): return A.load()",
             "t002_two": "from t001_one import sample as run\nrun()",
             "t003_other": "import t328_gap_junction as unused"}
    if fault == "trace":
        files["helper"] = ""
    paths, imports, _, _ = idx.index(files, ["base.read"])
    check(set(paths) == {"base", "t001_one", "t002_two"} and imports == {"t003_other"}, "trace fixture")
    names = idx.producers(files, {"id": "T000", "script": ""}, "results/t002/x.md")
    check(names == (set() if fault == "result" else {"t002_two"}), "producer fixture")


def evidence(value):
    paths = re.findall(r"(?:results|scripts|audio)/[-a-zA-Z0-9_./]+", value)
    return " ".join(str(x) for x in paths if (idx.ROOT/x).exists())


def stats(c):
    return f"{sum(c[1:])}/{c[0]}" if c[0] else "–"


def main(repo, fault):
    fixtures(fault)
    counts = profiles(repo, fault)
    sources, by, imports, literals, traces, findings, linked = idx.collect()
    check(all(name in imports for name in ("t611_openings", "t413f_head_decline")), "direct inventory")
    check(all("t130_133.zl_lines" in by[s] for s in ("t583_interior_y_origin", "t365_paragraph_formulas")),
          "alias propagation")
    check("t386_galen_slot" in linked["F415"] and "t413f_head_decline" in linked["F442"], "result family")
    check(len(sources) == 1110 and findings[-1]["id"] == "F852", "run at frozen inventory")
    totals, inventory, matrix, flags, unresolved = [], [], [], [], []
    producers = defaultdict(list)
    for (reading, mode, scope, unit), c in sorted(counts.items()):
        totals.append((reading, mode, scope, unit, *c, sum(c[1:]), int(flag(c))))
    for f in findings:
        key, tid, result = f["id"], f["task_id"], f["result_file"]
        number = int(key[1:])
        scripts = sorted(linked.get(key, ()))
        for script in scripts:
            producers[script].append(key)
        if number in EXCLUDED:
            classification = "T762"
        elif number in RESERVED:
            classification = "retained slot or independent reader"
        elif 494 <= number <= 518 and tid in ("T434", "T439"):
            classification = "layout or clean-line restriction"
        elif number == 764:
            classification = "saved T632 reference, no direct reader"
        elif number in FRAMES:
            classification = "position"
        elif scripts:
            classification = "pool or shared script, no edge assigned"
        else:
            classification = "no traced producer"
        matched = evidence(result)
        if (scripts and not matched) or (number in FRAMES and not scripts and number != 764):
            unresolved.append((key, tid, result, "no verified path" if not matched else "no static call path"))
        hits = []
        for kinds, scopes, role, mode in FRAMES.get(number, []):
            for scope in scopes.split():
                for kind in kinds.split():
                    a, b = (counts.get((name, mode, scope, kind), (0, 0, 0, 0)) for name in ("ZL3b", "IT2a"))
                    exceeds = flag(a) or flag(b)
                    matrix.append((key, tid, role, mode, scope, kind, stats(a), stats(b), int(exceeds)))
                    if exceeds:
                        hits.append(role)
                        flags.append((key, tid, role, scope, kind, stats(a), stats(b)))
        inventory.append((key, tid, result, matched, " ".join(scripts), classification, " ".join(sorted(set(hits)))))
    scripts = []
    for name in sorted(sources):
        roles = []
        if name in imports:
            roles.append("import")
        if any(src.startswith(name+".") for src in by.get(name, ())):
            roles.append("rule")
        if traces.get(name):
            roles.append("call")
        if name in literals and "rule" not in roles:
            roles.append("literal-review")
        scripts.append((name+".py", " ".join(roles), " ".join(map(str, literals.get(name, ()))),
                        " ".join(sorted(by.get(name, ()))), " | ".join(sorted(traces.get(name, ()))),
                        " ".join(producers[name])))
    idx.save("scripts.csv", "script links literal_lines readers calls finding_candidates", scripts)
    idx.save("finding_audit.csv", "id task result_file verified_paths script_candidates use over_2", inventory)
    idx.save("positions.csv", "reading parser scope unit union changed added lost total_shifted over_2", totals)
    idx.save("counts.csv", "id task use parser scope unit ZL3b IT2a over_2", matrix)
    idx.save("unresolved.csv", "id task result_file review", unresolved)
    md = ["# Positions above 2%", "", "Each cell gives shifted units over union size. See the [scope notes](README.md)."]
    for roles, heading in ((("input",), "Input units"), (("screen", "panel"), "Screen for subset checks"),
                           (("control", "beside", "reference", "saved", "validation", "alignment", "window"), "Secondary exposure")):
        if not any(row[2] in roles for row in flags):
            continue
        md += ["", "## "+heading, "", "| Finding | Task | Use | Scope | Unit | ZL | IT |",
               "|---|---|---|---|---|---:|---:|"]
        md += ["| "+" | ".join(row)+" |" for row in flags if row[2] in roles]
    (idx.OUT/"flagged.md").write_text("\n".join(md)+"\n")
    print(len(sources), len(imports), len(by), len(linked), len(inventory), len(unresolved))


if __name__ == "__main__":
    main(Path(sys.argv[1]), ARGS[0] if ARGS else None)
