import argparse
import math
import random
import re
from collections import Counter
from operator import mul
from pathlib import Path

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
GALLOWS = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
RARE = ["d", "s", "y", "l", "r", "a", "e", "q", "sh", "ch", "i", "n", "m", "g", "x"]
LOCUS = re.compile(r"^<(f\w+)\.(\w+),(.)(\w\w)>\s+(.*)$")
CLOCK = re.compile(r"^<!(\d\d:\d\d)>")


def parse(lines):
    runs, key = [], None
    for line in lines:
        m = LOCUS.match(line.rstrip("\n"))
        if not m:
            continue
        page, num, mark, kind, text = m.groups()
        if (page, kind) != key or kind[0] == "L" and mark == "@":
            key = (page, kind)
            runs.append({"page": page, "type": kind, "labels": []})
        clock = CLOCK.match(text)
        runs[-1]["labels"].append({"locus": f"{page}.{num}", "clock": clock and clock.group(1),
                                   "raw": text[clock.end():] if clock else text})
    return [r for r in runs if r["type"][0] in "LR" and len(r["labels"]) >= 4
            and all(label["clock"] for label in r["labels"])]


def clean(raw):
    s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", raw)
    s = s.replace("<->", " ")
    s = re.sub(r"<[^>]*>", "", s)
    s = s.replace("{", "").replace("}", "").replace(".", " ").replace(",", " ")
    return s.split()


def measure(label):
    words = clean(label["raw"])
    if not words or not all(re.fullmatch(r"[a-z]+", w) for w in words):
        return None
    glyphs = [g for w in words for g in GLYPH.findall(w)]
    return {"len": len(glyphs), "first": glyphs[0], "words": len(words)}


def midranks(values):
    order = sorted(values)
    where = {}
    for i, v in enumerate(order, 1):
        where.setdefault(v, []).append(i)
    return [sum(where[v]) / len(where[v]) for v in values]


def centred(values):
    mean = sum(values) / len(values)
    return [v - mean for v in values]


def prepared(rings, field):
    out = []
    for ring in rings:
        kept = [(i, m) for i, m in enumerate(ring["m"], 1) if m]
        x = centred(midranks([i for i, _ in kept]))
        y = centred(midranks([m[field] for _, m in kept]))
        norm = math.sqrt(sum(map(mul, x, x)) * sum(map(mul, y, y)))
        out.append((x, y, norm, len(kept)))
    return out


def rhos(prep):
    return [sum(map(mul, x, y)) / norm if norm else 0.0 for x, y, norm, _ in prep]


def trend(rings, draws, rng, field="len"):
    prep = prepared(rings, field)
    total = sum(n for *_, n in prep)
    parts = [(x, list(y), n / norm / total) for x, y, norm, n in prep if norm]
    obs = sum(k * sum(map(mul, x, y)) for x, y, k in parts)
    shuffle = rng.shuffle
    bar = abs(obs) - 1e-12
    hits, s1, s2 = 0, 0.0, 0.0
    for _ in range(draws):
        stat = 0.0
        for x, y, k in parts:
            shuffle(y)
            stat += k * sum(map(mul, x, y))
        s1 += stat
        s2 += stat * stat
        if abs(stat) >= bar:
            hits += 1
    mean = s1 / draws
    return obs, mean, math.sqrt(s2 / draws), (hits + 1) / (draws + 1)


def commonest(ring):
    counts = Counter(m["first"] for m in ring["m"] if m)
    top = max(counts.values())
    return sorted(g for g, c in counts.items() if c == top)


def opening(rings, rule):
    obs, probs, flags = 0, [], []
    for ring in rings:
        top = commonest(ring)
        hit = [rule(m["first"], top) for m in ring["m"] if m]
        first = ring["m"][0]
        flags.append(int(rule(first["first"], top)) if first else None)
        if first:
            obs += hit[0]
            probs.append(sum(hit) / len(hit))
    law = [1.0]
    for q in probs:
        law = [a * (1 - q) + b * q for a, b in zip(law + [0.0], [0.0] + law)]
    p = sum(v for v in law if v <= law[obs] * (1 + 1e-9))
    return obs, len(probs), sum(probs), min(p, 1.0), flags


def union(g, top):
    return g in GALLOWS or g in top


def gallows_only(g, top):
    return g in GALLOWS


def commonest_only(g, top):
    return g in top


def measured(rings):
    for ring in rings:
        ring["m"] = [measure(label) for label in ring["labels"]]
    return rings


