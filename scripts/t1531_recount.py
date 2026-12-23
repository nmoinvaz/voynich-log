"""T1531: recount of T730 (restarts under a line with no drawing-gap split). Standard library only.

Usage: t1531_recount.py IVTFF_DIR OUT.json
"""
import json
import math
import random
import re
import sys

SEVEN = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]
CLASSES = ["q", "ch", "sh", "o", "d", "y", "s", "t", "k", "p", "f", "other"]
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
DRAWS, BOOT, TRIALS = 10000, 2000, 20


def parse(path):
    lines, start, last_page, number = [], True, None, 0
    for raw in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"<(f[0-9]+[rv][0-9]*)\.[^,>]+,(.)(\w)[^>]*>\s*(.*)", raw.rstrip("\n"))
        if not m or m.group(3) != "P":
            continue
        page, text = m.group(1), m.group(4)
        if page != last_page:
            start, number, last_page = True, 0, page
        if "<%>" in text:
            start = True
        end = "<$>" in text
        text = re.sub(r"<->", "|", text)
        text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"@(\d+);", "\x01", text).replace("{", "").replace("}", "")
        text = text.replace(" ", "")
        words, gaps = [], []
        for chunk in text.split("|"):
            gaps.append(len(words))
            words += [w for w in re.split(r"[.,]+", chunk) if w]
        split = next((g for g in gaps[1:] if 0 < g < len(words)), None)
        number += 1
        lines.append({"page": page, "start": start, "end": end, "words": words,
                      "split": split, "number": number})
        start = end
    return lines


def glyphs(word):
    return len(GLYPH.findall(word))


def cls(word):
    g = GLYPH.findall(word)[0]
    g = {"cth": "t", "ckh": "k", "cph": "p", "cfh": "f"}.get(g, g)
    return g if g in CLASSES else "other"


def covering(words, offset):
    at = 0
    for i, w in enumerate(words):
        at += glyphs(w)
        if offset < at:
            return i
    return None


def adjacent(lines):
    for a, b in zip(lines, lines[1:]):
        if a["page"] == b["page"] and not b["start"] and not a["end"] and a["words"] and b["words"]:
            yield a, b


def units(lines):
    out = []
    for a, b in adjacent(lines):
        if a["split"] is not None or b["split"] is None:
            continue
        low = b["split"]
        i = covering(a["words"], sum(glyphs(w) for w in b["words"][:low]))
        if i is None:
            continue
        out.append({"page": b["page"], "stratum": b["page"], "low": cls(b["words"][low]),
                    "above": cls(a["words"][i]), "open": cls(a["words"][0]),
                    "first": i == 0, "second": low == 1})
    return out


