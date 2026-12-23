"""Independent recount of T1661. Usage: t1668_recount.py DL_IVTFF TABLE_JSON OUTDIR

null_blind.json holds the draws under the conventions fixed in plan.md. null.json and tables/ use the
two draw-order conventions read afterwards from scripts/t1661_null.py.
"""
import csv
import ctypes
import hashlib
import json
import math
import os
import random
import re
import sys
from bisect import bisect_left
from fractions import Fraction
from operator import mul

NAMES = ("ZL3b", "IT2a", "GC2a")
FILES = {
    "ZL3b": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "GC2a": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
}
TABLE_SHA = "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f"
FAMILIES = ("ch/sh", "o/qo", "t/k")
DRAWS = 10000
COPIES = 20
SEED = 1661
SHIFT = 0.035
LOCUS = re.compile(r"^<([^.,<>]+)\.(\d+),(.)(.)[^>]*>(.*)$")


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def read_checked(path, digest, crlf=False):
    with open(path, "rb") as f:
        data = f.read()
    if crlf:
        data = data.replace(b"\r\n", b"\n")
    got = hashlib.sha256(data).hexdigest()
    if got != digest:
        raise SystemExit("digest mismatch: " + os.path.basename(path))
    return data.decode("utf-8" if crlf else "latin-1")


