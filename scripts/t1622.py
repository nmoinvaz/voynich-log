"""T1622: does a grille moved over one table make the line drift? Method: results/t1622/plan.md.

Usage: t1622.py check | time DL | control DL | measure DL reset|flow | score DL  [--out DIR]
"""
import hashlib
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1607  # noqa: E402
import t463_slots  # noqa: E402

t1600 = t1607.t1600

ROWS, COLUMNS, SEED, TABLES, CONTROLS = 40, 13, 1622, 200, 20
RIGHT = range(6, COLUMNS)
GLYPHS = t1600.GLYPH_PAIRS
EVA = {"S": "sh", "C": "ch", "K": "ckh", "P": "cph", "T": "cth", "F": "cfh", "B": "eee", "E": "ee", "U": "iii", "J": "ii"}
HASHES = {
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "scripts/t1607.py": "b32b4d71cb319054b20b289ed5279a7c9cf6f1b4ff5bb20ead21ae61df0332d2",
    "scripts/t463_slots.py": "cf0a05bb4661279e9d626da9b46d12e9844ff69d4a8bb5b090f1111fbf54f26e",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t442/t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
}
GC2A = "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def split(word):
    """(beginning, middle, end) of an EVA word that fills Zattera's slots in one pass, else None."""
    rest = t463_slots.eva_to_slot(word)
    if not rest:
        return None
    parts = ["", "", ""]
    for i, slot in enumerate(t463_slots.SLOTS):
        for unit in slot:
            if rest.startswith(unit):
                parts[0 if i < 3 else 1 if i < 7 else 2] += unit
                rest = rest[1:]
                break
    if rest:
        return None
    return tuple("".join(EVA.get(c, c) for c in part) for part in parts)


def currier_b(dl):
    for name, want in HASHES.items():
        if sha256(ROOT / name) != want:
            raise ValueError(f"{name} differs from the plan")
    if sha256(Path(dl) / "ivtff" / "GC2a-n.txt") != GC2A:
        raise ValueError("GC2a differs from the plan")
    return [line for line in t1600.read(dl, "GC2a") if line[0] == "B"]


def pools_of(lines):
    """One beginning, middle and end per token that splits, in file order."""
    splits = [s for _, _, words in lines for w in words for s in [split(w)] if s]
    return [[s[i] for s in splits] for i in range(3)]


def draw_table(pools, rnd):
    def cell():
        while True:
            parts = tuple(rnd.choice(pool) for pool in pools)
            if any(parts):
                return parts
    return [[cell() for _ in range(COLUMNS)] for _ in range(ROWS)]


def place_ch_right(table, rnd):
    """Each row's cells with a ch middle move to random columns of the right half."""
    out = []
    for row in table:
        ch = [c for c in row if c[1].startswith("ch")]
        other = [c for c in row if not c[1].startswith("ch")]
        rnd.shuffle(ch)
        rnd.shuffle(other)
        spots = rnd.sample(list(RIGHT), min(len(ch), len(RIGHT)))
        spots += [i for i in range(RIGHT.start - 1, -1, -1)][:len(ch) - len(spots)]
        new = [None] * COLUMNS
        for i, c in zip(spots, ch):
            new[i] = c
        rest = iter(other)
        out.append([c if c is not None else next(rest) for c in new])
    return out


