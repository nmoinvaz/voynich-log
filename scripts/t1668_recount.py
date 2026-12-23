"""Independent recount of T1661. Usage: t1668_recount.py DL_IVTFF TABLE_JSON OUTDIR"""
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


def dot(c, p):
    total = 0.0
    for x, y in zip(c, p):
        total += x * y
    return total


def draw_null(lines):
    rng = random.Random(SEED)
    shuffle = rng.shuffle
    work = [(c[:], p) for c, p in lines]
    out = []
    for _ in range(DRAWS):
        total = 0.0
        for c, p in work:
            c[:] = sorted(c)
            shuffle(c)
            for x, y in zip(c, p):
                total += x * y
        out.append(total)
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


def plant(lines, p_move, k):
    rng = random.Random("%d:plant:%d" % (SEED, k))
    total = 0.0
    for c, pos in lines:
        s = c[:]
        rng.shuffle(s)
        order = sorted(range(len(s)), key=s.__getitem__)
        for j in range(len(s) // 2):
            lo, hi = order[j], order[len(s) - 1 - j]
            if s[lo] == s[hi]:
                continue
            if rng.random() < p_move:
                left, right = min(lo, hi), max(lo, hi)
                if s[left] > s[right]:
                    s[left], s[right] = s[right], s[left]
        total += dot(s, pos)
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

    lines, exact_var = varying(same["slots"])
    null = draw_null(lines)
    ordered = sorted(null)
    mean = sum(null) / DRAWS
    sd = math.sqrt(sum((x - mean) ** 2 for x in null) / (DRAWS - 1))
    passing = sum(1 for x in null if (1 + tail(ordered, x + SHIFT)) / (DRAWS + 1) < 0.01)
    stats = {"varying_lines": len(lines), "draws": DRAWS, "mean": mean, "exact_sd": math.sqrt(exact_var),
             "sample_sd": sd, "q99": ordered[math.ceil(0.99 * DRAWS) - 1], "forecast_passing": passing}

    total_gain = gains(lines)
    p_move = SHIFT / total_gain
    planted = []
    if p_move <= 1:
        for k in range(COPIES):
            value = plant(lines, p_move, k)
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
    stats.update({"gain_at_p1": total_gain, "p_move": p_move, "planted": planted, "planted_passes": passes,
                  "planted_mean": sum(r["D"] for r in planted) / COPIES, "observed": observed,
                  "hits": hits, "p": p, "share": show(share), "call": call})
    with open(os.path.join(out, "null.json"), "w", newline="\n") as f:
        json.dump(stats, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("fifths", "forms")}, indent=1))
    print(json.dumps({k: v for k, v in stats.items() if k != "planted"}, indent=1))


if __name__ == "__main__":
    main()
