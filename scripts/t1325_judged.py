"""Recount of T377 under the reviewed code's conventions, and the effect of each step the report
leaves open. Written here; imports nothing from T377 or T375.
Usage: t1325_judged.py IVTFF_DIR OUT_DIR"""
import collections
import csv
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1325_recount as first  # noqa: E402

re = first.re
DRAWS, TARGET_DRAWS = first.DRAWS, first.TARGET_DRAWS
PAGE = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)")

# name: (reviewed convention, first-pass choice, what the step decides)
STEPS = {
    "labelled_pages_only": "A+B is the pages with $L A or B and an fNr/fNv id",
    "drop_before_position": "a word with a non a-z character is dropped before positions are set",
    "gap_word_not_midline": "a word followed by a drawing gap is not an in-line word",
    "first_word_midline": "a line's first word counts as in-line",
    "drop_one_glyph": "one-glyph words are not tokens",
    "drop_unseen_head": "a token whose head has no in-line use is left out",
    "smoothing": "expected share is (count + .5) / (n + .5 glyphs)",
}


def parse(path, on):
    rows = []
    lang = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not on["labelled_pages_only"]:
                if first.PAGE.match(line):
                    m = re.search(r"\$L=(\w)", line)
                    current = m.group(1) if m else "-"
                    continue
                m = first.LOCUS.match(line)
                if not m:
                    continue
                text, lg = m.group(1), current
            else:
                m = PAGE.match(line)
                if m:
                    lang[m.group(1)] = m.group(2)
                    continue
                m = LOCUS.match(line)
                if not m or m.group(1) not in lang:
                    continue
                text, lg = m.group(2), lang[m.group(1)]
            end = "<$>" in text
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".|.")
            text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
            toks = []
            gap_after = []
            for w in re.split(r"[.,\s]+", text):
                if w == "|":
                    if gap_after:
                        gap_after[-1] = True
                elif w and (not on["drop_before_position"] or re.fullmatch(r"[a-z]+", w)):
                    toks.append(w)
                    gap_after.append(False)
            for i, w in enumerate(toks):
                if i == len(toks) - 1:
                    cls = "par" if end else "line"
                elif on["gap_word_not_midline"] and gap_after[i]:
                    cls = "gap"
                elif i == 0 and not on["first_word_midline"]:
                    cls = "first"
                else:
                    cls = "mid"
                if not re.fullmatch(r"[a-z]+", w):
                    continue
                g = first.GLYPH.findall(w)
                if len(g) < 2 and on["drop_one_glyph"]:
                    continue
                rows.append((lg, cls, "".join(g[:-1]), g[-1]))
    return rows


def analyze(rows, seed, on):
    alpha = 0.5 if on["smoothing"] else 0.0
    mid = collections.defaultdict(collections.Counter)
    for _, cls, head, g in rows:
        if cls == "mid":
            mid[head][g] += 1
    glyphs = sorted({g for _, _, _, g in rows})
    index = {g: i for i, g in enumerate(glyphs)}
    size = len(glyphs)

    heads = {cls: collections.defaultdict(list) for cls in first.CLASSES}
    for _, cls, head, g in rows:
        if cls in heads and (head in mid or not on["drop_unseen_head"]):
            heads[cls][head].append(index[g])

    def expected(head):
        counts = mid.get(head)
        if not counts:
            return None
        m = sum(counts.values())
        d = m + alpha * size
        return m, d, [(counts[g] + alpha) / d for g in glyphs]

    out = {"glyphs": glyphs}
    excess = {}
    for cls, by_head in heads.items():
        total = sum(map(len, by_head.values()))
        e = [0.0] * size
        for head, lasts in by_head.items():
            for i in lasts:
                e[i] += 1
            found = expected(head)
            if found:
                for i, p in enumerate(found[2]):
                    e[i] -= len(lasts) * p
        excess[cls] = [x / total for x in e]
        out[cls + "_tokens"] = total
        out[cls + "_excess"] = dict(zip(glyphs, excess[cls]))

    base = [0.0] * size
    pools = []
    total = out["par_tokens"]
    for head in sorted(heads["par"]):
        lasts = heads["par"][head]
        n = len(lasts)
        found = expected(head)
        if not found:
            for i in lasts:
                base[i] += 1
            continue
        m, d, _ = found
        counts = mid[head]
        pool = lasts + [index[g] for g in sorted(counts) for _ in range(counts[g])]
        # expected = (pool - drawn + alpha) / d
        in_pool = collections.Counter(pool)
        for i in range(size):
            base[i] -= n * (in_pool[i] + alpha) / d
        pools.append((pool, n, (d + n) / d))

    rng = random.Random(seed)
    draws = [[0.0] * DRAWS for _ in glyphs]
    rs = []
    for k in range(DRAWS):
        e = base[:]
        for pool, n, weight in pools:
            for i in rng.sample(pool, n):
                e[i] += weight
        for i in range(size):
            e[i] /= total
            draws[i][k] = e[i]
        rs.append(first.pearson(e, excess["line"]))

    z = {}
    for g, i in index.items():
        mean, sd = first.moments(draws[i])
        z[g] = (excess["par"][i] - mean) / sd if sd > 1e-12 else 0.0
    out["par_z"] = z
    out["r"] = first.pearson(excess["par"], excess["line"])
    mean, sd = first.moments(rs)
    out["r_z"] = (out["r"] - mean) / sd
    out["forms"] = [g for g in glyphs if out["par_excess"][g] >= 0.02 and z[g] >= 5]
    out["line_end_forms"] = bool(out["forms"]) and out["r_z"] >= 3 and all(
        out["line_excess"][g] >= 0.02 for g in out["forms"])
    return out


