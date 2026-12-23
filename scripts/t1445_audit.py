"""T1445: run every footnote-keeping loader path twice over (notes kept, notes removed) and judge the calls.
Usage: t1445_audit.py WORK OUTDIR

Writes audit.csv, checks.csv, kept.json and without.json to OUTDIR."""
import csv, json, math, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import t389_report as report  # noqa: E402

RES = ROOT / "results"
PARTS = ("t048", "t078", "t389", "zl", "it2a", "t677", "t1266", "t834", "t843", "t1373")
ARMS = {"t389": "t389", "zl": "t821/t389/zl", "it2a": "t821/t389/it2a"}
rows = []  # task, finding, value, logged, kept, without, where


def read(rel): return (RES / rel).read_text(encoding="utf-8")


def cells(line): return [c.strip() for c in line.strip("|").split("|")]


def find(rel, start, after=None):
    """(line number, line) of the first line starting with start, below the heading `after` if given."""
    seen = after is None
    for no, line in enumerate(read(rel).split("\n"), 1):
        seen = seen or line.startswith(after)
        if seen and line.startswith(start):
            return no, line
    raise KeyError((rel, start))


def table_row(text, name):
    return next(cells(x) for x in text.split("\n") if x.startswith(f"| {name}"))


def jsonl(rel): return [json.loads(x) for x in read(rel).split("\n") if x]


