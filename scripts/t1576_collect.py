"""Copy the recount's outputs into results/t1576 and compare every T822 number with them.

Usage: t1576_collect.py WORK_SEED0 WORK_SEED1 WORK_COMPANION [WORK_SEED2...]
"""
import csv
import json
import math
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import t1576_v1 as v1  # noqa: E402
import t294_catchwords as catch  # noqa: E402

OUT = REPO / "results/t1576"
T822 = REPO / "results/t822"
VARIANTS = ("V0", "V1")
READINGS = ("ZL3b", "IT2a", "GC2a")
rows = []


def line_of(path, needle):
    for number, line in enumerate((REPO / path).read_text(encoding="utf-8").splitlines(), 1):
        if needle in line:
            return f"{path}:{number}"
    return path


def add(name, target, recount, tolerance, ok, deciding, source, exact=None):
    target, recount = str(target), str(recount)
    rows.append([name, target, recount, tolerance, "yes" if ok else "no",
                 "yes" if (target == recount if exact is None else exact) else "no",
                 "yes" if deciding else "no", source])


def exact(name, target, recount, deciding, source):
    add(name, target, recount, "exact", str(target) == str(recount), deciding, source)


def decimals(text):
    return len(text.split(".")[1]) if "." in text else 0


def drawn(name, target, recount, se_target, se_recount, deciding, source):
    """target is T822's printed string, recount the full value."""
    places = decimals(target)
    half = 0.5 * 10 ** -places
    tol = 4 * math.hypot(se_target, se_recount) + half
    shown = f"{recount:+.{places}f}" if target.startswith("+") else f"{recount:.{places}f}"
    if target.lstrip("+").startswith("."):
        shown = shown.replace("0.", ".", 1)
    add(name, target, shown, f"{tol:.6f}", abs(float(target) - recount) <= tol, deciding, source)


def se_share(p, n):
    return math.sqrt(p * (1 - p) / n)


def p_value(name, target, recount, n, deciding, source):
    t = float(target)
    if min(t, recount) <= 1 / (n + 1) or max(t, recount) >= 1:
        pooled = (round(t * n) + round(recount * n) + 1) / (2 * n + 2)
        se = (se_share(pooled, n),) * 2
    else:
        se = (se_share(t, n), se_share(recount, n))
    drawn(name, target, recount, *se, deciding, source)


def draw_count(name, target, recount, n, deciding, source):
    a, b = target / n, recount / n
    if a in (0, 1) or b in (0, 1):
        pooled = (target + recount + 1) / (2 * n + 2)
        se = (se_share(pooled, n),) * 2
    else:
        se = (se_share(a, n), se_share(b, n))
    tol = 4 * math.hypot(*se) * n + 0.5
    add(name, f"{target}/{n}", f"{recount}/{n}", f"{tol:.2f} draws", abs(target - recount) <= tol, deciding, source)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def t294(path):
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) == 6 and cells[1].isdigit():
            key = "random" if "random" in cells[0] else "quire" if "quire" in cells[0] else "next"
            out[key] = int(cells[1]), int(cells[2]), int(cells[4])
    return out


def t365(path):
    text = path.read_text(encoding="utf-8")
    verdicts = re.search(r"- Verdict: (.*)", text)[1].strip().split("; ")
    return dict(v.split(": ") for v in verdicts)


def t679(path):
    text = path.read_text(encoding="utf-8")
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) == 12 and cells[0] in READINGS and cells[1] in ("Raw", "Excess"):
            out[cells[0], cells[1]] = {"edges": int(cells[2]), "share": float(cells[6]), "p": float(cells[10]),
                                       "call": cells[11]}
    controls = {m[1]: (int(m[2]), int(m[3]), int(m[4]), int(m[5]), m[6])
                for m in re.finditer(r"Formula calls for (\w+) · clean (\d+)/(\d+), planted (\d+)/(\d+), single ([^.]*)\.", text)}
    capacity = {m[1]: (int(m[2]), int(m[3]), int(m[4]))
                for m in re.finditer(r"(\w+) has (\d+) later edges\. Plant \d+ and separately (\d+) in \S+ \(capacity (\d+)\)", text)}
    return out, controls, capacity