def run(source, on):
    result = {}
    seed = 1325
    for text, name in first.TEXTS:
        rows = parse(os.path.join(source, name), on)
        for part in ("A+B", "A", "B"):
            sub = rows if part == "A+B" else [r for r in rows if r[0] == part]
            seed += 1
            result[f"{text} {part}"] = analyze(sub, seed, on)
    return result


def se(z, n):
    return math.sqrt((1 + z * z / 2) / n)


def targets(root):
    """(name, deciding, kind, set, key, glyph, printed target, file, line)"""
    out = []
    with open(os.path.join(root, "findings.csv"), encoding="utf-8") as f:
        f385 = next(i for i, line in enumerate(f, 1) if line.startswith("F385,"))

    def add(name, deciding, kind, part, key, glyph, value):
        out.append((name, deciding, kind, part, key, glyph, value, "findings.csv", f385))

    zl, it = "ZL3b A+B", "IT2a A+B"
    add("ZL paragraph-final tokens", True, "count", zl, "par_tokens", None, "559")
    add("ZL m excess", True, "value", zl, "par_excess", "m", "0.077")
    add("ZL m z", True, "draw", zl, "par_z", "m", "14.4")
    add("ZL y excess", True, "value", zl, "par_excess", "y", "0.177")
    add("ZL y z", True, "draw", zl, "par_z", "y", "3.4")
    for g, z in (("o", "-3.5"), ("l", "-3.9"), ("r", "-4.0")):
        add(f"ZL deficit {g} z", True, "draw", zl, "par_z", g, z)
    add("ZL r", True, "value", zl, "r", None, "0.89")
    add("ZL r z", True, "draw", zl, "r_z", None, "8.0")
    add("ZL A m excess", True, "value", "ZL3b A", "par_excess", "m", "0.085")
    add("ZL A m z", True, "draw", "ZL3b A", "par_z", "m", "9.3")
    add("ZL B m excess", True, "value", "ZL3b B", "par_excess", "m", "0.069")
    add("ZL B m z", True, "draw", "ZL3b B", "par_z", "m", "10.8")
    add("IT2a m excess", True, "value", it, "par_excess", "m", "0.088")
    add("IT2a m z", True, "draw", it, "par_z", "m", "16.3")
    add("IT2a r", True, "value", it, "r", None, "0.90")
    add("IT2a r z", True, "draw", it, "r_z", None, "8.8")

    for text in ("ZL3b", "IT2a"):
        path = f"results/t377/t377_{text}-n.md"
        with open(os.path.join(root, path), encoding="utf-8") as f:
            for number, line in enumerate(f, 1):
                m = re.match(r"\| Voynich (A\+B|A|B) \| (\d+) \|", line)
                if not m:
                    continue
                part = f"{text} {m.group(1)}"
                cells = line.split("|")
                name = f"report {part}"
                rows = [("tokens", "count", "par_tokens", None, m.group(2))]
                for g, value, z in re.findall(r"`(\w+)` ([+-]\d\.\d+) \((-?\d+\.\d)\)",
                                              cells[3] + cells[4]):
                    rows.append((f"{g} excess", "value", "par_excess", g, value))
                    rows.append((f"{g} z", "draw", "par_z", g, z))
                r, z = cells[6].split(",")
                rows.append(("r", "value", "r", None, r.strip()))
                rows.append(("r z", "draw", "r_z", None, z.strip()))
                for label, kind, key, g, value in rows:
                    out.append((f"{name} {label}", False, kind, part, key, g, value, path, number))
    return out


