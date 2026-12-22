"""Compare physical edges with the plain and numeric-code paragraph readers."""
from collections import Counter, defaultdict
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
    section: str


def parse(rows, braces=True, include_untagged=False):
    meta, result = {}, []
    for raw in rows:
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if include_untagged and not header:
            other = re.match(r"<(f\d+[rv]\d?)>", raw)
            if other:
                meta[other[1]] = ("?", "-", "?")
        if header:
            hand = re.search(r"\$H=(\w+)", raw)
            sec = re.search(r"\$I=(\w)", raw)
            meta[header[1]] = (header[2], hand[1] if hand else "-", sec[1] if sec else "?")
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
        lang, hand, sec = meta[loc[1]]
        result.append(Line((loc[1], int(loc[2])), lang, words, start, end, hand, ("<%>" in loc[4] if braces else loc[4].lstrip().startswith("<%>")), sec))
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


def glyph_count(word):
    return sum(1 if part.startswith("@") else len(legacy.vx.glyphs(part))
               for part in re.split(r"(@\d{3};)", word))



def glyphs(w):
    return tuple(g for part in re.split(r"(@\d{3};)", w)
                 for g in ([part] if part.startswith("@") else legacy.vx.glyphs(part)))


def distinct(a, b):
    if a[0] == b[0]:
        return False
    costs = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        prev, costs = costs, [i]
        for j, y in enumerate(b, 1):
            costs.append(min(prev[j]+1, costs[-1]+1, prev[j-1]+(x != y)))
    return costs[-1] > 2


def catchwords(raw, rare):
    """T294 takes all locus types for page order and strips drawing markers."""
    order, tags, pages = [], {}, defaultdict(list)
    for s in raw:
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", s)
        if h:
            order.append(h[1])
            tags[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2])).get("Q")
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?(\w+)>\s*(.*)", s)
        if not m:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4])
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
        indices = [(m[2], j) for j, w in enumerate(re.split("[.,]", text))
                   if re.fullmatch(r"(?:[a-z]|@[0-9]{3};)+" if rare else "[a-z]+", w)]
        if indices:
            pages[m[1]].append((m[3], indices))
    names = [pg for pg in order if pages.get(pg)]
    words = {p: [w for t, w in pages[p] if t.startswith("P")] for p in names}
    out = defaultdict(dict)
    for x, y in zip(names, names[1:]):
        first = tuple(z for row in words[y] for z in row)[:3]
        foot = tuple(words[x][-1][-3:]) if words[x] else ()
        out["catch"][x, y] = foot, first
        if tags[x] != tags[y]:
            out["catch-quire"][x, y] = foot, first
    return out