def synthetic(rings, mode, rng):
    lines = []
    for number, ring in enumerate(rings):
        texts = [label["raw"] for label in ring["labels"]]
        slots = [i for i, m in enumerate(ring["m"]) if m]
        moved = [texts[i] for i in slots]
        rng.shuffle(moved)
        for i, raw in zip(slots, moved):
            texts[i] = raw
        n = len(texts)
        for i, raw in enumerate(texts):
            words = clean(raw)
            readable = measure({"raw": raw}) is not None
            if readable:
                glyphs = [GLYPH.findall(w) for w in words]
                if mode == "trim" and rng.random() < i / (n - 1):
                    if sum(map(len, glyphs)) > 1:
                        glyphs[-1].pop()
                if mode == "open" and i == 0:
                    others = Counter(measure({"raw": t})["first"]
                                     for t in texts[1:] if measure({"raw": t}))
                    glyphs[0][0] = min(RARE, key=lambda g: (others[g], rng.random()))
                raw = ".".join("".join(g) for g in glyphs if g)
            lines.append(f"<f{number + 1}r.{i + 1},&Lz> <!00:00>{raw}")
        lines.append("#")
        lines.append(f"<f{number + 1}r.{n + 1},@Cc> <!00:00>x")
    return lines


def controls(rings, files, draws, out):
    plain = {"C1": 0, "C2": 0}
    opened = {"C2": 0, "C3": 0}
    for number in range(files):
        seed = 13131 + number
        for name, mode in (("C1", "trim"), ("C2", "plain"), ("C3", "open")):
            made = measured(parse(synthetic(rings, mode, random.Random(seed))))
            assert [len(r["labels"]) for r in made] == [len(r["labels"]) for r in rings]
            if name != "C3":
                p = trend(made, draws, random.Random(seed))[3]
                plain[name] += p < 0.01
            if name != "C1":
                opened[name] += opening(made, union)[3] < 0.005
    out("control_C1_length_share", plain["C1"] / files)
    out("control_C2_length_share", plain["C2"] / files)
    out("control_C2_opening_share", opened["C2"] / files)
    out("control_C3_opening_share", opened["C3"] / files)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    ap.add_argument("outdir", type=Path)
    ap.add_argument("--draws", type=int, default=200000)
    ap.add_argument("--files", type=int, default=400)
    ap.add_argument("--file-draws", type=int, default=4000)
    args = ap.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    rows = []

    def out(name, value):
        if isinstance(value, float):
            value = f"{value:.6f}"
        rows.append(f"{name},{value}")

    rings = measured(parse(args.data.read_text(encoding="latin-1").splitlines()))
    zodiac = [r for r in rings if r["type"] == "Lz"]
    other = [r for r in rings if r["type"] != "Lz"]
    readable = [m for r in rings for m in r["m"] if m]
    out("rings", len(rings))
    out("rings_zodiac", len(zodiac))
    out("rings_other", len(other))
    out("zodiac_pages", len({r["page"] for r in zodiac}))
    out("labels", sum(len(r["labels"]) for r in rings))
    out("unreadable", sum(len(r["labels"]) for r in rings) - len(readable))

    rng = random.Random(1313)
    for name, group, field in (("length", rings, "len"), ("zodiac", zodiac, "len"),
                               ("other", other, "len"), ("words", rings, "words")):
        draws = args.draws if name == "length" else args.draws // 2
        obs, mean, sd, p = trend(group, draws, rng, field)
        out(f"{name}_rho", obs)
        out(f"{name}_null_mean", mean)
        out(f"{name}_null_sd", sd)
        out(f"{name}_p", p)

    fifths = [[] for _ in range(5)]
    firsts = []
    for ring in rings:
        n = len(ring["m"])
        for i, m in enumerate(ring["m"]):
            if m:
                fifths[min(4, 5 * i // (n - 1))].append(m["len"])
        if ring["m"][0]:
            firsts.append(ring["m"][0]["len"])
    for i, values in enumerate(fifths, 1):
        out(f"fifth{i}_n", len(values))
        out(f"fifth{i}_mean", sum(values) / len(values))
    out("first_label_rings", len(firsts))
    out("first_label_mean", sum(firsts) / len(firsts))
    out("all_label_mean", sum(m["len"] for m in readable) / len(readable))

    flags = None
    for name, rule in (("opening", union), ("gallows", gallows_only), ("commonest", commonest_only)):
        obs, n, expected, p, f = opening(rings, rule)
        flags = flags or f
        out(f"{name}_obs", obs)
        out(f"{name}_rings", n)
        out(f"{name}_expected", expected)
        out(f"{name}_p", p)

    table = ["page,type,n,unreadable,rho,first_glyph,commonest,indicator,first_locus,first_clock"]
    for ring, rho, flag in zip(rings, rhos(prepared(rings, "len")), flags):
        first = ring["m"][0]
        table.append(",".join(map(str, (
            ring["page"], ring["type"], len(ring["m"]), ring["m"].count(None), f"{rho:.4f}",
            first["first"] if first else "", " ".join(commonest(ring)),
            "" if flag is None else flag, ring["labels"][0]["locus"], ring["labels"][0]["clock"]))))
    (args.outdir / "rings.csv").write_text("\n".join(table) + "\n")

    controls(rings, args.files, args.file_draws, out)
    (args.outdir / "values.csv").write_text("name,value\n" + "\n".join(rows) + "\n")


main()