def check(result, root):
    rows = []
    for name, deciding, kind, part, key, glyph, target, path, line in targets(root):
        got = result[part][key]
        if glyph:
            got = got[glyph]
        digits = len(target.split(".")[1]) if "." in target else 0
        diff = abs(got - float(target))
        half = 0.5 * 10 ** -digits
        if kind == "count":
            tol = coord = "equal"
            ok = ok_coord = got == int(target)
            shown = str(got)
        elif kind == "value":
            tol = coord = f"same to {digits} digits"
            ok = ok_coord = diff <= half + 1e-12
            shown = f"{got:.{digits + 2}f}"
        else:
            limit = 4 * math.hypot(se(got, TARGET_DRAWS), se(got, DRAWS)) + half
            narrow = 3 * se(got, TARGET_DRAWS) + half
            tol, coord = f"{limit:.2f}", f"{narrow:.2f}"
            ok, ok_coord = diff <= limit, diff <= narrow
            shown = f"{got:.2f}"
        rows.append([name, target, shown, tol, "pass" if ok else "FAIL", coord,
                     "pass" if ok_coord else "FAIL", "yes" if deciding else "no",
                     f"{path}:{line}"])

    for text in ("ZL3b", "IT2a"):
        res = result[f"{text} A+B"]
        forms = " ".join(res["forms"])
        rows.append([f"{text} forms", "m", forms, "equal", "pass" if forms == "m" else "FAIL",
                     "equal", "pass" if forms == "m" else "FAIL", "yes",
                     f"results/t377/t377_{text}-n.md:19"])
        ok = "pass" if res["line_end_forms"] else "FAIL"
        rows.append([f"{text} line-end forms", "yes", "yes" if res["line_end_forms"] else "no",
                     "equal", ok, "equal", ok, "yes", f"results/t377/t377_{text}-n.md:19"])

    zl = result["ZL3b A+B"]
    lowest = sorted(zl["glyphs"], key=lambda g: zl["par_excess"][g])[:3]
    ok = "pass" if set(lowest) == {"o", "l", "r"} else "FAIL"
    rows.append(["ZL three largest deficits", "l o r", " ".join(sorted(lowest)), "equal set", ok,
                 "equal set", ok, "yes", "results/t377/t377_ZL3b-n.md:9"])

    for name in ("Latin control: plain shows no form", "Latin control: planted Z pairs with s +.79",
                 "Latin control: undo 0% -> 78%", "IT2a planted pairing +.80",
                 "ZL B undo m->r 39 words 46% -> 77%", "IT2a B undo 49% -> 79%",
                 "other partners 6-9%", "ZL A undo m->n 25 words 44% -> 36% (A 25-30 words)",
                 "A+B partner ZL n, IT2a r"):
        rows.append([name, "see F385", "not run", "-", "not run", "-", "not run", "no",
                     "findings.csv (undo, pairing and controls: plan.md)"])
    return rows


def main():
    source, dest = sys.argv[1], sys.argv[2]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(dest, exist_ok=True)
    on = dict.fromkeys(STEPS, True)
    result = run(source, on)
    with open(os.path.join(dest, "values.json"), "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")

    rows = check(result, root)
    with open(os.path.join(dest, "checks.csv"), "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["name", "T377", "recount", "tolerance", "pass", "tolerance_3se",
                      "pass_3se", "deciding", "source"])
        out.writerows(rows)

    def failing(rows, column):
        return [r[0] for r in rows if r[7] == "yes" and r[column] == "FAIL"]

    def summary(res, rows):
        zl = res["ZL3b A+B"]
        return (f"tokens {zl['par_tokens']}, m {zl['par_excess'].get('m', 0):+.3f} "
                f"(z {zl['par_z'].get('m', 0):.1f}), y {zl['par_excess'].get('y', 0):+.3f}, "
                f"r {zl['r']:+.2f} (z {zl['r_z']:.1f}); "
                f"{len(failing(rows, 4))} deciding rows fail; " + calls(res))

    def calls(res):
        parts = []
        for text in ("ZL3b", "IT2a"):
            r = res[f"{text} A+B"]
            parts.append(f"{text} forms {' '.join(r['forms']) or 'none'}, "
                         f"y {r['par_excess'].get('y', 0):+.3f}, r z {r['r_z']:.1f}, "
                         f"m line-end excess {r['line_excess'].get('m', 0):+.3f}, "
                         f"line-end forms {'yes' if r['line_end_forms'] else 'no'}")
        return "; ".join(parts)

    print("reviewed conventions:", summary(result, rows))
    print("deciding rows:", sum(r[7] == "yes" for r in rows), "failing:", failing(rows, 4),
          "failing at 3 SE:", failing(rows, 6))
    print("all compared rows:", sum(r[4] != "not run" for r in rows), "failing:",
          [r[0] for r in rows if r[4] == "FAIL"],
          "failing at 3 SE:", [r[0] for r in rows if r[6] == "FAIL"])

    with open(os.path.join(dest, "unstated.csv"), "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["step", "reviewed_code_convention", "effect_of_my_first_pass_choice_alone"])
        for step, text in STEPS.items():
            alt = run(source, {**on, step: False})
            effect = summary(alt, check(alt, root))
            print("without", step, ":", effect, flush=True)
            out.writerow([step, text, effect])


if __name__ == "__main__":
    main()
