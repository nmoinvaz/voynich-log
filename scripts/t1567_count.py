#!/usr/bin/env python3
"""T1567: independent recount of T1282 from results/t1567/plan.md."""
import hashlib
import math
import os
import random
import re
import statistics
import sys
import unicodedata
import xml.etree.ElementTree as ET

HOME = os.path.expanduser("~")
DL = os.path.join(HOME, "Source/voynich-log/dl")
VERS = os.path.join(HOME, "Source/voynich-research/research",
                    "2026-11-18-opcheor-paralleles/latin/vers.tsv")
DIOSC = os.path.join(DL, "dioscorides/dioscorides.xml")
EXCHANGES = 1000
PLANTS = 50
REPLICATES = 20
M_SETS = 1000

PAGE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(<!.*>)?\s*$")
LOCUS = re.compile(r"^<f[0-9A-Za-z]+\.[0-9a-z]+,[@+*=&~/!]([A-Z])[0-9a-z]>\s*(.*)$")


def words_of(raw):
    text = re.sub(r"<![^>]*>", "", raw)
    text = text.replace("<->", " ").replace("<~>", " ")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def load_ivtff(name):
    pages = {}
    page = None
    with open(os.path.join(DL, "ivtff", name), encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            head = PAGE.match(line)
            if head:
                meta = dict(re.findall(r"\$([A-Z])=([^ >]+)", head.group(2) or ""))
                page = pages[head.group(1)] = {"meta": meta, "lines": []}
                continue
            locus = LOCUS.match(line)
            if locus and locus.group(1) == "P":
                text = locus.group(2)
                page["lines"].append(("<%>" in text, words_of(text)))
    return pages


def unit(lines):
    """Kept lines of one unit as (height, words)."""
    n = len(lines)
    return [(i / n, words) for i, (first, words) in enumerate(lines, 1) if not first]


def ivtff_sets(pages):
    herbal, other = [], []
    for page in pages.values():
        meta, lines = page["meta"], page["lines"]
        if meta.get("L") != "A" or len(lines) < 6:
            continue
        (herbal if meta.get("I") == "H" else other).append(unit(lines))
    return herbal, other


def macer():
    notices = {}
    with open(VERS, encoding="utf-8") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        number, text = header.index("notice"), header.index("texte_edite")
        for row in handle:
            cells = row.rstrip("\n").split("\t")
            if len(cells) <= text:
                continue
            latin = cells[text].casefold().replace("j", "i").replace("v", "u")
            notices.setdefault(cells[number], []).append(re.findall(r"[a-z]+", latin))
    units = [unit([(i == 0, w) for i, w in enumerate(v)])
             for v in notices.values() if len(v) >= 6]
    return len(notices), units


def chapter_text(element):
    parts = [element.text or ""]
    for child in element:
        tag = child.tag.rsplit("}", 1)[-1]
        nested = tag == "div" and child.get("subtype") == "chapter"
        if tag not in ("note", "head") and not nested:
            parts.append(chapter_text(child))
        parts.append(child.tail or "")
    return "".join(parts)


def dioscorides():
    chapters = [e for e in ET.parse(DIOSC).getroot().iter()
                if e.tag.rsplit("}", 1)[-1] == "div" and e.get("subtype") == "chapter"]
    units = []
    for chapter in chapters:
        text = unicodedata.normalize("NFC", chapter_text(chapter).lower())
        words = "".join(c if c.isalpha() else " " for c in text).split()
        lines = [words[i:i + 10] for i in range(0, len(words), 10)]
        if len(lines) >= 6:
            units.append(unit([(i == 0, w) for i, w in enumerate(lines)]))
    return len(chapters), units


def variance(count, total, squares):
    mean = total / count
    return squares / count - mean * mean


def tested_types(units):
    cover = {}
    for lines in units:
        for word in {w for _, words in lines for w in words if "?" not in w}:
            cover[word] = cover.get(word, 0) + 1
    need = math.ceil(0.2 * len(units))
    return sorted(w for w, c in cover.items() if c >= need)


def run_test(units, seed):
    """Returns types, observed variances, hits and BH-adjusted p."""
    types = tested_types(units)
    index = {w: k for k, w in enumerate(types)}
    m = len(types)
    count = [0] * m
    total = [0.0] * m
    squares = [0.0] * m
    plan = []
    for lines in units:
        slots = [h for h, words in lines for _ in words]
        placed = [index[w] for _, words in lines for w in words if w in index]
        for height, words in lines:
            for w in words:
                k = index.get(w)
                if k is not None:
                    count[k] += 1
                    total[k] += height
                    squares[k] += height * height
        if placed:
            plan.append((slots, placed))
    observed = [variance(count[k], total[k], squares[k]) for k in range(m)]
    bound = [v + 1e-12 for v in observed]
    hits = [0] * m
    rng = random.Random(seed)
    sample = rng.sample
    for _ in range(EXCHANGES):
        total = [0.0] * m
        squares = [0.0] * m
        for slots, placed in plan:
            for k, height in zip(placed, sample(slots, len(placed))):
                total[k] += height
                squares[k] += height * height
        for k in range(m):
            if variance(count[k], total[k], squares[k]) <= bound[k]:
                hits[k] += 1
    p = [(1 + h) / (EXCHANGES + 1) for h in hits]
    order = sorted(range(m), key=lambda k: (p[k], types[k]))
    adjusted = [1.0] * m
    running = 1.0
    for rank in range(m, 0, -1):
        k = order[rank - 1]
        running = min(running, p[k] * m / rank)
        adjusted[k] = running
    return types, observed, hits, adjusted


def plant(units, rng):
    units = [[(h, list(w)) for h, w in lines] for lines in units]
    chosen = rng.sample(range(len(units)), round(0.3 * len(units)))
    height = rng.uniform(0.2, 0.9)
    for u in chosen:
        filled = [(h, w) for h, w in units[u] if w]
        _, words = min(filled, key=lambda pair: (abs(pair[0] - height), pair[0]))
        words[rng.randrange(len(words))] = "PLANT"
    return units, len(chosen), height


def emit(out, key, value):
    out.write(f"{key}\t{value}\n")


def plant_runs(out, outdir, reading, herbal):
    rows = ["plant,units,planted,height,m,hits,adjusted_p"]
    for i in range(PLANTS):
        rng = random.Random(f"t1567:{reading}:plant:{i}")
        units, planted, height = plant(herbal, rng)
        types, _, hits, adjusted = run_test(units, f"t1567:{reading}:plant:{i}:perm")
        k = types.index("PLANT")
        rows.append(f"{i},{len(units)},{planted},{height:.6f},{len(types)},{hits[k]},{adjusted[k]:.6f}")
    with open(os.path.join(outdir, f"plants_{reading}.csv"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(rows) + "\n")
    cells = [r.split(",") for r in rows[1:]]
    sizes = [int(c[4]) for c in cells]
    adj = [float(c[6]) for c in cells]
    emit(out, f"{reading}.plants_found", sum(a < 0.01 for a in adj))
    emit(out, f"{reading}.plants_at_floor", sum(c[5] == "0" for c in cells))
    emit(out, f"{reading}.plant_hits_total", sum(int(c[5]) for c in cells))
    emit(out, f"{reading}.plant_pages", cells[0][2])
    emit(out, f"{reading}.m_min", min(sizes))
    emit(out, f"{reading}.m_max", max(sizes))
    emit(out, f"{reading}.adj_min", f"{min(adj):.6f}")
    emit(out, f"{reading}.adj_max", f"{max(adj):.6f}")

    ends = []
    for r in range(M_SETS):
        found = []
        for i in range(PLANTS):
            units = plant(herbal, random.Random(f"t1567:{reading}:msd:{r}:{i}"))[0]
            found.append(len(tested_types(units)))
        ends.append((min(found), max(found)))
    emit(out, f"{reading}.m_min_sd", f"{statistics.pstdev(e[0] for e in ends):.6f}")
    emit(out, f"{reading}.m_max_sd", f"{statistics.pstdev(e[1] for e in ends):.6f}")


def latin_set(out, rows, name, units):
    types, observed, hits, adjusted = run_test(units, f"t1567:{name}:perm")
    m = len(types)
    floor = [k for k in range(m) if hits[k] == 0]
    emit(out, f"{name}.units", len(units))
    emit(out, f"{name}.types", m)
    emit(out, f"{name}.found", sum(a < 0.01 for a in adjusted))
    emit(out, f"{name}.at_floor", len(floor))
    emit(out, f"{name}.floor_types", " ".join(types[k] for k in floor))
    emit(out, f"{name}.adj_min", f"{min(adjusted):.6f}")
    if "gradus" in types:
        emit(out, f"{name}.gradus_variance", f"{observed[types.index('gradus')]:.6f}")
    for k in range(m):
        rows.append(f"{name},{types[k]},{observed[k]:.6f},{hits[k]},{adjusted[k]:.6f}")
    mins, founds = [], []
    for r in range(REPLICATES):
        adjusted = run_test(units, f"t1567:{name}:rep:{r}")[3]
        mins.append(min(adjusted))
        founds.append(sum(a < 0.01 for a in adjusted))
    emit(out, f"{name}.adj_min_sd", f"{statistics.stdev(mins):.6f}")
    emit(out, f"{name}.rep_adj_min_low", f"{min(mins):.6f}")
    emit(out, f"{name}.rep_adj_min_high", f"{max(mins):.6f}")
    emit(out, f"{name}.rep_found_max", max(founds))


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "values.txt"), "w", encoding="utf-8") as out:
        for path in (os.path.join(DL, "ivtff/ZL3b-n.txt"), os.path.join(DL, "ivtff/IT2a-n.txt"),
                     DIOSC, VERS):
            with open(path, "rb") as handle:
                digest = hashlib.sha256(handle.read()).hexdigest()
            emit(out, f"sha256.{os.path.basename(path)}", digest)
        emit(out, "exchanges", EXCHANGES)
        for reading, name in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
            pages = load_ivtff(name)
            herbal, other = ivtff_sets(pages)
            emit(out, f"{reading}.pages_with_lines", sum(bool(p["lines"]) for p in pages.values()))
            emit(out, f"{reading}.page_headers", len(pages))
            emit(out, f"{reading}.lines", sum(len(p["lines"]) for p in pages.values()))
            emit(out, f"{reading}.herbal_units", len(herbal))
            emit(out, f"{reading}.other_units", len(other))
            plant_runs(out, outdir, reading, herbal)
        rows = ["set,type,variance,hits,adjusted_p"]
        notices, units = macer()
        emit(out, "macer.notices", notices)
        latin_set(out, rows, "macer", units)
        chapters, units = dioscorides()
        emit(out, "dioscorides.chapters", chapters)
        latin_set(out, rows, "dioscorides", units)
        with open(os.path.join(outdir, "latin.csv"), "w", encoding="utf-8") as handle:
            handle.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
