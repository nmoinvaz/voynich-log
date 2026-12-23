"""T1539: compare T641's logged values with the recount. Usage: t1539_checks.py OUTDIR"""

import csv
import json
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
README = "results/t641/README.md"
TABLES = "results/t641/t641.md"
T632 = "results/t632/t632.md"
IDS = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "F1", "F2", "B1", "B2", "B3"]
LATIN = {"L1", "L2", "L3", "L4", "L5", "L6", "L7", "B3"}


def lines_of(path):
    return (REPO / path).read_text().splitlines()


def locate(path, pattern):
    for number, line in enumerate(lines_of(path), 1):
        found = re.search(pattern, line)
        if found:
            return found, f"{path}:{number}"
    raise ValueError(f"{pattern} not in {path}")


def draw_tolerance(hits, own, n):
    """Allowed difference in counts between two runs of n draws."""
    if 0 < hits < n and 0 < own < n:
        a, b = hits / n, own / n
        variance = a * (1 - a) / n + b * (1 - b) / n
    else:
        pooled = (hits + own + 1) / (2 * n + 2)
        variance = 2 * pooled * (1 - pooled) / n
    return 4 * math.sqrt(variance) * n + 0.5


def exact(printed, value):
    """(tolerance, pass) for a printed value against a computed one."""
    text = str(printed).replace(",", "").rstrip("%")
    if value is None or not re.fullmatch(r"[+-]?\d+(\.\d+)?", text):
        return "exact", str(printed) == ("—" if value is None else str(value))
    if "." not in text:
        return "exact", float(text) == value
    half = 0.5 * 10 ** -len(text.split(".")[1])
    return f"{half:g}", abs(float(text) - value) <= half + 1e-12


def show(value, printed):
    if value is None:
        return "—"
    if isinstance(value, float):
        text = str(printed).rstrip("%")
        places = len(text.split(".")[1]) if "." in text else 0
        return f"{value:.{places + 2}f}"
    return str(value)


def gates(rows):
    return [i for i in IDS if rows[i]["gate"]["flags"] > 1 or rows[i]["gate"]["found"] < 18]