def pairs_json(folder):
    return {(k, r): load(folder / f"{k}-{r}.json") for k in "abc" for r in READINGS[:2]}


def copy_outputs(work, comp):
    for variant in VARIANTS:
        source, target = work / variant / "out", OUT / variant
        target.mkdir(parents=True, exist_ok=True)
        for path in sorted(source.rglob("*")):
            if path.is_file() and path.name != "t658_loader.txt":
                (target / path.relative_to(source)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target / path.relative_to(source))
        source, target = comp / variant / "out", OUT / "companion" / variant
        for path in sorted(source.rglob("*")):
            if path.is_file() and path.name not in ("input.csv", "t658_counts.csv", "t658_loader.txt"):
                (target / path.relative_to(source)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target / path.relative_to(source))


def reads(works):
    """Which files with either ZL3b digest each step opened, with paths relative to the tree."""
    out = [["run", "variant", "step", "digest", "path"]]
    for label, work in works:
        for variant in VARIANTS:
            tree = (work / variant).resolve()
            for log in sorted((tree / "logs").glob("*.open")):
                for line in log.read_text(encoding="utf-8").splitlines():
                    mark, path = line.split(",", 1)
                    if mark == "spawn":
                        out.append([label, variant, log.stem, "spawn", path])
                    name = {v1.V0_SHA: "V0", v1.V1_SHA: "V1"}.get(mark)
                    if name:
                        path = path.replace(str(tree), "<tree>").replace(str(Path.home()), "~")
                        out.append([label, variant, log.stem, name, path])
    with open(OUT / "reads.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(out)
    bad = [r for r in out[1:] if r[1] != r[3]]
    exact("reads of the other variant's ZL3b bytes or spawned processes", 0, len(bad), False, "results/t822/README.md")


def exits(works):
    """Exit code and seconds of every producer step."""
    out = [["run", "variant", "hash_seed", "step", "exit", "seconds"]]
    for label, work in works:
        for variant in VARIANTS:
            for line in (work / variant / "exits.csv").read_text(encoding="utf-8").splitlines():
                out.append([label, *line.split(",")])
    with open(OUT / "exits.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(out)


def identity(work, others):
    """Byte comparisons with the archived files, with results/t822 and between runs."""
    out = [["comparison", "file", "identical"]]

    def one(label, mine, theirs):
        same = theirs.is_file() and mine.read_bytes() == theirs.read_bytes()
        out.append([label, str(mine.relative_to(OUT)), "yes" if same else "no"])

    v0 = OUT / "V0"
    for name, archived in [("t294.md", "t294.md"), ("t365.md", "t365.md"), ("t679.md", "t679/tables.md")]:
        one("V0 against archive", v0 / name, REPO / "results" / archived)
    for folder, stem in (("t782", "t782"), ("t789", "t789")):
        for path in sorted((v0 / folder).iterdir()):
            one("V0 against archive", path, REPO / "results" / stem / path.name)
    for path in sorted(v0.glob("f874-*.log")):
        one("V0 against archive", path, REPO / "results/t782" / path.name.removeprefix("f874-"))
    for variant in VARIANTS:
        for path in sorted((OUT / variant).rglob("*")):
            theirs = T822 / variant / path.relative_to(OUT / variant)
            if path.is_file() and path.name not in ("input.csv", "t658_counts.csv"):
                one(f"{variant} against results/t822", path, theirs)
        for path in sorted((OUT / "companion" / variant).rglob("*.json")):
            name = path.relative_to(OUT / "companion" / variant)
            theirs = T822 / "companion" / variant / (
                f"t782_gate_{name.stem.removeprefix('gate_')}_x1000.json" if name.parts[0] == "x782"
                else f"t789/{name.name}")
            one(f"{variant} 1000 draws against results/t822", path, theirs)
    for label, other in others:
        for variant in VARIANTS:
            source = other / variant / "out"
            for path in sorted(source.rglob("*")):
                if path.is_file() and path.name != "t658_loader.txt":
                    one(f"seed 0 against {label}", OUT / variant / path.relative_to(source), path)
    with open(OUT / "identity.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(out)
    totals = {}
    for label, _file, same in out[1:]:
        hit = totals.setdefault(label, [0, 0])
        hit[0] += same == "yes"
        hit[1] += 1
    return totals


def quire_joins(tree):
    """Foot and first words of each of the 17 quire joins, by T294's own loader and definitions."""
    loci, headers, order = catch.loci(tree / "research")
    pages = [p for p in order if loci.get(p)]
    out = []
    for page, after in zip(pages, pages[1:]):
        if headers[page].get("Q") == headers[after].get("Q"):
            continue
        foot = [ws for t, ws in loci[page] if t.startswith("P")][-1:]
        foot = (foot[0][-3:] if foot else []) + [w for t, ws in loci[page] if t.startswith("L") for w in ws]
        out.append((foot, [w for t, ws in loci[after] if t.startswith("P") for w in ws][:3]))
    return out


def calls(f296, f373, f763, sets):
    """Each finding's call under the rules in plan.md."""
    n, q, r = (f296["V1"][k] for k in ("next", "quire", "random"))
    out = {"F296": q[1] == 0 == q[2] and all(n[i] / n[0] > r[i] / r[0] for i in (1, 2))}
    out["F373"] = f373["V0"] == f373["V1"]
    seen = {v: {k: x["call"] for k, x in f763[v][0].items()} for v in VARIANTS}
    out["F763"] = all(c[0] <= 1 and c[2] >= 18 for c in f763["V1"][1].values()) and seen["V0"] == seen["V1"]
    t782 = {}
    for v in VARIANTS:
        overall = re.search(r"Overall: \*\*(.*)\*\*", (OUT / v / "t782/tables.md").read_text(encoding="utf-8"))[1]
        t782[v] = overall, *(load(OUT / v / "t782" / f"gate_{r}.json")["testable"] for r in READINGS[:2])
    out["F874"] = t782["V1"][1] and t782["V0"] == t782["V1"]
    order = True
    for v in VARIANTS:
        for r in READINGS[:2]:
            e = [sets[v][k, r]["tokens"]["all"] for k in "abc"]
            d = [a["obs"] - a["null_mean"] for a in e]
            order = order and d[0] > d[1] > d[2]
        order = order and not any(sets[v][k, "ZL3b"]["tokens"]["all"]["p"] <= 0.0125
                                  and sets[v][k, "ZL3b"]["gate"]["testable"] for k in "bc")
    out["F880"] = order
    return {k: "holds" if ok else "differs" for k, ok in out.items()}


def main(work, again, comp, extra):
    OUT.mkdir(parents=True, exist_ok=True)
    copy_outputs(work, comp)
    verdicts = {(r["finding"], r["variant"]): r for r in csv.DictReader((T822 / "verdicts.csv").open(encoding="utf-8"))}
    companion = list(csv.DictReader((T822 / "companion.csv").open(encoding="utf-8")))
    where = lambda f, v: line_of("results/t822/verdicts.csv", f"{f},{v},")
    f913 = line_of("findings.csv", "F913,")
    readme = lambda needle: line_of("results/t822/README.md", needle)

    for name, digest, path in (("ZL3b V0", v1.V0_SHA, work / "V0/dl/ivtff/ZL3b-n.txt"),
                               ("ZL3b V1", v1.V1_SHA, work / "V1/dl/ivtff/ZL3b-n.txt"),
                               ("IT2a", v1.IT2A_SHA, work / "V1/dl/ivtff/IT2a-n.txt"),
                               ("GC2a", v1.GC2A_SHA, work / "V1/dl/ivtff/GC2a-n.txt")):
        exact(f"input sha256 {name}", digest[:16], v1.sha(path.read_bytes())[:16], True,
              line_of("results/t822/manifest.csv", digest))
    count = v1.build(Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt")[1]
    exact("bracketed groups taken at the second branch", 817, count, True, f913)

    f296 = {v: t294(OUT / v / "t294.md") for v in VARIANTS}
    targets = {"V0": (45, 286, "2.20", "1.73"), "V1": (46, 289, "2.15", "1.71")}
    for v in VARIANTS:
        d, (re_, ro, rx, rone) = f296[v], targets[v]
        for key, total, hits, one in (("quire", 17, 0, 0), ("next", 225, 5, 25)):
            exact(f"F296 {v} {key} pairs", total, d[key][0], True, where("F296", v))
            exact(f"F296 {v} {key} exact matches", hits, d[key][1], True, where("F296", v))
            exact(f"F296 {v} {key} one-edit matches", one, d[key][2], True, where("F296", v))
        n = d["random"][0]
        exact(f"F296 {v} random pairs", 4457, n, True, where("F296", v))
        draw_count(f"F296 {v} random exact matches", re_, d["random"][1], n, True, where("F296", v))
        draw_count(f"F296 {v} random one-edit matches", ro, d["random"][2], n, True, where("F296", v))
        for label, i, target, hit in (("exact", 1, rx, re_), ("one-edit", 2, rone, ro)):
            r = (d["next"][i] / d["next"][0]) / (d["random"][i] / n)
            se = lambda ratio, q: ratio * math.sqrt((1 - q) / (n * q))
            drawn(f"F296 {v} next page over random {label}", target, r, se(float(target), hit / 4457),
                  se(r, d["random"][i] / n), True, f913)

    f373 = {v: t365(OUT / v / "t365.md") for v in VARIANTS}
    for v in VARIANTS:
        for item in verdicts["F373", v]["score"].split("; "):
            key, target = item.split(": ")
            exact(f"F373 {v} {key}", target, f373[v].get(key), True, where("F373", v))
    exact("F373 verdicts that differ V0 to V1", 0, sum(f373["V0"][k] != f373["V1"][k] for k in f373["V0"]), True, f913)

    f763 = {v: t679(OUT / v / "t679.md") for v in VARIANTS}
    pattern = r"(\w+) (Raw|Excess) share ([\d.]+) upper ([\d.]+) (\w+)"
    for v in VARIANTS:
        table, controls, _ = f763[v]
        for reading, measure, share, p, call in re.findall(pattern, verdicts["F763", v]["score"]):
            got, deciding = table[reading, measure], reading == "ZL3b" and measure == "Raw"
            exact(f"F763 {v} {reading} {measure} share", share, f"{got['share']:.6f}", deciding, where("F763", v))
            p_value(f"F763 {v} {reading} {measure} p", p, got["p"], 10000, deciding, where("F763", v))
            exact(f"F763 {v} {reading} {measure} call", call, got["call"], True, where("F763", v))
        for reading, clean, plant in re.findall(r"(\w+) clean (\d+)/20 plant (\d+)/20", verdicts["F763", v]["gate"]):
            c = controls[reading]
            draw_count(f"F763 {v} {reading} clean controls called", int(clean), c[0], c[1], True, where("F763", v))
            draw_count(f"F763 {v} {reading} planted controls called", int(plant), c[2], c[3], True, where("F763", v))
            exact(f"F763 {v} {reading} controls pass", True, c[0] <= 1 and c[2] >= 18, True, where("F763", v))
    share = f763["V1"][0]["ZL3b", "Raw"]
    exact("F763 V1 ZL raw share as F913 prints it", ".0419", f"{share['share']:.4f}"[1:], True, f913)
    p_value("F763 V1 ZL p as F913 prints it", ".355", share["p"], 10000, True, f913)

    sets = {v: pairs_json(OUT / v / "t789") for v in VARIANTS}
    for v in VARIANTS:
        score = verdicts["F874", v]["score"]
        gates = {r: load(OUT / v / "t782" / f"gate_{r}.json") for r in READINGS[:2]}
        scores = {r: load(OUT / v / "t782" / f"score_{r}.json") for r in READINGS[:2]}
        found = re.findall(r"(ZL|IT2a)(?: excess)? (\+[\d.]+) p ([\d.]+) \(bar ([\d.]+)\)", score)
        for short, excess, p, bar in found:
            r = "ZL3b" if short == "ZL" else short
            a, g = scores[r]["tokens"]["all"], gates[r]
            se = g["null_sd"] / math.sqrt(g["null_n"])
            drawn(f"F874 {v} {r} excess", excess, a["obs"] - a["null_mean"], se, se, r == "ZL3b", where("F874", v))
            p_value(f"F874 {v} {r} p", p, a["p"], 10000, r == "ZL3b", where("F874", v))
            exact(f"F874 {v} {r} bar", float(bar), g["alpha"], True, where("F874", v))
        overall = re.search(r"Overall: \*\*(.*)\*\*", (OUT / v / "t782/tables.md").read_text(encoding="utf-8"))[1]
        exact(f"F874 {v} overall call", score.split("overall ")[1], overall, True, where("F874", v))
        for short, plant, false, testable in re.findall(r"(ZL|IT2a) plant (\d+)/20 false (\d+)/20 testable (\w+)",
                                                        verdicts["F874", v]["gate"]):
            r = "ZL3b" if short == "ZL" else short
            g = gates[r]
            draw_count(f"F874 {v} {r} plant at 3%", int(plant), g["plant_hits"]["0.03"], 20, True, where("F874", v))
            draw_count(f"F874 {v} {r} random sets called", int(false), g["false_hits"], 20, True, where("F874", v))
            exact(f"F874 {v} {r} testable", testable, g["testable"], True, where("F874", v))
        for key, short, excess, p, verdict in re.findall(r"([abc]) (ZL3b|IT2a) (\+[\d.]+) p ([\d.]+) (\w+)",
                                                         verdicts["F880", v]["score"]):
            d = sets[v][key, short]
            a, g = d["tokens"]["all"], d["gate"]
            se = g["null_sd"] / math.sqrt(g["null_n"])
            drawn(f"F880 {v} set {key} {short} excess", excess, a["obs"] - a["null_mean"], se, se, short == "ZL3b",
                  where("F880", v))
            p_value(f"F880 {v} set {key} {short} p", p, a["p"], 10000, short == "ZL3b", where("F880", v))
            exact(f"F880 {v} set {key} {short} gate", verdict, "pass" if g["testable"] else "fail", True,
                  where("F880", v))
        ex = {k: sets[v][k, r]["tokens"]["all"] for k in "abc" for r in ("ZL3b",)}
        for r in READINGS[:2]:
            e = [sets[v][k, r]["tokens"]["all"] for k in "abc"]
            d = [a["obs"] - a["null_mean"] for a in e]
            exact(f"F880 {v} {r} excess falls a > b > c", True, d[0] > d[1] > d[2], True, readme("| F880 |"))
        reached = sum(ex[k]["p"] <= 0.0125 and sets[v][k, "ZL3b"]["gate"]["testable"] for k in "bc")
        exact(f"F880 {v} ZL sets b or c reaching the bar", 0, reached, True, readme("| F880 |"))

    for i, (key, excess, p) in enumerate(zip("abc", ("+.0288", "+.0243", "+.0162"), (".041", ".076", ".173"))):
        d = sets["V1"][key, "ZL3b"]
        a, se = d["tokens"]["all"], d["gate"]["null_sd"] / math.sqrt(d["gate"]["null_n"])
        drawn(f"F880 V1 set {key} excess as F913 prints it", excess, a["obs"] - a["null_mean"], se, se, True, f913)
        p_value(f"F880 V1 set {key} p as F913 prints it", p, a["p"], 10000, True, f913)
    a = load(OUT / "V1/t782/score_ZL3b.json")["tokens"]["all"]
    g = load(OUT / "V1/t782/gate_ZL3b.json")
    se = g["null_sd"] / math.sqrt(g["null_n"])
    drawn("F874 V1 ZL excess as F913 prints it", "+.0288", a["obs"] - a["null_mean"], se, se, True, f913)
    p_value("F874 V1 ZL p as F913 prints it", ".0413", a["p"], 10000, True, f913)

    counts = {r["pair"]: (r["archived"], r["variant"])
              for r in csv.DictReader((OUT / "V1/t658_counts.csv").open(encoding="utf-8"))}
    for r in csv.DictReader((T822 / "t658_zl3b_counts.csv").open(encoding="utf-8")):
        exact(f"T658 ZL3b count {r['pair']} V0", r["v0"], counts[r["pair"]][0], True,
              line_of("results/t822/t658_zl3b_counts.csv", r["pair"] + ","))
        exact(f"T658 ZL3b count {r['pair']} V1", r["v1"], counts[r["pair"]][1], True,
              line_of("results/t822/t658_zl3b_counts.csv", r["pair"] + ","))

    big = {}
    for v in VARIANTS:
        table, controls, _ = t679(OUT / "companion" / v / "x679.md")
        for r in READINGS:
            c = controls[r]
            big["F763", v, f"{r} controls"] = (c[0], c[2], c[1], c[0] <= 50 and c[2] >= 900)
        for r in READINGS[:2]:
            g = load(OUT / "companion" / v / "x782" / f"gate_{r}.json")
            big["F874", v, f"{r} gate"] = (g["plant_hits"]["0.03"], g["false_hits"], 1000,
                                           g["plant_hits"]["0.03"] >= 800 and g["false_hits"] <= 100)
            for k in "abc":
                g = load(OUT / "companion" / v / "x789" / f"{k}-{r}.json")["gate"]
                big["F880", v, f"set {k} {r} gate"] = (g["plant_hits"]["0.03"], g["false_hits"], 1000,
                                                       g["plant_hits"]["0.03"] >= 800 and g["false_hits"] <= 100)
    for row in companion:
        key = row["finding"], row["variant"], row["item"]
        first, second, n, passes = big[key]
        a, b = (int(x.split("/")[0]) for x in row["result_1000"].split(", "))
        clean_first = row["item"].endswith("controls")
        where_c = line_of("results/t822/companion.csv", f"{key[0]},{key[1]},{key[2]},")
        draw_count(f"{' '.join(key)} 1000 draws {'clean' if clean_first else 'plant'}", a, first, n, False, where_c)
        draw_count(f"{' '.join(key)} 1000 draws {'plant' if clean_first else 'random sets'}", b, second, n, False,
                   where_c)
        exact(f"{' '.join(key)} 1000 draws passes", row["passes_1000"], passes, False, where_c)
    rates = [big[f, v, item][1] / 10 for (f, v, item) in big if "IT2a gate" in item]
    exact("IT2a false-alarm rate at 1000 draws, range %", "5.5 to 6.5", f"{min(rates)} to {max(rates)}", False, f913)
    exact("IT2a T782 gate false alarms of 20", 4, load(OUT / "V1/t782/gate_IT2a.json")["false_hits"], True, f913)

    fa = {v: load(OUT / v / "t782/fa_ZL3b.json")["called"] for v in VARIANTS}
    for v, target in (("V0", 5), ("V1", 2)):
        draw_count(f"report: {v} ZL 400-set false alarms", target, fa[v], 400, False, readme("400-set false-alarm"))
    cap = {v: f763[v][2]["ZL3b"] for v in VARIANTS}
    for name, target, got, needle in (
            ("V0 ZL later edges", 624, cap["V0"][0], "620 later edges"),
            ("V1 ZL later edges", 620, cap["V1"][0], "620 later edges"),
            ("V1 o→q pool edges", 126, cap["V1"][2], "o→q pool"),
            ("V1 single-pair plant size", 124, cap["V1"][1], "124 needed"),
            ("V0 ZL single-pair control", "infeasible", f763["V0"][1]["ZL3b"][4], "infeasible"),
            ("V1 ZL single-pair control", "0/20", f763["V1"][1]["ZL3b"][4], "124 needed"),
            ("V1 ZL single-pair control at 1000", "0/1000",
             t679(OUT / "companion/V1/x679.md")[1]["ZL3b"][4], "124 needed"),
            ("largest change in the seven T658 counts", 3,
             max(abs(int(a) - int(b)) for a, b in counts.values()), "at most 3")):
        exact(f"report: {name}", target, got, False, readme(needle))

    for finding, got in calls(f296, f373, f763, sets).items():
        exact(f"{finding} call", verdicts[finding, "V1"]["call"], got, True, where(finding, "V1"))

    joins = [quire_joins(work / v) for v in VARIANTS]
    exact("report: quire joins", 17, len(joins[0]), False, readme("five quire"))
    exact("report: quire joins whose foot or first words move", 5, sum(a != b for a, b in zip(*joins)), False,
          readme("five quire"))
    printed = [[x for x in (OUT / v / "t294.md").read_text(encoding="utf-8").splitlines() if x.startswith("- f")]
               for v in VARIANTS]
    exact("report: quire-join lines that change in t294.md (foot cut at 8 words)", 5,
          sum(a != b for a, b in zip(*printed)), False, readme("five quire"))
    cells = [[c.strip() for line in (OUT / v / "t365.md").read_text(encoding="utf-8").splitlines()
              for c in line.split("|")] for v in VARIANTS]
    moved = [(a, b) for a, b in zip(*cells) if a != b]
    exact("report: T365 cells that change", 1, len(moved) + abs(len(cells[0]) - len(cells[1])), False,
          readme("One cell changes"))
    exact("report: the changed T365 cell", "`shedy` (6%), 12% > `shedy` (6%), 11%",
          "; ".join(f"{a} > {b}" for a, b in moved), False, readme("One cell changes"))
    names = [f"{t}_IT2a.json" for t in ("t782/score", "t782/gate", "t782/fa")] + [f"t789/{k}-IT2a.json" for k in "abc"]
    differ = sum((OUT / "V0" / n).read_bytes() != (OUT / "V1" / n).read_bytes() for n in names)
    exact("report: IT2a T782 and T789 files that differ V0 to V1", 0, differ, False, readme("IT2a has no brackets"))
    for r in READINGS[1:]:
        lines = [[x for x in (OUT / v / "t679.md").read_text(encoding="utf-8").splitlines() if r in x]
                 for v in VARIANTS]
        exact(f"report: {r} T679 lines that differ V0 to V1", 0,
              sum(a != b for a, b in zip(*lines)) + abs(len(lines[0]) - len(lines[1])), False,
              readme("GC2a also does not"))
    files = [f"out/{p.relative_to(work / 'V1/out')}" for p in sorted((work / "V1/out").rglob("*"))
             if p.is_file() and p.name not in ("input.csv", "t658_counts.csv", "t658_loader.txt")] + ["logs/t789.out"]
    same = sum((work / "V1" / f).read_bytes() == (again / "V1" / f).read_bytes() for f in files)
    exact("V1 logs and result files identical on rerun", "26 of 26", f"{same} of {len(files)}", False, f913)

    others = [("seed 1", again)] + [(f"seed {i + 2}", w) for i, w in enumerate(extra)]
    reads([("seed 0", work), *others, ("1000 draws", comp)])
    exits([("seed 0", work), *others, ("1000 draws", comp)])
    totals = identity(work, others)
    for label, (same, n) in totals.items():
        if label == "V0 against archive":
            exact("V0 outputs byte-identical to the archive", "25 of 25", f"{same} of {n}", False, f913)
        else:
            add(f"byte-identical: {label}", "all", f"{same} of {n}", "exact", same == n, False, f913, exact=same == n)
    with open(OUT / "checks.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["name", "T822", "recount", "tolerance", "pass", "exact", "deciding", "source"])
        writer.writerows(rows)
    failed = [r for r in rows if r[4] == "no"]
    print(f"{len(rows)} rows, {sum(r[6] == 'yes' for r in rows)} deciding, {len(failed)} fail, "
          f"{sum(r[5] == 'no' for r in rows)} inexact")
    for r in failed:
        print("FAIL", r)
    for r in rows:
        if r[5] == "no":
            print("INEXACT", r[:5])
    for label, (same, n) in totals.items():
        print(label, f"{same}/{n}")


if __name__ == "__main__":
    paths = [Path(a).resolve() for a in sys.argv[1:]]
    main(paths[0], paths[1], paths[2], paths[3:])