def positions(rows, rare, order=(), hands=None, untagged=()):
    units = defaultdict(dict)
    pages = defaultdict(list)
    for line in rows:
        words = list(selected(line, rare))
        if words:
            pages[line.key[0]].append((line, words))
    freq = Counter((line.lang, w) for group in pages.values() for line, words in group for _, w, _ in words)
    lengths = {(line.lang, glyph_count(w)) for group in pages.values() for line, words in group
               for i, (_, w, _) in enumerate(words) if i or not line.start}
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
            if not line.marked:
                units["unmarked"][key] = first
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
            if not line.start and glyph_count(words[0][1]) >= 2:
                units["start-form"][key] = first
            if not line.end and glyph_count(words[-1][1]) >= 2:
                units["end-form"][key] = last
            if not line.start and len(words) >= 2:
                units["later-multi"][key] = first
            if len(words) >= 3 and not line.end and words[-1][2] is None:
                units["last-pair-words"][key] = words[-2][0], last
            for z in range(1, len(words)):
                token, w, gap = words[z]
                if gap is not None:
                    if glyph_count(w) >= 2:
                        units["after-form"][key+(gap,)] = token
                    if glyph_count(words[z-1][1]) >= 2:
                        units["before-form"][key+(gap,)] = words[z-1][0]
            if len(words) >= 3:
                units["three-last"][key] = last
            if line.start and glyph_count(words[0][1]) > 1:
                for prefix in ("pf", "tk"):
                    if words[0][1][0] in prefix:
                        units[prefix+"-head"][key] = first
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
            if len(group) >= 4:
                units["page-adjacent"][key] = high[0][0], low[0][0]
                units["page-break"][key] = high[-1][0], low[0][0]
            units["adjacent-last"][key] = high[-1][0], low[-1][0]
        groups = []
        for line, words in group:
            if line.start or not groups:
                groups.append([])
            groups[-1].append((line, words))
        for idx, para in enumerate(groups):
            r, w = para[0]
            size = glyph_count(w[0][1])
            if size >= 4 and (r.lang, size) in lengths:
                units["title"][r.key] = w[0][0]
            later = para[int(r.start):]
            initial = [glyphs(words[0][1]) for _, words in later]
            for j in range(1, len(later)):
                at = later[j][0].key
                for lag in (1, 2):
                    if j >= lag and distinct(initial[j-lag], initial[j]):
                        units[f"distinct-{lag}"][at] = later[j-lag][1][0][0], later[j][1][0][0]
                if j >= 2 and all(distinct(initial[q-1], initial[q]) for q in (j-1, j)):
                    units["distinct-3"][at] = tuple(words[0][0] for _, words in later[j-2:j+1])
            if len(w) > 2 and not re.search("[pf]", w[1][1]):
                units["second"][r.key] = w[1][0]
                if freq[r.lang, w[1][1]] == 1:
                    units["second-once"][r.key] = w[1][0]
            if len(groups) >= 2 and r.section == "H":
                units["plant-later" if idx else "plant-page"][r.key] = w[0][0]
            if r.section == "S":
                units["star-head"][r.key] = w[0][0]
                if sum(len(q) for _, q in para) >= 3:
                    units["recipe-first"][r.key] = w[0][0]
                    units["recipe-last"][r.key] = para[-1][0].key, para[-1][1][-1][0]
            if r.section != "?":
                units["section-"+r.section+"-first"][r.key] = w[0][0]
                units["section-"+r.section+"-last"][r.key] = para[-1][0].key, para[-1][1][-1][0]
            if idx:
                old, tail = groups[idx-1][-1]
                units["cross"][r.key] = old.key, tail[0][0], w[0][0]
            if len(groups) > 1 and len(para) > 1:
                second, head = para[1]
                units["on-break-page"][r.key] = w[0][0], second.key, head[0][0]
            for later, seq in para[1:]:
                h = (hands or {}).get(page)
                if h in ("1", "2", "3", "5"):
                    units["later-"+h][later.key] = seq[0][0]
        # Page, entry and multi-paragraph head windows.
        entries = [para[0] for para in paragraphs if len(para) >= 2]
        sec = group[0][0].section
        if len(entries) >= 2 and len(paragraphs[0]) >= 2:
            for j, (r, w) in enumerate(entries):
                if len(entries) >= 3:
                    units["decline"][r.key] = w[0][0]
                    units["decline-page" if not j else "decline-later"][r.key] = w[0][0]
                if r.lang == "B" and sec in ("H", "B", "S"):
                    which = "recipe" if sec == "S" else "other"
                    units[which+("-later" if j else "-page")][r.key] = w[0][0]
        groups = []
        for r, words in group:
            if r.start or not groups:
                groups.append([])
            groups[-1].extend((r.key, j) for j, _, _ in words)
        for j, window in enumerate(groups[:2]):
            if len(window) < 12:
                continue
            if sum(map(len, groups[:j]))//12 + sum(map(len, groups[j:]))//12 < 2:
                continue
            if sec == "H" or (sec != "?" and not j):
                tag = ("herb-2" if j else "herb-1") if sec == "H" else "other-1"
                units[tag][page, j] = window[0]
                units[tag+"-window"][page, j] = tuple(window[:12])
        for p in paragraphs:
            for j in range(1, len(p)):
                hi, high = p[j-1]
                lo, low = p[j]
                g = [next((w[z][0] for z in range(1, len(w)) if w[z][2] is not None), None)
                     for w in (high, low)]
                tag = "second-pair" if j == 2 else "last-pair" if j == len(p)-1 else "middle-pair"
                key = hi.key+lo.key[1:]
                if j > 1:
                    units[tag][key] = high[0][0], low[0][0]
                if None not in g:
                    units["post-pair"][key] = tuple(g)
                if len(p) >= 3:
                    units["pair3"][key] = high[0][0], low[0][0]
            for j in range(2, len(p)):
                units["triple"][p[j][0].key] = tuple(w[0][0] for r, w in p[j-2:j+1])
    gap_pages = {k[0] for k in units["gap"]}
    units["gap-page-break"] = {k: v for k, v in units["break"].items() if k[0] in gap_pages}
    # Page turns alone include paragraph text on pages without a language tag.
    for line in untagged:
        seq = list(selected(line, rare))
        if seq:
            pages[line.key[0]].append((line, seq))
    for a, b in zip(order, order[1:]):
        if not (a in pages and b in pages) or a[-1].isdigit() or b[-1].isdigit():
            continue
        left, right = int(a[1:-1]), int(b[1:-1])
        if a[-1]+b[-1] == "vr" and left < right:
            kind = "facing"
        elif a[-1]+b[-1] == "rv" and left == right:
            kind = "turned"
        else:
            continue
        up, down = pages[a][-1], pages[b][0]
        units[kind][a, b] = up[0].key, up[1][0][0], down[0].key, down[1][0][0]
    # Reserve only first panels within each layout and side for the leaf screen.
    for lang in ("A", "B"):
        sides = defaultdict(dict)
        subset = {key: value for key, value in units["page-head"].items() if pages[key[0]][0][0].lang == lang}
        for key in sorted(subset, key=lambda k: int(re.split("[rv]", k[0])[-1] or "0")):
            folio, side = re.match(r"f(\d+)([rv])", key[0]).groups()
            sides[folio].setdefault(side, key)
        used = {k for both in sides.values() if len(both) == 2 for k in both.values()}
        for key in set(subset)-used:
            units["untouched"][key] = subset[key]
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
    counts, hands = {}, {}
    for name in ("ZL3b", "IT2a"):
        path = repo / f"voynich_20261028/data/{name}-n.txt"
        raw = path.read_text().splitlines()
        for mode in ("normal", "braceless"):
            rows = parse(raw, mode == "normal")
            if mode == "normal":
                check(legacy.lines(path) == standard(rows, False) == numeric.read(raw, False), "plain loader")
                check(numeric.read(raw) == standard(rows, fault != "rare"), "numeric loader")
            if name == "ZL3b":
                hands = {r.key[0]: r.hand for r in rows}
            order = [m[1] for s in raw if (m := re.match(r"<(f\d+[rv]\d?)>", s))]
            tagged = {r.key[0] for r in rows}
            untagged = [r for r in parse(raw, mode == "normal", True) if r.key[0] not in tagged]
            a, b = [positions(rows, x, order, hands, untagged) for x in (False, True)]
            if mode == "normal":
                a.update(catchwords(raw, False))
                b.update(catchwords(raw, True))
            for scope in ("All", "A", "B"):
                pages = {r.key[0] for r in rows if scope in ("All", r.lang)}
                if scope == "All":
                    pages.update(order)
                for kind in sorted(set(a) | set(b)):
                    if kind.startswith("catch") and scope != "All":
                        continue
                    counts[name, mode, scope, kind] = compare(a[kind], b[kind], pages)
    for lang, n, k in (("A", 234, 16), ("B", 475, 7)):
        c = counts["ZL3b", "normal", lang, "marked-head"]
        check((c[0], sum(c[1:])) == (n, k), "T760 "+str(c))
    for kind, size in (("cross", 516), ("on-break-page", 669), ("facing", 81), ("turned", 86),
                       ("opening", 711), ("second-pair", 649), ("middle-pair", 1459), ("last-pair", 492)):
        val = counts.get(("ZL3b", "normal", "All", kind))
        check(val and val[0] == size, kind+" inventory "+str(val))
    for kind, scope, size in (("gap", "All", 732), ("gap-page-break", "All", 1348),
                              ("title", "A", 203), ("title", "B", 443), ("second", "A", 187),
                              ("second", "B", 421), ("catch", "All", 225), ("catch-quire", "All", 17),
                              ("distinct-3", "A", 620), ("distinct-3", "B", 686)):
        val = counts["ZL3b", "normal", scope, kind]
        check(val[0]-val[2] == size, kind+" "+scope+" original "+str(val))
    return counts


if __name__ == "__main__":
    report = profiles(Path(sys.argv[1]), ARGS[0] if ARGS else None)
    for (name, mode, scope, kind), vals in report.items():
        if mode == "normal" and scope == "All":
            print(name, kind, vals, flag(vals))