def specs():
    """(name, printed, source, value getter, draw count or None)."""
    out = []

    def add(name, printed, source, get, n=None):
        out.append((name, printed, source, get, n))

    def total(key):
        return lambda r: sum(r["manuscripts"][i][key] for i in IDS)

    def five(r):
        return gates(r["manuscripts"])

    def best(r, pick):
        return pick(r["manuscripts"][i]["gate"]["best_low_z"] for i in five(r))

    def percent(r, pick):
        return pick(r["manuscripts"][i]["removed_percent"] for i in IDS)

    def pooled(r):
        lost = sum(r["manuscripts"][i]["removed"] for i in IDS)
        return 100 * lost / sum(r["manuscripts"][i]["lines"] - r["manuscripts"][i]["first"] for i in IDS)

    def flagged(r):
        return sum(r["manuscripts"][i]["gate"]["flags"] for i in IDS)

    def recovering(r):
        return sum(r["manuscripts"][i]["gate"]["found"] == 20 for i in IDS)

    infeasible = lambda r: sum(r["manuscripts"][i]["gate"]["low"] is None for i in IDS)

    # F721
    row, source = locate("findings.csv", r'^F721,T641,.*?,control-failed,')
    text = lines_of("findings.csv")[int(source.split(":")[1]) - 1]

    def f721(name, pattern, get, n=None):
        found = re.search(pattern, text)
        if not found:
            raise ValueError(f"F721 lacks {pattern}")
        add("F721 " + name, found[1], source, get, n)

    f721("manuscripts", r"in 5 of (\d+) dated", lambda r: len(r["manuscripts"]))
    f721("manuscripts without a feasible shortage", r"in (\d+) of 12 dated", infeasible)
    f721("physical lines", r"\(([\d,]+) lines", total("lines"))
    f721("Latin manuscripts", r"(\d+) manuscripts in Latin", lambda r: len(LATIN & set(r["manuscripts"])))
    f721("best reachable z, smallest of the five", r"in the five ([\d.]+)-", lambda r: best(r, min))
    f721("best reachable z, largest of the five", r"in the five [\d.]+-([\d.]+)", lambda r: best(r, max))
    f721("fewest later lines among the five", r"all with (\d+)-\d+ later",
         lambda r: min(r["manuscripts"][i]["later_kept"] for i in five(r)))
    f721("most later lines among the five", r"all with \d+-(\d+) later",
         lambda r: max(r["manuscripts"][i]["later_kept"] for i in five(r)))
    f721("set aside percent", r"([\d.]+)% of later lines", pooled)
    f721("set aside percent, lowest", r"\(([\d.]+)-[\d.]+% by", lambda r: percent(r, min))
    f721("set aside percent, highest", r"\([\d.]+-([\d.]+)% by", lambda r: percent(r, max))
    f721("shuffles flagged of 240", r"word shuffles flagged (\d+) of 240", flagged, 240)
    f721("plants found of 20, fewest in the other seven", r"found (\d+)/20",
         lambda r: min(r["manuscripts"][i]["gate"]["found"] for i in IDS if i not in five(r)), 20)

    # README
    for name, pattern, get, n in (
        ("Prose manuscripts", r"\| Prose manuscripts \| (\d+)", lambda r: len(r["manuscripts"]), None),
        ("Latin manuscripts", r"\| Latin manuscripts \| (\d+)", lambda r: len(LATIN & set(r["manuscripts"])), None),
        ("Physical text lines", r"\| Physical text lines \| ([\d,]+)", total("lines"), None),
        ("Shuffles flagged", r"shuffles flagged \| (\d+) / 240", flagged, 240),
        ("Witnesses recovering every plant", r"every plant \| (\d+)", recovering, None),
        ("Witnesses with no feasible shortage", r"feasible shortage \| (\d+)", infeasible, None),
        ("Block or paragraph starts", r"starts set apart \| ([\d,]+)", total("first"), None),
        ("Remaining lines", r"before filtering \| ([\d,]+)",
         lambda r: total("lines")(r) - total("first")(r), None),
        ("Explicit split mark", r"preceding line end \| ([\d,]+)", total("marked"), None),
        ("Joined word", r"reference vocabulary \| ([\d,]+)", total("joined"), None),
        ("Unattested initial", r"unpunctuated line \| ([\d,]+)", total("rare"), None),
        ("Lines left without a token", r"without a token \| ([\d,]+)", total("empty"), None),
        ("Later lines for controls", r"available for controls \| ([\d,]+)", total("later_kept"), None),
        ("Excluded percent", r"excluded ([\d.]+)% of later", pooled, None),
        ("Excluded percent, lowest", r"from ([\d.]+)% to [\d.]+%", lambda r: percent(r, min), None),
    ):
        found, source = locate(README, pattern)
        add("README " + name, found[1], source, get, n)
    found, source = locate(README, r"to ([\d.]+)% across")
    add("README Excluded percent, highest", found[1], source, lambda r: percent(r, max))

    # t641.md
    for number, line in enumerate(lines_of(TABLES), 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or cells[0] not in IDS:
            continue
        source, ident = f"{TABLES}:{number}", cells[0]
        if "%" in line:
            keys = ["lines", "first", "marked", "joined", "rare", "removed_percent", "empty", "later_kept"]
            for key, printed in zip(keys, cells[1:], strict=True):
                add(f"{ident} {key}", printed, source, lambda r, i=ident, k=key: r["manuscripts"][i][k])
        else:
            keys = ["eligible", "low_options", "high_options", "best_low_z", "low", "high", "flags", "found"]
            for key, printed in zip(keys, cells[1:], strict=True):
                draws = 20 if key in ("flags", "found") else None
                add(f"{ident} {key}", printed.split("/")[0], source,
                    lambda r, i=ident, k=key: r["manuscripts"][i]["gate"][k], draws)
    found, source = locate(TABLES, r"Controls failed for (.*)\.$")
    add("manuscripts failing the gate", found[1], source, lambda r: ", ".join(five(r)))

    # T632 rows
    for number, line in enumerate(lines_of(T632), 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 8 or cells[3] not in ("ZL3b", "IT2a"):
            continue
        section, group, initial, reading, ratio, share, null, z = cells
        opened, total_words = ratio.split("/")

        def get(r, key, name=reading, s=section, g=group, c=initial):
            return next(x[key] for x in r["voynich"][name]
                        if (x["section"], x["lines"], x["initial"]) == (s, g, c))

        for key, printed in (("open", opened), ("total", total_words), ("share", share),
                             ("null", null), ("z", z)):
            add(f"T632 {reading} {section} {group} {initial} {key}", printed, f"{T632}:{number}",
                lambda r, k=key, f=get: f(r, k))
    return out


def judge(printed, value, n):
    if n is None or (n == 20 and value is None):
        return exact(printed, value)
    hits = int(str(printed).replace(",", ""))
    tolerance = draw_tolerance(hits, value, n)
    return f"{tolerance:.2f}", abs(hits - value) <= tolerance


S = "scripts/t641_ordinary.py"
UNSTATED = {
    "any_punctuation": (f"{S}:60", "terminal punctuation is any Unicode P category, Tironian ⁊ included",
                        "only . ; : ! ? ·"),
    "not_sign": (f"{S}:56", "¬ also marks a split word", "hyphens and = only"),
    "two_pilcrows": (f"{S}:52", "pilcrows are ¶ and ⁋", "¶ ⁋ ⸿"),
    "casefold_first": (f"{S}:27", "case fold before decomposing", "decompose, then case fold"),
    "rng_sample": (f"{S}:177", "each line is shuffled with Random.sample", "Random.shuffle on a copy"),
    "skip_fros": ("scripts/nulls_hapax_confirm.py:20", "the T632 reader's page pattern drops fRos",
                  "fRos read as section B"),
    "drop_wordless_start": ("scripts/t325_oddity_screen.py:29",
                            "a paragraph mark on a line with no readable word is lost",
                            "the mark carries to the next line"),
}


def without(judged, changes):
    """The judged result with one convention's cells put back."""
    result = json.loads(json.dumps(judged))
    for key, (value, _) in changes.items():
        parts = key.split(".")
        if parts[0] in ("ZL3b", "IT2a"):
            name, section, group, initial, field = parts
            row = next(x for x in result["voynich"][name]
                       if (x["section"], x["lines"], x["initial"]) == (section, group, initial))
            row[field] = value
        else:
            ident, field = parts
            row = result["manuscripts"][ident]
            (row if field in row else row["gate"])[field] = value
    return result


def unstated(out, judged, checks):
    ablation = json.loads((out / "unstated.json").read_text())
    with open(out / "unstated.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "code", "code_does", "plan_did", "cells_changed",
                         "t641_checks_failing_without_it"])
        for name, (source, does, plan) in UNSTATED.items():
            other = without(judged, ablation[name])
            failing = sum(not judge(printed, get(other), n)[1] for _, printed, _, get, n in checks)
            base = sum(not judge(printed, get(judged), n)[1] for _, printed, _, get, n in checks)
            writer.writerow([name, source, does, plan, len(ablation[name]), failing - base])


def main():
    out = Path(sys.argv[1])
    judged = json.loads((out / "recount.json").read_text())
    blind = json.loads((out / "blind.json").read_text())
    rows = []
    checks = specs()
    unstated(out, judged, checks)
    for name, printed, source, get, n in checks:
        value, first = get(judged), get(blind)
        tolerance, passed = judge(printed, value, n)
        rows.append([name, printed, show(value, printed), tolerance, "yes" if passed else "no",
                     show(first, printed), "yes" if judge(printed, first, n)[1] else "no", source])
    with open(out / "checks.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "t641", "recount", "tolerance", "pass", "blind", "blind_pass", "source"])
        writer.writerows(rows)
    failed = [r for r in rows if r[4] == "no"]
    print(f"{len(rows)} checks, {len(rows) - len(failed)} pass, {len(failed)} fail; "
          f"blind: {sum(r[6] == 'no' for r in rows)} fail")
    for r in failed:
        print(f"FAIL {r[0]}: logged {r[1]}, recount {r[2]} ({r[7]})")


if __name__ == "__main__":
    main()