def generate(table, template, variant):
    words = [["".join(c) for c in row] for row in table]
    out, n = [], 0
    for k, (lang, hand, source) in enumerate(template):
        if variant == "reset":
            line = [words[k % ROWS][i % COLUMNS] for i in range(len(source))]
        else:
            line = [words[(n + i) // COLUMNS % ROWS][(n + i) % COLUMNS] for i in range(len(source))]
            n += len(source)
        out.append((lang, hand, line))
    return out


def shuffled_within(lines, rnd):
    out = []
    for lang, hand, words in lines:
        mid = words[1:-1]
        rnd.shuffle(mid)
        out.append((lang, hand, [words[0], *mid, words[-1]]))
    return out


def measure(lines, glyphs=GLYPHS):
    """T1607's measure of one text: its own twin lists, null and pass rule."""
    every = t1600.twins(t1600.mid_counts(lines))
    lists = {g: every[g] for g in glyphs}
    null = t1600.nulls(lines, lists, {"all": (None, None)})
    sums = t1600.totals(lines)
    out = {}
    for g in glyphs:
        judged = t1600.judge(lists[g], sums, null["all", g]) if lists[g] else None
        row = {"twins": len(lists[g]), "pass": False}
        if judged:
            row.update({k: judged[k] for k in ("D", "q99", "strata", "pairs", "ahead", "p", "checks")})
            row["pass"] = judged["pass"] and len(lists[g]) >= t1600.MIN_PAIRS
        out[g] = row
    return out


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def quantile(values, q):
    values = sorted(values)
    return values[round(q * (len(values) - 1))]


def run_control(dl, out):
    template = currier_b(dl)
    pools = pools_of(template)
    tokens = sum(len(words) for _, _, words in template)
    data = {"lines": len(template), "words": tokens, "splitting_tokens": len(pools[0]),
            "planted": [], "shuffled": []}
    for k in range(CONTROLS):
        rnd = random.Random(f"{SEED}:control:{k}")
        table = place_ch_right(draw_table(pools, rnd), rnd)
        text = generate(table, template, "reset")
        data["planted"].append(measure(text, ("ch",))["ch"])
        data["shuffled"].append(measure(shuffled_within(text, random.Random(f"{SEED}:negative:{k}")), ("ch",))["ch"])
    planted = sum(r["pass"] for r in data["planted"])
    shuffled = sum(r["pass"] for r in data["shuffled"])
    data["planted_passes"], data["shuffled_passes"] = planted, shuffled
    data["gate"] = planted >= 18 and shuffled <= 1
    dump(out, "control.json", data)
    md = ["# T1622 control", "", f"{data['lines']:,} Currier B lines, {tokens:,} words; "
          f"{data['splitting_tokens']:,} split into three parts.", "",
          f"Planted tables passing ch/sh under reset: {planted} of {CONTROLS} (bar at least 18).",
          f"Same texts shuffled within each line: {shuffled} of {CONTROLS} (bar at most 1).",
          f"Gate: {'passes' if data['gate'] else '**control-failed**'}.", "",
          "| Table | Arm | Twins | D | Null q99 | Strata | Ahead | Passes |", "|---:|---|---:|---:|---:|---:|---:|---|"]
    for k in range(CONTROLS):
        for arm in ("planted", "shuffled"):
            r = data[arm][k]
            rest = (f"{t1600.fmt(r['D'])} | {t1600.fmt(r['q99'])} | {t1600.fmt(r['strata'])} | {r['ahead']}/{r['pairs']}"
                    if "D" in r else "- | - | - | -")
            md.append(f"| {k} | {arm} | {r['twins']} | {rest} | {'yes' if r['pass'] else 'no'} |")
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def run_measure(dl, out, variant):
    if not json.loads((out / "control.json").read_text())["gate"]:
        raise SystemExit("control-failed: the manuscript comparison is not scored")
    template = currier_b(dl)
    pools = pools_of(template)
    rows = []
    for k in range(TABLES):
        table = draw_table(pools, random.Random(f"{SEED}:table:{k}"))
        rows.append(measure(generate(table, template, variant)))
    dump(out, f"{variant}.json", rows)


def summary(rows):
    out = {"tables": len(rows),
           "all_pass": sum(all(r[g]["pass"] for g in GLYPHS) for r in rows),
           "all_signs": sum(all(r[g].get("D", 0) > 0 for g in GLYPHS) for r in rows),
           "enough_twins": sum(all(r[g]["twins"] >= t1600.MIN_PAIRS for g in GLYPHS) for r in rows),
           "pairs": {}}
    for g in GLYPHS:
        d = [r[g]["D"] for r in rows if "D" in r[g]]
        out["pairs"][g] = {"measured": len(d), "enough_twins": sum(r[g]["twins"] >= t1600.MIN_PAIRS for r in rows),
                           "passes": sum(r[g]["pass"] for r in rows), "positive": sum(v > 0 for v in d),
                           "median_twins": quantile([r[g]["twins"] for r in rows], 0.5),
                           "median_q99": quantile([r[g]["q99"] for r in rows if "q99" in r[g]], 0.5),
                           "D": {str(q): quantile(d, q) for q in (0, 0.05, 0.25, 0.5, 0.75, 0.95, 1)}}
    return out


def verdict(gate, reset):
    if not gate:
        return "control-failed"
    if 10 * reset["all_pass"] >= reset["tables"]:
        return "supported"
    if 2 * reset["enough_twins"] < reset["tables"]:
        return "undecided"
    return "refuted" if 100 * reset["all_pass"] < reset["tables"] else "mixed"


def run_score(dl, out):
    gate = json.loads((out / "control.json").read_text())["gate"]
    observed = json.loads((ROOT / "results" / "t1607" / "score.json").read_text())["GC2a"]
    data = {v: summary(json.loads((out / f"{v}.json").read_text())) for v in ("reset", "flow")}
    for v in ("reset", "flow"):
        rows = json.loads((out / f"{v}.json").read_text())
        for g in GLYPHS:
            data[v]["pairs"][g]["at_B_size"] = sum(r[g].get("D", 0) >= observed["Currier B"][g]["D"] for r in rows)
    data["observed"] = {k: {g: observed[k][g]["D"] for g in GLYPHS} for k in ("all", "Currier B")}
    data["verdict"] = verdict(gate, data["reset"])
    dump(out, "score.json", data)
    md = ["# T1622 score", "", f"Verdict: **{data['verdict']}**.", "",
          "| Variant | Tables | All three pass | All three signs positive | 5+ twins for all three |",
          "|---|---:|---:|---:|---:|"]
    md += [f"| {v} | {s['tables']} | {s['all_pass']} | {s['all_signs']} | {s['enough_twins']} |"
           for v, s in ((v, data[v]) for v in ("reset", "flow"))]
    md += ["", "| Variant | Pair | Passes | D above 0 | D at or above GC2a B | Median twins | Median q99 "
           "| D min | 5% | 25% | 50% | 75% | 95% | max |", "|---|---|" + "---:|" * 12]
    for v in ("reset", "flow"):
        for g in GLYPHS:
            p = data[v]["pairs"][g]
            md.append(f"| {v} | {t1600.LABEL[g]} | {p['passes']} | {p['positive']} | {p['at_B_size']} | "
                      f"{p['median_twins']} | {t1600.fmt(p['median_q99'])} | " +
                      " | ".join(t1600.fmt(x) for x in p["D"].values()) + " |")
    (out / "score.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def check():
    assert split("daiin") == ("d", "", "aiin") and split("qokeedy") == ("qo", "kee", "dy")
    assert split("dy") == ("dy", "", "")
    assert split("chedy") == ("", "che", "dy") and split("shol") == ("", "sh", "ol")
    assert split("otchdy") == ("o", "tch", "dy") and split("ckhy") == ("", "ckh", "y")
    assert split("chch") is None and split("c") is None and split("") is None
    pools = [["", "o", "qo"], ["ch", "sh", "k", ""], ["y", "ol", ""]]
    table = draw_table(pools, random.Random(1))
    assert len(table) == ROWS and all(len(r) == COLUMNS and all("".join(c) for c in r) for r in table)
    assert table == draw_table(pools, random.Random(1))
    moved = place_ch_right(table, random.Random(2))
    for before, after in zip(table, moved):
        assert sorted(before) == sorted(after)
        ch = [i for i, c in enumerate(after) if c[1] == "ch"]
        assert len([i for i in ch if i in RIGHT]) == min(len(ch), len(RIGHT))
    crowded = place_ch_right([[("", "ch", "y")] * 9 + [("", "k", "y")] * 4], random.Random(3))[0]
    assert [i for i, c in enumerate(crowded) if c[1] == "ch"] == list(range(4, 13))
    grid = [[(f"{r}.{c}", "", "") for c in range(COLUMNS)] for r in range(ROWS)]
    template = [("B", "2", [""] * 15), ("B", "2", [""] * 4)]
    reset = generate(grid, template, "reset")
    assert reset[0][2][12:] == ["0.12", "0.0", "0.1"] and reset[1][2][0] == "1.0"
    flow = generate(grid, template, "flow")
    assert flow[0][2][13:] == ["1.0", "1.1"] and flow[1][2][0] == "1.2"
    row = {"tables": 200, "enough_twins": 200, "all_pass": 20}
    assert verdict(True, row) == "supported" and verdict(False, row) == "control-failed"
    assert [verdict(True, dict(row, all_pass=n)) for n in (19, 2, 1)] == ["mixed", "mixed", "refuted"]
    assert verdict(True, dict(row, all_pass=1, enough_twins=99)) == "undecided"
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1622"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args[:2]
    out.mkdir(parents=True, exist_ok=True)
    if phase == "time":
        template = currier_b(dl)
        pools = pools_of(template)
        start = time.time()
        measure(generate(draw_table(pools, random.Random(f"{SEED}:time")), template, "reset"))
        print(f"one table: {time.time() - start:.2f} s")
    elif phase == "measure":
        run_measure(dl, out, args[2])
    else:
        {"control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
