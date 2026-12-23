"""T1619: mid-line drift of every other single-unit substitution. Method: results/t1619/plan.md.

Usage: t1619.py check | pairs DL | control DL | score DL  [--out DIR]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402

SEED, PLANT, ALPHA = 1619, 0.03, 0.01
DECIDING, AS_WRITTEN = 10_000, 1_000
PASS_BAR, FALSE_BAR, MIN_DECIDABLE = 18, 1, 3
SCORED_BY_T1607 = {("ch", "sh"), ("k", "t"), ("ckh", "cth")}
NAMES = ("GC2a", "IT2a")

t1600.FILES["IT2a"] = "IT2a-n.txt"
t1600.SEED = SEED
FAMILY = {}
t1600.family = lambda key, word: word in FAMILY[key]


def classes(counts):
    """'X/Y' -> sorted twin pairs (X word, Y word): frequent types that differ in one unit."""
    frames = {}
    for word, n in counts.items():
        if n < t1600.MIN_TOKENS:
            continue
        units = t1600.GLYPH.findall(word)
        for i, unit in enumerate(units):
            frames.setdefault((tuple(units[:i]), tuple(units[i + 1:])), []).append((unit, word))
    out = {}
    for group in frames.values():
        for x, a in group:
            for y, b in group:
                if x < y and (x, y) not in SCORED_BY_T1607:
                    out.setdefault(f"{x}/{y}", []).append((a, b))
    return {key: sorted(out[key]) for key in sorted(out)}


def eligible(lists):
    return {key: pairs for key, pairs in lists.items() if len(pairs) >= t1600.MIN_PAIRS}


def family_of(pairs):
    return {a for a, _ in pairs} - {b for _, b in pairs}


def two_sided(d, null):
    return (1 + sum(abs(v) >= abs(d) - t1600.EPS for v in null)) / (1 + len(null))


def holm(ps):
    """key -> (adjusted p, rejected) at ALPHA."""
    out, adjusted, m = {}, 0.0, len(ps)
    for i, (p, key) in enumerate(sorted((p, key) for key, p in ps.items())):
        adjusted = max(adjusted, min(1.0, (m - i) * p))
        out[key] = (adjusted, adjusted <= ALPHA + t1600.EPS)
    return out


def verdict(decidable, passed):
    if decidable == 0:
        return "control-failed"
    if decidable < MIN_DECIDABLE:
        return "undecided"
    if 2 * passed >= decidable:
        return "supported"
    return "refuted" if passed == 0 else "mixed"


def stored(out, name):
    data = json.loads((out / "pairs.json").read_text())[name]["classes"]
    return {key: [(a, b) for a, b, _, _ in row["pairs"]] for key, row in data.items() if row["eligible"]}


def run_pairs(dl, out):
    data = {}
    md = ["# T1619 classes and twins", "",
          "Mid-line token counts only; no position is read. A class is eligible with 5 or more twin pairs.",
          "Pairs that T1607 scored (`ch`/`sh`, `k`/`t`, `ckh`/`cth`) are left out.", ""]
    for name in NAMES:
        lines = t1600.read(dl, name)
        counts = t1600.mid_counts(lines)
        lists = classes(counts)
        ok = eligible(lists)
        data[name] = {"lines": len(lines), "mid_tokens": sum(counts.values()),
                      "classes": {key: {"eligible": key in ok,
                                        "pairs": [[a, b, counts[a], counts[b]] for a, b in pairs]}
                                  for key, pairs in lists.items()}}
        md += [f"## {name}", "", f"{len(lines):,} lines, {sum(counts.values()):,} mid-line tokens. "
               f"{len(lists)} classes with a twin pair, {len(ok)} eligible.", "",
               "| Class X/Y | Twin pairs | Twins (X word / Y word, mid-line tokens) |", "|---|---:|---|"]
        md += [f"| `{key}` | {len(pairs)} | " + ", ".join(f"`{a}`/`{b}` {counts[a]}/{counts[b]}" for a, b in pairs)
               + " |" for key, pairs in ok.items()]
        md += ["", "Not eligible: " + (", ".join(f"`{k}` ({len(v)})" for k, v in lists.items() if k not in ok)
                                       or "none") + ".", ""]
    t1600.dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def checked_pairs(dl, out, name):
    lines = t1600.read(dl, name)
    lists = stored(out, name)
    if lists != eligible(classes(t1600.mid_counts(lines))):
        raise ValueError(f"{name}: committed pair lists differ from the loader")
    return lines, lists


def null_of(lines, lists, shuffles):
    t1600.shuffled_totals.__defaults__ = (shuffles,)
    return t1600.nulls(lines, lists, {"all": (None, None)})


def run_control(dl, out):
    lines, lists = checked_pairs(dl, out, "GC2a")
    null, short_null = (null_of(lines, lists, n) for n in (DECIDING, AS_WRITTEN))
    level = ALPHA / len(lists)
    data = {"level": level, "classes": {}}
    for key, pairs in lists.items():
        FAMILY[key] = family_of(pairs)
        values = null["all", key]
        p, mean, short = t1600.calibrate(lines, pairs, key, PLANT)
        row = {"pairs": len(pairs), "p": p, "calibrated_D": mean, "short_of_target": short}
        for arm, move in (("planted", p), ("unplanted", 0.0)):
            draws = []
            for k in range(t1600.DRAWS):
                copy = t1600.copy_of(lines, key, f"{SEED}:{arm}:{key}:{k}", move)
                r = t1600.judge(pairs, t1600.totals(copy), short_null["all", key])
                p2 = two_sided(r["D"], values)
                hit = p2 <= level + t1600.EPS and (arm == "unplanted" or r["D"] > 0)
                draws.append({"D": r["D"], "p2": p2, "pass": hit, "three_part": r["pass"]})
            row[arm] = {"passes": sum(d["pass"] for d in draws), "three_part": sum(d["three_part"] for d in draws),
                        "mean_D": sum(d["D"] for d in draws) / len(draws), "draws": draws}
        for field, count in (("decidable", "passes"), ("decidable_as_written", "three_part")):
            row[field] = row["planted"][count] >= PASS_BAR and row["unplanted"][count] <= FALSE_BAR
        data["classes"][key] = row
        print(f"{key}: planted {row['planted']['passes']}/{row['planted']['three_part']}, "
              f"unplanted {row['unplanted']['passes']}/{row['unplanted']['three_part']}", flush=True)
    t1600.dump(out, "control.json", data)
    md = ["# T1619 control", "",
          f"Copies of GC2a shuffled within each line, planted D +{PLANT:.3f}. Counts are of {t1600.DRAWS} copies. "
          f"Bar: {PASS_BAR} planted, at most {FALSE_BAR} unplanted.", "",
          f"Deciding: two-sided p from {DECIDING:,} shuffles at or below {level:.6f} (.01 over {len(lists)} "
          "eligible classes); a planted copy also needs D above 0. As written: T1607's three-part rule on "
          f"{AS_WRITTEN:,} shuffles.", "",
          "| Class | Twins | Move p | Mean planted D | Planted | Unplanted | Decidable | Planted, as written | "
          "Unplanted, as written | Decidable, as written |", "|---|---:|---:|---:|---:|---:|---|---:|---:|---|"]
    for key, row in data["classes"].items():
        md.append(f"| `{key}` | {row['pairs']} | {row['p']:.4f}{' (short)' if row['short_of_target'] else ''} | "
                  f"{t1600.fmt(row['planted']['mean_D'])} | {row['planted']['passes']} | {row['unplanted']['passes']} | "
                  f"{'yes' if row['decidable'] else 'no'} | {row['planted']['three_part']} | "
                  f"{row['unplanted']['three_part']} | {'yes' if row['decidable_as_written'] else 'no'} |")
    n, m = (sum(row[f] for row in data["classes"].values()) for f in ("decidable", "decidable_as_written"))
    md += ["", f"Decidable classes: {n} of {len(lists)} (as written: {m})."]
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def score_classes(lines, lists, shuffles):
    if not lists:
        return {}
    null = null_of(lines, lists, shuffles)
    sums = t1600.totals(lines)
    out = {}
    for key, pairs in lists.items():
        values = null["all", key]
        r = t1600.judge(pairs, sums, values)
        rows = t1600.statistic(pairs, sums)[3]
        out[key] = {"D": r["D"], "mean_x": r["mean_a"], "mean_y": r["mean_b"], "strata": r["strata"],
                    "pairs": r["pairs"], "x_ahead": r["ahead"],
                    "y_ahead": sum(row[6] < -t1600.EPS for row in rows), "rows": rows,
                    "p": two_sided(r["D"], values), "null_q005": values[len(values) // 200 - 1],
                    "null_q995": values[-(len(values) // 200)], "null_min": values[0], "null_max": values[-1]}
    for key, (adjusted, rejected) in holm({k: v["p"] for k, v in out.items()}).items():
        out[key].update(holm_p=adjusted, passes=rejected)
    return out


def score_table(result, title):
    md = [f"## {title}", "",
          "| Class | X | Y | D | Null 0.5% to 99.5% | p | Holm p | Length-stratified | Twins with D's sign | "
          "Further right | Passes |", "|---|---:|---:|---:|---|---:|---:|---:|---:|---|---|"]
    for key, r in result.items():
        x, y = key.split("/")
        side = x if r["D"] > 0 else y
        with_d = r["x_ahead"] if r["D"] > 0 else r["y_ahead"]
        md.append(f"| `{key}` | {r['mean_x']:.4f} | {r['mean_y']:.4f} | {t1600.fmt(r['D'])} | "
                  f"{t1600.fmt(r['null_q005'])} to {t1600.fmt(r['null_q995'])} | {r['p']:.4f} | {r['holm_p']:.4f} | "
                  f"{t1600.fmt(r['strata'])} | {with_d}/{r['pairs']} | `{side}` | {'yes' if r['passes'] else 'no'} |")
    return md + [""]


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    lines, lists = checked_pairs(dl, out, "GC2a")
    other_lines, other = checked_pairs(dl, out, "IT2a")
    data = {}
    for reading, field, shuffles in (("deciding", "decidable", DECIDING),
                                     ("as written", "decidable_as_written", AS_WRITTEN)):
        chosen = {key: pairs for key, pairs in lists.items() if control["classes"][key][field]}
        gc = score_classes(lines, chosen, shuffles)
        passed = sum(r["passes"] for r in gc.values())
        data[reading] = {"GC2a": gc, "decidable": len(chosen), "passed": passed,
                         "verdict": verdict(len(chosen), passed)}
    data["IT2a"] = score_classes(other_lines, other, DECIDING)
    t1600.dump(out, "score.json", data)
    md = ["# T1619 score", "",
          "For a class X/Y, X and Y are the mean mid-line rightwardness of each twin side, and D is X minus Y "
          "within twin pairs. Holm is taken over the classes in the same table.", ""]
    for reading, shuffles in (("deciding", DECIDING), ("as written", AS_WRITTEN)):
        r = data[reading]
        md += [f"{reading.capitalize()} ({shuffles:,} shuffles): **{r['verdict']}**, {r['passed']} of "
               f"{r['decidable']} decidable GC2a classes pass.", ""]
    for reading in ("deciding", "as written"):
        md += score_table(data[reading]["GC2a"], f"GC2a, {reading}")
    md += score_table(data["IT2a"], f"IT2a (exploratory, no control, {DECIDING:,} shuffles)")
    (out / "score.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def check():
    counts = {"daiin": 30, "saiin": 40, "chol": 50, "shol": 50, "chor": 30, "char": 30, "rare": 2, "rarl": 99,
              "qoky": 30, "qoty": 30, "cthy": 30, "ckhy": 30, "okol": 30}
    got = classes(counts)
    assert got == {"a/o": [("char", "chor")], "d/s": [("daiin", "saiin")], "l/r": [("chol", "chor")]}, got
    assert family_of([("aa", "oa"), ("oa", "oo")]) == {"aa"}
    FAMILY["t"] = {"a"}
    lines = [("A", "1", ["x", "a", "b", "c", "x"])]
    plain, moved = (t1600.copy_of(lines, "t", "s", p)[0][2] for p in (0.0, 1.0))
    assert moved.index("a") >= plain.index("a") and sorted(moved) == sorted(plain)
    assert two_sided(0.5, [-0.6, 0.1, 0.2]) == 0.5
    got = holm({"a": 0.001, "b": 0.004, "c": 0.02, "d": 0.003})
    assert [got[k][1] for k in "abcd"] == [True, True, False, True], got
    assert [verdict(0, 0), verdict(2, 2), verdict(3, 0), verdict(4, 2), verdict(5, 2)] == \
        ["control-failed", "undecided", "refuted", "supported", "mixed"]
    two = {"k": [("a", "b")]}
    short, long = (null_of(lines, two, n)["all", "k"] for n in (3, 5))
    assert (len(short), len(long)) == (3, 5)
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1619"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