def words_of(text, table):
    """Kept words of one locus and the number of words dropped."""
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\[\]:]*)(?::[^\[\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    kept, dropped = [], 0
    for raw in re.split(r"[.,]", text):
        raw = raw.strip()
        if not raw:
            continue
        bad = "?" in raw or "!" in raw
        word = raw
        if table is not None:
            word = "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", raw))
            bad = bad or "?" in word
        if bad:
            dropped += 1
        elif word:
            kept.append(word)
    return kept, dropped


def load(text, table):
    lines = {}
    for number, row in enumerate(text.split("\n"), 1):
        m = LOCUS.match(row.rstrip("\r"))
        if not m or m.group(3) not in "@+" or m.group(4) != "P":
            continue
        key = (m.group(1), int(m.group(2)))
        if key in lines:
            raise SystemExit("duplicate key %s.%d" % key)
        kept, dropped = words_of(m.group(5).strip(), table)
        lines[key] = (kept, dropped, number)
    return {k: v for k, v in lines.items() if len(v[0]) >= 4}


def partners(word, family):
    if family == "ch/sh":
        return [(word, "sh" + word[2:])] if word.startswith("ch") else []
    if family == "o/qo":
        return [(word, "q" + word)] if word.startswith("o") else []
    return [(word, word[:i] + "k" + word[i + 1:]) for i, c in enumerate(word) if c == "t"]


def select_twins(lines):
    count = {}
    for words, _, _ in lines.values():
        for w in words[1:-1]:
            count[w] = count.get(w, 0) + 1
    pairs = []
    for family in FAMILIES:
        for a in sorted(count):
            if count[a] < 30:
                continue
            for first, second in partners(a, family):
                if count.get(second, 0) >= 30:
                    pairs.append((family, first, second))
    return pairs


def align(readings, no_drop=False):
    """Lines of equal kept length in all three readings, in IT2a order."""
    out = []
    zl, it, gc = (readings[n] for n in NAMES)
    for key, (words, dropped, number) in it.items():
        if key not in zl or key not in gc:
            continue
        a, c = zl[key], gc[key]
        if not len(a[0]) == len(words) == len(c[0]):
            continue
        if no_drop and (a[1] or dropped or c[1]):
            continue
        out.append({"key": key, "IT2a": words, "ZL3b": a[0], "GC2a": c[0],
                    "file_line": {"ZL3b": a[2], "IT2a": number, "GC2a": c[2]}})
    return out


def agreed(line, i):
    return line["ZL3b"][i] == line["IT2a"][i] == line["GC2a"][i]


def statistic(aligned, pairs, only_agreed):
    """Exact D per pair and pooled, and the coefficient of every inner slot."""
    where = {}
    for line in aligned:
        n = len(line["IT2a"])
        for i in range(1, n - 1):
            if only_agreed and not agreed(line, i):
                continue
            where.setdefault(line["IT2a"][i], []).append(Fraction(i, n - 1))
    rows = []
    for family, a, b in pairs:
        ra, rb = where.get(a, []), where.get(b, [])
        diff = sum(ra) / len(ra) - sum(rb) / len(rb) if ra and rb else None
        rows.append({"family": family, "a": a, "b": b, "na": len(ra), "nb": len(rb), "diff": diff})

    def pooled(selected):
        use = [r for r in selected if r["diff"] is not None]
        weight = sum(r["na"] + r["nb"] for r in use)
        if not weight:
            return None, 0
        return sum((r["na"] + r["nb"]) * r["diff"] for r in use) / weight, weight

    total, weight = pooled(rows)
    per_family = {f: pooled([r for r in rows if r["family"] == f]) for f in FAMILIES}
    coef = {}
    for r in rows:
        if r["diff"] is None:
            continue
        w = r["na"] + r["nb"]
        for word, value in ((r["a"], Fraction(w, weight * r["na"])), (r["b"], Fraction(-w, weight * r["nb"]))):
            coef[word] = coef.get(word, 0) + value
    slots = []
    for line in aligned:
        n = len(line["IT2a"])
        slots.append([coef.get(line["IT2a"][i], Fraction(0))
                      if not only_agreed or agreed(line, i) else Fraction(0)
                      for i in range(1, n - 1)])
    check = sum(c * Fraction(i + 1, len(s) + 1) for s in slots for i, c in enumerate(s))
    if check != total:
        raise SystemExit("coefficient form of D disagrees with the pooled form")
    return {"D": total, "weight": weight, "family": per_family, "rows": rows, "slots": slots}


def memberships(aligned, pairs, only_agreed):
    out = {f: 0 for f in FAMILIES}
    for line in aligned:
        for i in range(1, len(line["IT2a"]) - 1):
            if only_agreed and not agreed(line, i):
                continue
            for family, a, b in pairs:
                if line["IT2a"][i] in (a, b):
                    out[family] += 1
    return out


def varying(slots):
    """Sorted coefficients and centred positions of the lines that can move D."""
    out, exact_var = [], Fraction(0)
    for s in slots:
        if len(set(s)) < 2:
            continue
        m = len(s)
        pos = [Fraction(i + 1, m + 1) - Fraction(1, 2) for i in range(m)]
        mean = sum(s) / m
        exact_var += sum((c - mean) ** 2 for c in s) * sum(p * p for p in pos) / (m - 1)
        out.append(([float(c) for c in sorted(s)], [float(p) for p in pos]))
    return out, exact_var


def draw_null(lines, reviewed):
    rng = random.Random(SEED)
    shuffle = rng.shuffle
    out = [0.0] * DRAWS
    if reviewed:
        # all draws of one line before the next line
        for c, p in lines:
            for i in range(DRAWS):
                x = c[:]
                shuffle(x)
                out[i] += math.fsum(map(mul, x, p))
        return out
    for i in range(DRAWS):
        for c, p in lines:
            x = c[:]
            shuffle(x)
            out[i] += math.fsum(map(mul, x, p))
    return out


def tail(null_sorted, value):
    return len(null_sorted) - bisect_left(null_sorted, value - 1e-12)


def gains(lines):
    """Expected rightward gain at p = 1, summed over highest/lowest pairs."""
    total = 0.0
    for c, _ in lines:
        m = len(c)
        total += sum((c[m - 1 - i] - c[i]) / 6 for i in range(m // 2))
    return total


def plant(lines, p_move, k, reviewed):
    rng = random.Random("%d:plant:%d" % (SEED, k))
    total = 0.0
    for c, pos in lines:
        m = len(c)
        # pair slots by identity in the sorted bag, so ties carry no position
        at = list(range(m))
        rng.shuffle(at)
        for j in range(m // 2):
            hi = m - 1 - j
            if (reviewed or c[j] != c[hi]) and rng.random() < p_move and at[j] > at[hi]:
                at[j], at[hi] = at[hi], at[j]
        total += math.fsum(c[j] * pos[at[j]] for j in range(m))
    return total


def fifths(aligned, pairs):
    members = {w for _, a, b in pairs for w in (a, b)}
    rows = {f: {"slots": 0, "disagree": 0, "IT2a": 0, "ZL3b": 0, "GC2a": 0, "three": 0} for f in range(5)}
    forms = {f: {fam: [0, 0, 0] for fam in FAMILIES} for f in range(5)}
    interior = 0
    for line in aligned:
        n = len(line["IT2a"])
        for i in range(1, n - 1):
            interior += 1
            word = line["IT2a"][i]
            if word not in members:
                continue
            f = min(4, 5 * i // (n - 1))
            row = rows[f]
            row["slots"] += 1
            if agreed(line, i):
                continue
            row["disagree"] += 1
            z, g = line["ZL3b"][i], line["GC2a"][i]
            if z == g:
                lone, said = "IT2a", word
            elif word == g:
                lone, said = "ZL3b", z
            elif word == z:
                lone, said = "GC2a", g
            else:
                row["three"] += 1
                continue
            row[lone] += 1
            for family, a, b in pairs:
                if word in (a, b):
                    forms[f][family][0 if said == a else 1 if said == b else 2] += 1
    return interior, rows, forms


def show(value):
    return None if value is None else float(value)


def summary(aligned, pairs):
    every = statistic(aligned, pairs, False)
    same = statistic(aligned, pairs, True)
    m_all, m_same = memberships(aligned, pairs, False), memberships(aligned, pairs, True)
    family = {f: {"pairs": sum(1 for p in pairs if p[0] == f), "all": m_all[f], "agreed": m_same[f],
                  "D_all": show(every["family"][f][0]), "D_agreed": show(same["family"][f][0]),
                  "ratio": show(same["family"][f][0] / every["family"][f][0])} for f in FAMILIES}
    family["Pooled"] = {"pairs": len(pairs), "all": sum(m_all.values()), "agreed": sum(m_same.values()),
                        "D_all": show(every["D"]), "D_agreed": show(same["D"]),
                        "ratio": show(same["D"] / every["D"])}
    family_weights = {"all": every["weight"], "agreed": same["weight"]}
    return every, same, family, family_weights


def null_stage(every, same, reviewed):
    lines, exact_var = varying(same["slots"])
    null = draw_null(lines, reviewed)
    ordered = sorted(null)
    mean = sum(null) / DRAWS
    sd = math.sqrt(sum((x - mean) ** 2 for x in null) / (DRAWS - 1))
    passing = sum(1 for x in null if (1 + tail(ordered, x + SHIFT)) / (DRAWS + 1) < 0.01)
    total_gain = gains(lines)
    p_move = SHIFT / total_gain
    planted = []
    if p_move <= 1:
        for k in range(COPIES):
            value = plant(lines, p_move, k, reviewed)
            planted.append({"copy": k, "D": value, "hits": tail(ordered, value)})
    observed = float(same["D"])
    hits = tail(ordered, observed)
    p = (1 + hits) / (DRAWS + 1)
    share = same["D"] / every["D"] if every["D"] > 0 else None
    passes = sum(1 for r in planted if (1 + r["hits"]) / (DRAWS + 1) < 0.01)
    if p > 0.05 or (share is not None and share < Fraction(1, 4)):
        call = "refuted"
    elif p < 0.01 and share is not None and share >= Fraction(3, 4):
        call = "supported"
    else:
        call = "mixed"
    if passing < 0.97 * DRAWS or passes < 18:
        call = "control-failed"
    stats = {"varying_lines": len(lines), "draws": DRAWS, "mean": mean, "exact_sd": math.sqrt(exact_var),
             "sample_sd": sd, "q99": ordered[math.ceil(0.99 * DRAWS) - 1], "forecast_passing": passing,
             "gain_at_p1": total_gain, "p_move": p_move, "planted": planted, "planted_passes": passes,
             "planted_mean": sum(r["D"] for r in planted) / len(planted), "observed": observed,
             "hits": hits, "p": p, "share": show(share), "call": call}
    return stats, null


def save(folder, name, rows):
    with open(os.path.join(folder, name), "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)


def tables(folder, readings, pairs, aligned, clean, stats, null):
    """The same quantities laid out like T1661's CSVs, for a cell by cell comparison."""
    os.makedirs(folder, exist_ok=True)
    order = ("IT2a", "ZL3b", "GC2a")
    common = set.intersection(*(set(readings[n]) for n in order))
    full = {}
    for words, _, _ in readings["IT2a"].values():
        for w in words[1:-1]:
            full[w] = full.get(w, 0) + 1
    lookup = {}
    for t, (_, a, b) in enumerate(pairs):
        lookup.setdefault(a, []).append((t, 0))
        lookup.setdefault(b, []).append((t, 1))
    counts, distinct, cells, split, forms, alts = {}, [0, 0], {}, {}, {}, {}

    def bump(table, key):
        table[key] = table.get(key, 0) + 1

    inner = 0
    for line in aligned:
        n = len(line["IT2a"])
        inner += n - 2
        for j in range(1, n - 1):
            words = [line[r][j] for r in order]
            matches = lookup.get(words[0])
            if not matches:
                continue
            same = len(set(words)) == 1
            distinct[0 if same else 1] += 1
            f = min(4, 5 * j // (n - 1)) + 1
            if same:
                odd = "equal"
            elif len(set(words)) == 3:
                odd = "three_way"
            else:
                odd = next(r for r, w in zip(order, words) if words.count(w) == 1)
            for family in ["pooled", *sorted({pairs[t][0] for t, _ in matches})]:
                bump(cells, (family, f, same))
                bump(split, (family, f, odd))
            for t, side in matches:
                bump(counts, (t, side, same))
                if same:
                    continue
                family, a, b = pairs[t]
                for reader, w in zip(order, words):
                    form = "first" if w == a else "partner" if w == b else "other"
                    role = "split" if odd == "three_way" else "lone" if reader == odd else "majority"
                    bump(forms, (family, f, reader, role, form))
                    if role != "majority":
                        bump(alts, (family, f, reader, role, a, b, words[0], w, form))

    save(folder, "alignment.csv", [
        ("IT2a", "ZL3b", "GC2a", "common", "unequal", "aligned", "no_drops", "inner", "distinct_agreed",
         "distinct_disagreed"),
        (*(len(readings[n]) for n in order), len(common), len(common) - len(aligned), len(aligned), len(clean),
         inner, *distinct)])
    twin_rows = [("family", "first", "partner", "full_first", "full_partner", "agree_first", "agree_partner",
                  "differ_first", "differ_partner")]
    for t, (family, a, b) in enumerate(pairs):
        twin_rows.append((family, a, b, full[a], full[b],
                          *(counts.get((t, side, same), 0) for same in (True, False) for side in (0, 1))))
    save(folder, "twins.csv", twin_rows)
    count_rows = [("family", "twins", "agreed", "disagreed", "all")]
    for g in (*FAMILIES, "pooled"):
        rows = [r for r in twin_rows[1:] if g in ("pooled", r[0])]
        yes, no = sum(r[5] + r[6] for r in rows), sum(r[7] + r[8] for r in rows)
        count_rows.append((g, len(rows), yes, no, yes + no))
    save(folder, "counts.csv", count_rows)

    score = [("sample", "family", "twins_all", "tokens_all", "D_all", "twins_agreed", "tokens_agreed",
              "D_agreed", "share", "p", "call")]
    detail = [("family", "first", "partner", "all_first", "all_partner", "all_D", "agreed_first",
               "agreed_partner", "agreed_D")]
    for name, part in (("aligned", aligned), ("no_drops", clean)):
        for g in ("pooled", *FAMILIES):
            selected = [p for p in pairs if g in ("pooled", p[0])]
            both = []
            for only in (False, True):
                st = statistic(part, selected, only)
                use = [r for r in st["rows"] if r["diff"] is not None]
                both.append((len(use), st["weight"], float(st["D"])))
            a, b = both
            top = name == "aligned" and g == "pooled"
            score.append((name, g, *a, *b, b[2] / a[2], stats["p"] if top else "", stats["call"] if top else ""))
    every, agreed_st = (statistic(aligned, pairs, only) for only in (False, True))
    for r, s in zip(every["rows"], agreed_st["rows"]):
        detail.append((r["family"], r["a"], r["b"], r["na"], r["nb"], show(r["diff"]), s["na"], s["nb"],
                       show(s["diff"])))
    save(folder, "score.csv", score)
    save(folder, "per_twin.csv", detail)

    fifth = [("family", "fifth", "slots", "agree", "differ", "disagreement_rate", "IT2a", "ZL3b", "GC2a",
              "three_way")]
    for family in ("pooled", *FAMILIES):
        for f in range(1, 6):
            yes, no = cells.get((family, f, True), 0), cells.get((family, f, False), 0)
            fifth.append((family, f, yes + no, yes, no, no / (yes + no) if yes + no else "",
                          *(split.get((family, f, k), 0) for k in (*order, "three_way"))))
    save(folder, "fifths.csv", fifth)
    form_rows = [("family", "fifth", "reader", "role", "first", "partner", "other")]
    for family in FAMILIES:
        for f in range(1, 6):
            for reader in order:
                for role in ("lone", "majority", "split"):
                    form_rows.append((family, f, reader, role, *(forms.get((family, f, reader, role, k), 0)
                                                                 for k in ("first", "partner", "other"))))
    save(folder, "forms.csv", form_rows)
    save(folder, "alternatives.csv", [("family", "fifth", "reader", "role", "first", "partner", "IT", "given",
                                       "form", "n"), *((*k, v) for k, v in sorted(alts.items()))])

    ordered = sorted(null)
    rows = [("index", "null", "shifted", "p", "pass")]
    for i, d in enumerate(null):
        p = (1 + tail(ordered, d + SHIFT)) / (DRAWS + 1)
        rows.append((i, d, d + SHIFT, p, int(p < 0.01)))
    save(folder, "null.csv", rows)
    n_members = agreed_st["weight"]
    hits = stats["forecast_passing"]
    save(folder, "forecast.csv", [
        ("varying_lines", "memberships", "draws", "mean", "exact_sd", "sample_sd", "q99", "shift", "hits",
         "power", "pass"),
        (stats["varying_lines"], n_members, DRAWS, stats["mean"], stats["exact_sd"], stats["sample_sd"],
         stats["q99"], SHIFT, hits, hits / DRAWS, int(hits / DRAWS >= 0.97))])
    rows = [("copy", "planted_D", "p", "pass")]
    for r in stats["planted"]:
        p = (1 + r["hits"]) / (DRAWS + 1)
        rows.append((r["copy"], r["D"], p, int(p < 0.01)))
    save(folder, "control.csv", rows)
    save(folder, "gate.csv", [("capacity", "chance", "copies", "hits", "pass"),
                              (stats["gain_at_p1"], stats["p_move"], COPIES, stats["planted_passes"],
                               int(stats["planted_passes"] >= 18))])


def main():
    below_normal()
    dl, table_path, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    table = json.loads(read_checked(table_path, TABLE_SHA, crlf=True))["GC"]
    readings = {n: load(read_checked(os.path.join(dl, n + "-n.txt"), FILES[n]),
                        table if n == "GC2a" else None) for n in NAMES}
    pairs = select_twins(readings["IT2a"])
    aligned = align(readings)
    every, same, family, weights = summary(aligned, pairs)
    interior, fifth_rows, forms = fifths(aligned, pairs)
    clean = align(readings, no_drop=True)
    clean_every, clean_same, _, _ = summary(clean, pairs)

    common = set(readings["ZL3b"]) & set(readings["IT2a"]) & set(readings["GC2a"])
    result = {
        "lines": {n: len(readings[n]) for n in NAMES},
        "common": len(common), "aligned": len(aligned), "no_drop": len(clean),
        "interior_slots": interior, "family": family, "weights": weights,
        "fifths": fifth_rows, "forms": forms,
        "no_drop_row": {"D_all": show(clean_every["D"]), "D_agreed": show(clean_same["D"]),
                        "ratio": show(clean_same["D"] / clean_every["D"])},
    }
    with open(os.path.join(out, "counts.json"), "w", newline="\n") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(out, "per_twin.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["family", "a", "b", "all_na", "all_nb", "all_diff", "agreed_na", "agreed_nb", "agreed_diff"])
        for r, s in zip(every["rows"], same["rows"]):
            w.writerow([r["family"], r["a"], r["b"], r["na"], r["nb"], show(r["diff"]),
                        s["na"], s["nb"], show(s["diff"])])
    with open(os.path.join(out, "aligned.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["page", "locus", "ZL3b_line", "IT2a_line", "GC2a_line", "words", "agreed_inner"])
        for line in aligned:
            n = len(line["IT2a"])
            w.writerow([line["key"][0], line["key"][1]] + [line["file_line"][x] for x in NAMES]
                       + [n, sum(agreed(line, i) for i in range(1, n - 1))])

    blind = null_stage(every, same, False)[0]
    stats, null = null_stage(every, same, True)
    for name, obj in (("null_blind.json", blind), ("null.json", stats)):
        with open(os.path.join(out, name), "w", newline="\n") as f:
            json.dump(obj, f, indent=1, sort_keys=True)
            f.write("\n")
    tables(os.path.join(out, "tables"), readings, pairs, aligned, clean, stats, null)
    print(json.dumps({k: v for k, v in result.items() if k not in ("fifths", "forms")}, indent=1))
    for obj in (blind, stats):
        print(json.dumps({k: v for k, v in obj.items() if k != "planted"}, indent=1))


if __name__ == "__main__":
    main()