def reference(lines, pages):
    out = []
    for a, b in adjacent(lines):
        if b["page"] not in pages or a["split"] is not None or b["split"] is not None:
            continue
        offset = 0
        for j, w in enumerate(b["words"]):
            i = covering(a["words"], offset)
            offset += glyphs(w)
            if j and i is not None:
                out.append({"page": b["page"],
                            "stratum": (b["page"], 5 * j // len(b["words"]), b["number"] % 2),
                            "low": cls(w), "ref": cls(a["words"][i])})
    return out


def group(rows, key):
    strata = {}
    for r in rows:
        ups, lows = strata.setdefault(r["stratum"], ([], []))
        ups.append(r[key])
        lows.append(r["low"])
    return [strata[s] for s in strata]


def count(ups, lows, pairs):
    return sum((u, l) in pairs for u, l in zip(ups, lows))


def expect(ups, lows, pairs):
    return sum(ups.count(x) * lows.count(y) for x, y in pairs) / len(ups)


def exchange(strata, rng):
    out = []
    for _, lows in strata:
        lows = lows[:]
        rng.shuffle(lows)
        out.append(lows)
    return out


def total(strata, lows, pairs):
    return sum(count(s[0], l, pairs) for s, l in zip(strata, lows))


def null_totals(strata, pairs, rng):
    fixed, moving = 0, []
    for ups, lows in strata:
        if len({(u, l) in pairs for u in ups for l in lows}) == 1:
            fixed += count(ups, lows, pairs)
        else:
            moving.append((ups, lows[:]))
    out = []
    for _ in range(DRAWS):
        t = fixed
        for ups, lows in moving:
            rng.shuffle(lows)
            t += count(ups, lows, pairs)
        out.append(t)
    return out


def quantile(xs, q):
    k = (len(xs) - 1) * min(max(q, 0), 1)
    lo = math.floor(k)
    return xs[lo] + (xs[min(lo + 1, len(xs) - 1)] - xs[lo]) * (k - lo)


def quantile_se(xs, q, n):
    d = math.sqrt(q * (1 - q) / n)
    return (quantile(xs, q + d) - quantile(xs, q - d)) / 2


def score(rows, key, seed):
    strata, pairs = group(rows, key), set(SEVEN)
    obs = sum(count(u, l, pairs) for u, l in strata)
    exp = sum(expect(u, l, pairs) for u, l in strata)
    null = null_totals(strata, pairs, random.Random(seed))
    pages = {}
    for r in rows:
        pages.setdefault(r["page"], []).append(r)
    per = []
    for rs in pages.values():
        g = group(rs, key)
        per.append((sum(count(u, l, pairs) for u, l in g), sum(expect(u, l, pairs) for u, l in g)))
    rng, ratios = random.Random(seed), []
    for _ in range(BOOT):
        pick = rng.choices(per, k=len(per))
        e = sum(x[1] for x in pick)
        if e:
            ratios.append(sum(x[0] for x in pick) / e)
    ratios.sort()
    each = {}
    for x, y in SEVEN + [(c, c) for c in CLASSES]:
        each[f"{x}>{y}"] = [sum(count(u, l, {(x, y)}) for u, l in strata),
                            sum(expect(u, l, {(x, y)}) for u, l in strata)]
    return {"units": len(rows), "pages": len(pages), "strata": len(strata), "O": obs, "E": exp,
            "OE": obs / exp, "p": (1 + sum(t >= obs for t in null)) / (DRAWS + 1),
            "lo": quantile(ratios, .025), "hi": quantile(ratios, .975),
            "lo_se": quantile_se(ratios, .025, BOOT), "hi_se": quantile_se(ratios, .975, BOOT),
            "null_mean": sum(null) / DRAWS, "each": each}


def gate(rows, key, seed):
    strata, pairs = group(rows, key), set(SEVEN)
    exp = sum(expect(u, l, pairs) for u, l in strata)
    target = round(1.37 * exp)
    rng = random.Random(seed)
    null = null_totals(strata, pairs, rng)
    mean = sum(null) / DRAWS
    sd = math.sqrt(sum((t - mean) ** 2 for t in null) / DRAWS)
    ordered = sorted(null)
    cut = min(t for t in range(ordered[0], ordered[-1] + 2)
              if (1 + sum(x >= t for x in null)) / (DRAWS + 1) < .05)
    completed = detected = false = 0
    reached = []
    for _ in range(TRIALS):
        lows = exchange(strata, rng)
        false += total(strata, lows, pairs) >= cut
        lows = exchange(strata, rng)
        now = total(strata, lows, pairs)
        while now < target:
            swaps = []
            for s, ((ups, _), low) in enumerate(zip(strata, lows)):
                for i in range(len(low)):
                    for j in range(i + 1, len(low)):
                        gain = (((ups[i], low[j]) in pairs) + ((ups[j], low[i]) in pairs)
                                - ((ups[i], low[i]) in pairs) - ((ups[j], low[j]) in pairs))
                        if 0 < gain <= target - now:
                            swaps.append((s, i, j, gain))
            if not swaps:
                break
            s, i, j, gain = rng.choice(swaps)
            lows[s][i], lows[s][j] = lows[s][j], lows[s][i]
            now += gain
        completed += now == target
        detected += now >= cut
        reached.append(now)
    return {"units": len(rows), "E": exp, "sd": sd, "cut": cut,
            "cut_se": quantile_se(ordered, .95, DRAWS), "target": target,
            "completed": completed, "detected": detected, "false": false, "reached": reached,
            "testable": detected >= 16}


def main(folder, out):
    result = {}
    for name in ("ZL3b", "IT2a"):
        lines = parse(f"{folder}/{name}-n.txt")
        rows = units(lines)
        ref = reference(lines, {r["page"] for r in rows})
        result[name] = {
            "first": sum(r["first"] for r in rows), "second": sum(r["second"] for r in rows),
            "gate": {k: gate(rows, k, 730) for k in ("above", "open")},
            "score": {k: score(rows, k, 730) for k in ("above", "open")},
        }
        result[name]["score"]["ref"] = score(ref, "ref", 730)
    with open(out, "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
