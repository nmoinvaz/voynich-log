"""T1537: independent recount of T681 (reader disagreement before a line's last word).

usage: t1537_recount.py DL_IVTFF OUTDIR [--set name=value ...]
"""
import csv
import ctypes
import json
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE.parent / "results" / "t442" / "t442b_tables.json"
FILES = {"ZL": "ZL3b-n.txt", "GC": "GC2a-n.txt", "IT": "IT2a-n.txt"}
CLASSES = ("o", "closer", "other")
SECTIONS = ("A", "B")
DRAWS = 10000
TRIALS = 20
INF = float("inf")

OPTS = {
    "split": "counts",
    "unseen": "split",
    "nextfirst": "need",
    "atstart": "yes",
    "braces": "keep",
    "tilde": "break",
    "rng": "fresh",
}

PAGE = re.compile(r"^<(f\w+)>\s*(<!.*>)?\s*$")
LOCUS = re.compile(r"^<(f\w+)\.(\w+),(.)(\w\w)(?:;\w+)?>\s*(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
UNIT = re.compile(r"@\d+;|.", re.S)
SEP = re.compile(r"(<->|<~>|\.|,)")


def low_priority():
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)


def words_and_gaps(text, table):
    """Words of a line and the separator of each gap between two: '.', ',' or '-' for a break."""
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<!.*?>|<@[^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "")
    text = re.sub(r"<(?!->|~>)[^>]*>", "", text)
    if OPTS["braces"] == "drop":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    text = re.sub(r"\s+", "", text)
    words, gaps, pending = [], [], ""
    for piece in SEP.split(text):
        if not piece:
            continue
        if SEP.fullmatch(piece):
            if piece == "<->" or (piece == "<~>" and OPTS["tilde"] == "break"):
                pending = "-"
            elif piece == "<~>":
                pending = pending or "."
            else:
                pending = pending or piece
            continue
        if table is not None:
            piece = "".join(table.get(unit, "?") for unit in UNIT.findall(piece))
        if words:
            gaps.append(pending)
        words.append(piece)
        pending = ""
    return words, gaps


def readable(word):
    return re.fullmatch(r"[a-z]+", word) is not None


def read(path, table):
    """Paragraph loci in file order: page, number, language, start and end marks, words, gaps."""
    lines, lang = [], {}
    for number, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        raw = raw.rstrip("\r")
        head = PAGE.match(raw)
        if head:
            found = re.search(r"\$L=(\w)", head.group(2) or "")
            lang[head.group(1)] = found.group(1) if found else None
            continue
        locus = LOCUS.match(raw)
        if not locus:
            continue
        page, num, _, kind, text = locus.groups()
        if not kind.startswith("P") or not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        words, gaps = words_and_gaps(text, table)
        start = "<%>" in text or (locus.group(3) == "@" and OPTS["atstart"] == "yes")
        lines.append(dict(page=page, num=num, lang=lang.get(page), start=start,
                          end="<$>" in text, words=words, gaps=gaps, at=number))
    return lines


def blocks_of(lines):
    """Paragraphs within a page: a new one after an end mark or at a start mark."""
    blocks, previous = [], None
    for line in lines:
        if previous != line["page"] or line["start"]:
            blocks.append([])
        blocks[-1].append(line)
        previous = None if line["end"] else line["page"]
    return blocks


def split_word(block, i, vocab):
    """Whether line i's first word looks like the rest of a word broken across the line end."""
    words = block[i]["words"]
    if not i or not words or not readable(words[0]):
        return False
    earlier = block[i - 1]["words"]
    if not earlier or not readable(earlier[-1]):
        return False
    joined = earlier[-1] + words[0]
    if OPTS["split"] == "join":
        return joined in vocab
    return vocab[joined] > vocab[words[0]] or (OPTS["unseen"] == "split" and not vocab[words[0]])


def filtered(lines):
    """Continuing lines with four or more readable words, split fragments removed."""
    kept = {s: [] for s in SECTIONS}
    for section in SECTIONS:
        own = [line for line in lines if line["lang"] == section]
        vocab = Counter(w for line in own for w in line["words"][1:-1] if readable(w))
        for block in blocks_of(own):
            flags = [split_word(block, i, vocab) for i in range(len(block))]
            for i, line in enumerate(block[:-1]):
                words = line["words"][1:] if flags[i] else line["words"]
                if not words or not readable(words[-1]) or flags[i + 1]:
                    continue
                after = block[i + 1]["words"]
                if OPTS["nextfirst"] == "need" and not (after and readable(after[0])):
                    continue
                if sum(map(readable, words)) >= 4:
                    kept[section].append(line)
    return kept


def glyphs(words):
    return [g for w in words for g in GLYPH.findall(w)]


