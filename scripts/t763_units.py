"""Compare physical edges with the plain and numeric-code paragraph readers."""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
ARGS = sys.argv[5:]
import t328_gap_junction as legacy
import t621_forms as numeric



def check(ok, label):
    if not ok:
        raise ValueError(label)


@dataclass
class Line:
    key: tuple
    lang: str
    words: list
    start: bool
    end: bool
    hand: str
    marked: bool


def parse(rows, braces=True):
    meta, result = {}, []
    for raw in rows:
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if header:
            hand = re.search(r"\$H=(\w+)", raw)
            meta[header[1]] = (header[2], hand[1] if hand else "-")
        loc = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not loc or loc[1] not in meta:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", loc[4]).replace("<->", ".GAP.")
        start, end = "<%>" in text or loc[3] == "@", "<$>" in text
        text = re.sub(r"\{([^}]*)\}", r"\1" if braces else "", re.sub(r"<[^>]*>", "", text))
        words = []
        gap = None
        for j, w in enumerate(re.split(r"[.,]", text)):
            if w == "GAP":
                gap = j
            elif re.fullmatch(r"(?:[a-z]|@[0-9]{3};)+", w):
                words.append((j, w, gap))
                gap = None
        lang, hand = meta[loc[1]]
        result.append(Line((loc[1], int(loc[2])), lang, words, start, end, hand, "<%>" in loc[4]))
    check(len({r.key for r in result}) == len(result), "duplicate locus")
    return result


def selected(line, rare):
    gap = None
    for j, w, marker in line.words:
        if marker is not None:
            gap = marker
        if rare or "@" not in w:
            yield j, w, gap
            gap = None


def standard(rows, rare):
    result = []
    for line in rows:
        words, flags = [], []
        for j, w, gap in selected(line, rare):
            flags.append(gap is not None and bool(words))
            glyphs = []
            for part in re.split(r"(@\d{3};)", w):
                glyphs.extend([part] if part.startswith("@") else legacy.vx.glyphs(part))
            words.append(glyphs)
        if words:
            result.append((line.lang, line.key[0], words, flags, line.start, line.end))
    return result


def positions(rows, rare):
    units = defaultdict(dict)
    pages = defaultdict(list)
    for line in rows:
        words = list(selected(line, rare))
        if words:
            pages[line.key[0]].append((line, words))
    for page, group in pages.items():
        paragraphs = []
        for i, (line, words) in enumerate(group):
            key = line.key
            if not i or line.start or group[i-1][0].end:
                paragraphs.append([])
            paragraphs[-1].append((line, words))
            first, last = words[0][0], words[-1][0]
            units["first"][key] = first
            units["last"][key] = last
            units["edges"][key] = first, last
            if i == 0:
                units["page"][page, 0] = key, first
            if line.marked:
                units["marked-head"][key] = first
            if line.start:
                units["head"][key] = first
            else:
                units["later"][key] = first
            if line.end:
                units["paraend"][key] = last
            else:
                units["continuing"][key] = last
            for index, (_, w, gap) in enumerate(words):
                if index and gap is not None:
                    left, right = words[index-1][0], words[index][0]
                    units["after"][key+(gap,)] = right
                    units["before"][key+(gap,)] = left
                    units["gap"][key+(gap,)] = left, right
            if len(words) >= 2:
                units["multi-first"][key] = first
                units["multi-last"][key] = last
        for i, para in enumerate(paragraphs):
            line, words = para[0]
            if len(para) >= 2:
                units["multi-head"][line.key] = words[0][0]
                units["page-head" if not i else "inner-head"][line.key] = words[0][0]
            if i:
                units["later-head"][line.key] = words[0][0]
            for j, (lo, low) in enumerate(para[1:], 1):
                hi, high = para[j-1]
                key = hi.key+lo.key[1:]
                units["break"][key] = high[-1][0], low[0][0]
                units["pair"][key] = high[0][0], low[0][0]
                if j == 1:
                    units["opening"][key] = high[0][0], low[0][0]
                else:
                    units["inside"][key] = high[0][0], low[0][0]
                    if len(para) >= 4:
                        units["long-inside"][key] = high[0][0], low[0][0]
        for (hi, high), (lo, low) in zip(group, group[1:]):
            key = hi.key+lo.key[1:]
            units["adjacent"][key] = high[0][0], low[0][0]
            units["adjacent-last"][key] = high[-1][0], low[-1][0]
    return units


def compare(a, b, pages):
    old, new = ({k for k in x if k[0] in pages} for x in (a, b))
    shifted = sum(a[k] != b[k] for k in old & new)
    return len(old | new), shifted, len(new-old), len(old-new)


def flag(x):
    return 50*sum(x[1:]) > x[0]


def fixture(fault):
    rows = parse(["<f2r> <! $L=A $H=1>", "<f2r.1,@P0> <%>@123;x.o.o<->@150;.q.z@170;",
                  "<f2r.2,+P0> [a:b].{y}.@170;?.@1;<$>", "<f2r.3,@P0> @133;<$>"])
    a, b = [positions(rows, keep) for keep in (False, True)]
    if fault == "gap":
        b["after"] = a["after"]
    for key in ("head", "last", "after"):
        check(compare(a[key], b[key], {"f2r"}) == ((1, 1, 0, 0) if key == "after" else (2 if key == "head" else 3, 1, 1, 0)), "toy "+key)
    check(len(rows[1].words) == 2 and rows[0].words[1][0] != rows[0].words[2][0], "token identity")
    check(not flag((49 if fault == "edge" else 50, 1, 0, 0)) and flag((49, 0, 1, 0)), "strict bar")


def profiles(repo, fault=None):
    fixture(fault)
    counts = {}
    for name in ("ZL3b", "IT2a"):
        path = repo / f"voynich_20261028/data/{name}-n.txt"
        raw = path.read_text().splitlines()
        for mode in ("normal", "braceless"):
            rows = parse(raw, mode == "normal")
            if mode == "normal":
                check(legacy.lines(path) == standard(rows, False) == numeric.read(raw, False), "plain loader")
                check(numeric.read(raw) == standard(rows, fault != "rare"), "numeric loader")
            a, b = [positions(rows, x) for x in (False, True)]
            for scope in ("All", "A", "B"):
                pages = {r.key[0] for r in rows if scope in ("All", r.lang)}
                for kind in sorted(set(a) | set(b)):
                    counts[name, mode, scope, kind] = compare(a[kind], b[kind], pages)
    for lang, n, k in (("A", 234, 16), ("B", 475, 7)):
        c = counts["ZL3b", "normal", lang, "marked-head"]
        check((c[0], sum(c[1:])) == (n, k), "T760 "+str(c))
    return counts


if __name__ == "__main__":
    report = profiles(Path(sys.argv[1]), ARGS[0] if ARGS else None)
    for (name, mode, scope, kind), vals in report.items():
        if mode == "normal" and scope == "All":
            print(name, kind, vals, flag(vals))