def near(a, b):
    """Equal, with floats within 1e-9."""
    if isinstance(a, float) or isinstance(b, float):
        return a is not None and b is not None and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(near(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(near, a, b))
    return a == b


def add(task, finding, value, logged, kept, without, rel, line):
    rows.append((task, finding, value, str(logged), str(kept), str(without), f"results/{rel}:{line}"))


def stored(task, finding, value, logged, kept, without, rel, line):
    """A structured value compared within 1e-9 and printed as matching the log or not."""
    add(task, finding, value, "logged", "logged" if near(logged, kept) else "differs",
        "logged" if near(logged, without) else "differs", rel, line)


def simple(data):
    no, line = find("t048_055.md", "| Dioscorides")
    k, w = (table_row(data[m]["t048"], "Dioscorides") for m in data)
    for i, name in enumerate(("words", "next word repeats", "next word one-off", "both in band"), 1):
        add("T048", "F057", name, cells(line)[i], k[i], w[i], "t048_055.md", no)
    add("T055", "F058", "relative within 10 (excess)", cells(line)[5], k[5], w[5], "t048_055.md", no)
    no, line = find("t078.md", "| Dioscorides")
    k, w = (table_row(data[m]["t078"], "Dioscorides") for m in data)
    for i, name in enumerate(("chapters", "first line page-unique share", "later lines share", "ratio"), 1):
        add("T078", "F078", name, cells(line)[i], k[i], w[i], "t078.md", no)


def panel_rows(task, finding, data, part, label):
    base = ARMS[part]
    logged = {r["item"]: r for r in jsonl(f"{base}/stage1_b.jsonl") if r["text"] == "Dioscorides"}
    no, line = find(f"{base}/stage1.md", "| Dioscorides")
    printed = dict(zip(report.ORDER, cells(line)[2:]))
    lines = read(f"{base}/stage1_b.jsonl").split("\n")
    k, w = ({r["item"]: r for r in data[m][part]} for m in data)
    for item in report.ORDER:
        name = f"{label}item {report.NAMES[item]}"
        add(task, finding, name, printed[item], report.cell(k[item]), report.cell(w[item]), f"{base}/stage1.md", no)
        at = next(i for i, x in enumerate(lines, 1) if x and json.loads(x)["text"] == "Dioscorides" and json.loads(x)["item"] == item)
        old = {key: v for key, v in logged[item].items() if key != "secs"}
        stored(task, finding, f"{name}, stored row", old, k[item], w[item], f"{base}/stage1_b.jsonl", at)


def verdicts(part, replaced):
    """T389's verdict table and each item's verdict, with the Dioscorides rows replaced."""
    base = ARMS[part]
    seen = {}
    for name in ("stage1_a", "stage1_b", "stage2_a", "stage2_b"):
        for r in jsonl(f"{base}/{name}.jsonl"):
            seen[(r["stage"], r["text"], r["item"])] = r
    for r in replaced or []:
        seen[(r["stage"], r["text"], r["item"])] = r
    text, out = report.verdicts(list(seen.values()))
    return text, out


def t677(data):
    k, w = (data[m]["t677"] for m in data)
    gate = next(r for r in json.loads(read("t677/gate.json")) if r["name"] == "Dioscorides")
    saved = json.loads(read("t677/scores.json"))
    score = next(r for r in saved["texts"] if r["name"] == "Dioscorides")
    no, _ = find("t677/gate.md", "| Dioscorides")
    for name, get in (("paragraphs", lambda g: g["paragraphs"]), ("lines", lambda g: g["lines"]),
                      ("eligible pairs", lambda g: len(g["pairs"])), ("found 16/20 or more", lambda g: g["powered"]),
                      ("gate passed", lambda g: g["passed"]), ("clean shuffles with no call", lambda g: g["clean_calls"].count(0)),
                      ("calls in 20 shuffles", lambda g: sum(g["clean_calls"])), ("classes", lambda g: " ".join(g["classes"]))):
        add("T677", "F767", name, get(gate), get(k["gate"]), get(w["gate"]), "t677/gate.md", no)
    no, _ = find("t677/scores.md", "| Dioscorides")
    for name in ("excess", "short", "displaced"):
        add("T677", "F767", f"{name} pairs", score[name], k["score"][name], w["score"][name], "t677/scores.md", no)
    no, _ = find("t677/scores.md", "| Dioscorides", "## Same-opening")
    for lang in "AB":
        add("T677", "F767", f"same-opening O/E {lang}", f"{saved['same_opening']['Dioscorides'][lang]:.3f}",
            f"{k['same_opening'][lang]:.3f}", f"{w['same_opening'][lang]:.3f}", "t677/scores.md", no)

    def section(text):
        return text.split("## Dioscorides\n", 1)[1].split("\n## ")[0].strip()
    old = section(read("t677/tables.md"))
    no, _ = find("t677/tables.md", "## Dioscorides")
    stored("T677", "F767", "pair table", old, section("## Dioscorides\n" + k["score"]["table"].split("## Dioscorides\n", 1)[1]),
           section("## Dioscorides\n" + w["score"]["table"].split("## Dioscorides\n", 1)[1]), "t677/tables.md", no)


def replays(data):
    base = "t1000/replay"
    lines = read(f"{base}/stage1_b.jsonl").split("\n")
    k, w = ({r["item"]: r for r in data[m]["t389"]} for m in data)
    for at, x in enumerate(lines, 1):
        if x and (r := json.loads(x))["text"] == "Dioscorides":
            del r["secs"]
            stored("T1000", "F1148", f"replayed row, item {r['item']}", r, k[r["item"]], w[r["item"]], f"{base}/stage1_b.jsonl", at)
    k, w = (data[m]["t677"] for m in data)

    def gate_line(d):
        g = d["gate"]
        return [g["paragraphs"], g["lines"], len(g["pairs"]), g["powered"], "pass" if g["passed"] else "set aside",
                f"{g['clean_calls'].count(0)}/20", sum(g["clean_calls"])]

    no, line = find("t1095/replay/gate.md", "| Dioscorides")
    add("T1095", "F1220", "replayed gate row", " ".join(cells(line)[2:]), " ".join(map(str, gate_line(k))),
        " ".join(map(str, gate_line(w))), "t1095/replay/gate.md", no)
    no, line = find("t1095/replay/scores.md", "| Dioscorides")
    add("T1095", "F1220", "replayed score row", " ".join(cells(line)[2:]),
        *(" ".join(str(d["score"][x]) for x in ("eligible", "excess", "short", "displaced")) for d in (k, w)),
        "t1095/replay/scores.md", no)


def t1266(data):
    k, w = (data[m]["t1266"] for m in data)
    exact = json.loads(read("t1266/exact.json"))
    draws = json.loads(read("t1266/draws.json"))
    old = next(r for r in exact["rows"] if r["name"] == "Dioscorides")
    drawn = next(r for r in draws["rows"] if r["name"] == "Dioscorides")
    no = next(i for i, x in enumerate(read("t1266/exact.json").split("\n"), 1) if '"name": "Dioscorides"' in x)
    for name in ("paragraphs", "lines", "eligible", "excess", "short", "displaced"):
        add("T1266", "F1382", name, old[name], k["exact"][name], w["exact"][name], "t1266/exact.json", no)
    add("T1266", "F1382", "classes", *(" ".join(x["classes"]) for x in (old, k["exact"], w["exact"])), "t1266/exact.json", no)
    stored("T1266", "F1382", "pair rows", old["pairs"], k["exact"]["pairs"], w["exact"]["pairs"], "t1266/exact.json", no)
    stored("T1266", "F1382", "same-opening O/E", exact["same_opening"]["Dioscorides"], k["same_opening"], w["same_opening"],
           "t1266/exact.json", no)
    no = next(i for i, x in enumerate(read("t1266/draws.json").split("\n"), 1) if '"name": "Dioscorides"' in x)
    for name, get in (("found centre", lambda d: f"{d['found_centre']:.2f}"), ("quiet shuffles", lambda d: d["quiet"]),
                      ("calls", lambda d: d["calls"])):
        add("T1266", "F1382", name, get(drawn), get(k["draws"]), get(w["draws"]), "t1266/draws.json", no)
    stored("T1266", "F1382", "draw row", drawn, k["draws"], w["draws"], "t1266/draws.json", no)


def rest(data):
    for task, finding, part in (("T834", "F927", "t834"), ("T843", "F931", "t843")):
        rel = f"{part}/controls.csv"
        no, line = find(rel, "dios,")
        old = line.split(",")
        k, w = (data[m][part] for m in data)
        add(task, finding, "paragraphs", old[1], k["paragraphs"], w["paragraphs"], rel, no)
        add(task, finding, "rho", old[2], f"{k['rho']:.4f}", f"{w['rho']:.4f}", rel, no)
        add(task, finding, "p (10,000 draws)", old[3], f"{k['p']:.4f}", f"{w['p']:.4f}", rel, no)
    k, w = (data[m]["t1373"] for m in data)
    for key in ("Dioscorides.count", "Dioscorides.raw"):
        no, line = find("t1373/blind.csv", key + ",")
        add("T1373", "F1459", f"blind {key}", line.split(",")[1], k[key], w[key], "t1373/blind.csv", no)


def pct(s): return float(s.rstrip("%"))


def recount_agrees(d):
    """(exact values agree, draw-based values within 3 standard errors) between the T1266 and T677 reruns."""
    r, x = d["t1266"], d["t677"]
    exact = all(r["exact"][n] == x["score"][n] for n in ("eligible", "excess", "short", "displaced"))
    exact &= r["exact"]["paragraphs"] == x["gate"]["paragraphs"] and r["exact"]["lines"] == x["gate"]["lines"]
    exact &= r["exact"]["classes"] == x["gate"]["classes"]
    exact &= all(f"{r['same_opening'][n]:.6f}" == f"{x['same_opening'][n]:.6f}" for n in "AB")
    d, clean = r["draws"], x["gate"]["clean_calls"]
    drawn = all(abs(a - d[c]) <= 3 * d[s] + 1e-9 for a, c, s in (
        (x["gate"]["powered"], "found_centre", "found_sd"), (clean.count(0), "clean_centre", "clean_sd"),
        (sum(clean), "calls_centre", "calls_sd")))
    return exact, drawn


def judge(data):
    """task -> (logged call, call without notes) by each task's test in plan.md."""
    value = {(r[0], r[2]): r[5] for r in rows}
    out = {}
    inband = .89 <= float(value["T048", "next word repeats"]) <= 1.60 and 1.00 <= float(value["T048", "next word one-off"]) <= 1.70
    out["T048"] = ("refuted", "supported" if inband else "refuted")
    out["T055"] = ("refuted", "supported" if pct(value["T055", "relative within 10 (excess)"]) >= 2 else "refuted")
    voynich = float(cells(find("t078.md", "| Voynich herbal")[1])[4])
    control = float(value["T078", "ratio"]) >= 2
    out["T078"] = ("control-failed", "control-failed" if not control else "supported" if voynich >= 2 else "refuted")

    logged, kept, without = {}, {}, {}
    for part in ARMS:
        old_text, logged[part] = verdicts(part, None)
        assert old_text in read(f"{ARMS[part]}/verdicts.md"), f"{part}: logged verdicts not rebuilt"
        kept[part] = verdicts(part, data["kept"][part])[1]
        without[part] = verdicts(part, data["without"][part])[1]

    def calls(v):
        generic = [i for i, d in v.items() if d["verdict"] == "generic"]
        other = [f"{i} {d['verdict']}" for i, d in v.items() if d["verdict"] not in ("generic", "Voynich-specific")]
        specific = sum(d["verdict"] == "Voynich-specific" for d in v.values())
        return "; ".join([f"supported: {specific} Voynich-specific", f"items {' and '.join(generic)} generic", *other])
    for task, part, name in (("T389", "t389", "T389"), ("T821", "zl", "ZL"), ("T821", "it2a", "IT2a")):
        finding = "F454 F455" if task == "T389" else "F979"
        for item in report.ORDER:
            a, k, b = logged[part][item], kept[part][item], without[part][item]
            label = f"{name} item {item}: " if task == "T821" else f"item {item}: "
            add(task, finding, label + "panel positive", *(f"{d['pos']}/{d['n']}" for d in (a, k, b)), f"{ARMS[part]}/verdicts.md",
                find(f"{ARMS[part]}/verdicts.md", f"| {report.NAMES[item]}")[0])
            add(task, finding, label + "verdict", a["verdict"], k["verdict"], b["verdict"], f"{ARMS[part]}/verdicts.md",
                find(f"{ARMS[part]}/verdicts.md", f"| {report.NAMES[item]}")[0])

    def same(part): return all(logged[part][i]["verdict"] == without[part][i]["verdict"] for i in report.ORDER)
    out["T389"] = (calls(logged["t389"]), calls(without["t389"]))
    holds = all(without["zl"][i]["verdict"] == without["it2a"][i]["verdict"] for i in report.ORDER)
    out["T821"] = ("supported (F454 holds)", "supported (F454 holds)" if holds and same("zl") and same("it2a") else "F454 differs")

    gate, score = data["without"]["t677"]["gate"], data["without"]["t677"]["score"]
    specific = not gate["passed"] or score["excess"] < 3
    out["T677"] = ("supported", "supported" if specific else "mixed")

    for task in ("T834", "T843"):
        passes = float(value[task, "rho"]) <= -.15 and float(value[task, "p (10,000 draws)"]) <= .05
        call = "undecided" if task == "T834" else "supported"
        out[task] = (call, call if passes else "control-failed")

    # a replay compares two runs of one code on one text, so the footnote choice cannot separate them
    out["T1000"] = out["T1095"] = ("supported", "supported")

    agreed = {mode: recount_agrees(data[mode]) for mode in data}
    for i, name in enumerate(("exact", "draws")):
        add("T1266", "F1382", f"recount against T677 rerun, {name}", "agree",
            *("agree" if agreed[m][i] else "differ" for m in ("kept", "without")), "t1266/README.md", 3)
    out["T1266"] = ("supported", "supported" if all(agreed["without"]) else "refuted")
    used = [x for x in read("t1373/checks.csv").split("\n") if x.startswith(("Dioscorides.", "F150.Dioscorides"))]
    assert used and all(",830," not in x and ",53.5%," not in x for x in used)
    out["T1373"] = ("supported", "supported")
    return out


def main(work, out):
    work, out = Path(work).resolve(), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    env = dict(PYTHONHASHSEED="0")
    data = {"kept": {}, "without": {}}
    for mode in data:
        for part in PARTS:
            print(mode, part, flush=True)
            subprocess.run([sys.executable, "-s", "-P", "-B", str(ROOT / "scripts/t1445_wrap.py"), mode, part, str(work)],
                           env=env, check=True, stderr=subprocess.DEVNULL if part in ("t389", "zl", "it2a") else None)
            data[mode][part] = json.loads((work / mode / f"{part}.json").read_text(encoding="utf-8"))
        (out / f"{mode}.json").write_text(json.dumps(data[mode], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    simple(data)
    panel_rows("T389", "F454 F455", data, "t389", "")
    panel_rows("T821", "F979", data, "zl", "ZL ")
    panel_rows("T821", "F979", data, "it2a", "IT2a ")
    t677(data)
    replays(data)
    t1266(data)
    rest(data)
    calls = judge(data)

    order = ["T048", "T055", "T078", "T389", "T677", "T821", "T834", "T843", "T1000", "T1095", "T1266", "T1373"]
    rows.sort(key=lambda r: order.index(r[0]))
    failed = {r[0] for r in rows if r[3] != r[4]}
    with open(out / "audit.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("task finding value logged kept without call_logged call_without changed".split())
        for r in rows:
            logged, without = calls[r[0]]
            changed = "undecided" if r[0] in failed else "yes" if logged != without else "no"
            w.writerow([*r[:6], logged, without, changed])
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("task value file:line logged kept result".split())
        w.writerows([r[0], r[2], r[6], r[3], r[4], "pass" if r[3] == r[4] else "FAIL"] for r in rows)
    for task in order:
        mine = [r for r in rows if r[0] == task]
        print(f"{task}: {sum(r[3] == r[4] for r in mine)}/{len(mine)} reproduced, {sum(r[4] != r[5] for r in mine)} moved, "
              f"changed {task not in failed and calls[task][0] != calls[task][1]}")


if __name__ == "__main__":
    main(*sys.argv[1:])