def boundaries(line):
    """Glyph offset of each gap, with its separators."""
    out, offset = [], 0
    for word, gap in zip(line["words"], line["gaps"]):
        offset += len(GLYPH.findall(word))
        out.append((offset, gap))
    return out


def match(kept, other):
    index = {(l["page"], l["num"]): l for l in other}
    inventory, pairs = {}, []
    for section in SECTIONS:
        paired = full = same = 0
        for base in kept[section]:
            twin = index.get((base["page"], base["num"]))
            if twin is None:
                continue
            paired += 1
            if not (all(map(readable, base["words"])) and all(map(readable, twin["words"]))):
                continue
            full += 1
            if glyphs(base["words"]) != glyphs(twin["words"]):
                continue
            same += 1
            pairs.append((section, base, twin))
        inventory[section] = dict(lines=len(kept[section]), paired=paired, readable=full, same=same)
    return inventory, pairs


def klass(glyph):
    if glyph == "o":
        return "o"
    return "closer" if glyph in ("y", "n", "r", "l", "m", "s", "g") else "other"


def rows(pairs, reverse=False, plain=False, earlier=False):
    """One entry per line with an eligible target: its gaps as (class, disagrees) and the target."""
    out = []
    for section, zl, twin in pairs:
        base, other = (twin, zl) if reverse else (zl, twin)
        there = {offset: gap for offset, gap in boundaries(other)}
        seq = glyphs(base["words"])
        want = len(base["gaps"]) - (2 if earlier else 1)
        gaps, target = [], None
        for i, (offset, gap) in enumerate(boundaries(base)):
            if gap not in ((".",) if plain else (".", ",")) or there.get(offset) == "-":
                continue
            if i == want:
                target = len(gaps)
            gaps.append((klass(seq[offset - 1]), int(offset not in there)))
        if target is not None:
            out.append(dict(section=section, page=base["page"], num=base["num"],
                            at=zl["at"], other_at=twin["at"], gaps=gaps, target=target))
    return out


def summarize(data):
    cells = {k: [0, 0, 0, 0] for k in CLASSES}
    pools = []
    for row in data:
        name, flag = row["gaps"][row["target"]]
        for i, (k, d) in enumerate(row["gaps"]):
            cells[k][(0 if i == row["target"] else 2) + (0 if d else 1)] += 1
        flags = [d for k, d in row["gaps"] if k == name]
        n, m = len(flags), sum(flags)
        if n > 1 and 0 < m < n:
            pools.append((name, n, m, flag, row))
    fixed = {k: cells[k][0] - sum(f for name, _, _, f, _ in pools if name == k) for k in CLASSES}
    return cells, pools, fixed


def odds(cells, a):
    """Mantel-Haenszel OR with the class margins of `cells` and target disagreements `a`."""
    top = bottom = Fraction(0)
    for k in CLASSES:
        a0, b0, c0, d0 = cells[k]
        targets, marked, total = a0 + b0, a0 + c0, a0 + b0 + c0 + d0
        if not total:
            continue
        x = a[k]
        top += Fraction(x * (total - targets - marked + x), total)
        bottom += Fraction((targets - x) * (marked - x), total)
    if bottom:
        return top / bottom
    return INF if top else None


def observed(cells):
    return {k: cells[k][0] for k in CLASSES}


def exchange(rng, pools, fixed):
    a = dict(fixed)
    flags = []
    for name, n, m, _, _ in pools:
        x = int(rng.randrange(n) < m)
        flags.append(x)
        a[name] += x
    return a, flags


SHARED = random.Random(681)


def null_draws(cells, pools, fixed):
    rng = random.Random(681) if OPTS["rng"] == "fresh" else SHARED
    seen, out = {}, []
    for _ in range(DRAWS):
        a, _ = exchange(rng, pools, fixed)
        key = tuple(a[k] for k in CLASSES)
        if key not in seen:
            seen[key] = odds(cells, a)
        out.append(seen[key])
    return out


def tail(draws, value):
    hits = sum(1 for d in draws if d is not None and d >= value)
    return hits, (hits + 1) / (len(draws) + 1)


def exact_tail(cells, pools, fixed, value):
    dist = {k: {fixed[k]: Fraction(1)} for k in CLASSES}
    for name, n, m, _, _ in pools:
        p = Fraction(m, n)
        new = {}
        for x, weight in dist[name].items():
            new[x] = new.get(x, 0) + weight * (1 - p)
            new[x + 1] = new.get(x + 1, 0) + weight * p
        dist[name] = new
    total = Fraction(0)
    for x, px in dist["o"].items():
        for y, py in dist["closer"].items():
            for z, pz in dist["other"].items():
                got = odds(cells, dict(o=x, closer=y, other=z))
                if got is not None and got >= value:
                    total += px * py * pz
    return total


def number(value):
    return None if value is None else float(value)


def compare(data):
    cells, pools, fixed = summarize(data)
    value = odds(cells, observed(cells))
    draws = null_draws(cells, pools, fixed)
    hits, p = tail(draws, value)
    total = [sum(cells[k][i] for k in CLASSES) for i in range(4)]
    return dict(lines=len(data), variable=len(pools), target_d=total[0], other_d=total[2],
                other_gaps=total[2] + total[3], odds=number(value), hits=hits, p=p,
                exact_p=float(exact_tail(cells, pools, fixed, value)), cells=cells,
                call=call(value, p))


def call(value, p):
    if value is None:
        return "undecided"
    if value >= Fraction(3, 2) and p < 0.01:
        return "crowding"
    if value < Fraction(6, 5) or p > 0.05:
        return "none"
    return "undecided"


def controls(data):
    cells, pools, fixed = summarize(data)
    draws = null_draws(cells, pools, fixed)
    rng = random.Random(68101)
    out = []
    for trial in range(1, TRIALS + 1):
        a, flags = exchange(rng, pools, fixed)
        value = odds(cells, a)
        _, p = tail(draws, value)
        eligible = [i for i, x in enumerate(flags) if not x]
        rng.shuffle(eligible)
        planted, moves, reached = dict(a), 0, value
        for i in eligible:
            if reached is not None and reached >= 2:
                break
            planted[pools[i][0]] += 1
            moves += 1
            reached = odds(cells, planted)
        ok = reached is not None and reached >= 2
        _, plant_p = tail(draws, reached)
        out.append(dict(trial=trial, odds=number(value), p=p, moves=moves,
                        plant_odds=number(reached), plant_p=plant_p,
                        found=ok and call(reached, plant_p) == "crowding", false=p < 0.01))
    return out


def main():
    args = sys.argv[1:]
    while "--set" in args:
        i = args.index("--set")
        name, value = args[i + 1].split("=")
        assert name in OPTS, name
        OPTS[name] = value
        del args[i:i + 2]
    low_priority()
    source, out = Path(args[0]), Path(args[1])
    out.mkdir(parents=True, exist_ok=True)
    table = json.loads(TABLE.read_text(encoding="utf-8"))["GC"]
    text = {k: read(source / v, table if k == "GC" else None) for k, v in FILES.items()}
    assert all(text.values())
    kept = filtered(text["ZL"])
    inventory, pairs = {}, {}
    for name in ("GC", "IT"):
        inventory[name], pairs[name] = match(kept, text[name])

    primary = rows(pairs["GC"])
    variants = {
        "ZL vs GC": primary,
        "ZL plain": rows(pairs["GC"], plain=True),
        "GC vs ZL": rows(pairs["GC"], reverse=True),
        "Earlier": rows(pairs["GC"], earlier=True),
        "A": [r for r in primary if r["section"] == "A"],
        "B": [r for r in primary if r["section"] == "B"],
        "ZL vs IT": rows(pairs["IT"]),
    }
    same = {
        "ZL3b on GC sample": rows([(s, z, z) for s, z, _ in pairs["GC"]]),
        "ZL3b on IT sample": rows([(s, z, z) for s, z, _ in pairs["IT"]]),
        "GC2a": rows([(s, t, t) for s, _, t in pairs["GC"]]),
        "IT2a": rows([(s, t, t) for s, _, t in pairs["IT"]]),
    }
    result = dict(
        options=OPTS,
        inventory=inventory,
        self={k: dict(gaps=sum(len(r["gaps"]) for r in v),
                      disagreements=sum(d for r in v for _, d in r["gaps"]))
              for k, v in same.items()},
        comparisons={k: compare(v) for k, v in variants.items()},
        trials=controls(primary),
    )
    result["planted_found"] = sum(t["found"] for t in result["trials"])
    result["unplanted_false"] = sum(t["false"] for t in result["trials"])
    (out / "results.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8",
                                      newline="\n")
    with (out / "lines.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow("section page line zl_row gc_row gaps disagree target_class "
                        "target_disagrees".split())
        for r in primary:
            writer.writerow([r["section"], r["page"], r["num"], r["at"], r["other_at"],
                             len(r["gaps"]), sum(d for _, d in r["gaps"]),
                             *r["gaps"][r["target"]]])
    print(json.dumps(inventory))
    for name, c in result["comparisons"].items():
        print(f"{name:9} lines {c['lines']} var {c['variable']} D {c['target_d']}/{c['other_d']} "
              f"gaps {c['other_gaps']} OR {c['odds']:.4f} p {c['p']:.5f} exact {c['exact_p']:.7f} "
              f"{c['call']}")
    print({k: tuple(v.values()) for k, v in result["self"].items()})
    print("planted", result["planted_found"], "false", result["unplanted_false"])


if __name__ == "__main__":
    main()
