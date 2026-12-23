"""Independent stdlib recount of T654. Usage: DL_IVTFF OUT_DIR [--set key=value ...]"""

import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

TABLE = Path(__file__).resolve().parents[1] / "results/t442/t442b_tables.json"
CONF = {
    "pages": "rv",          # rv | all
    "tilde": "split",       # split | join, alignment reader
    "t632_tilde": "join",   # join | split
    "braces": "keep",       # keep | drop
    "comma": "split",       # split | join
    "space": "drop",        # drop | split, alignment reader
    "para": "code",         # code | tag
    "t632_open": "first_readable",  # first_readable | position1
    "order": "file",        # file | name
    "draw": "choices",      # choices | randrange
    "mix": "sample",        # sample | first_readable
    "repl": "list",         # list | weighted
    "trials": "paired",     # paired | blocks
    "boot_seed": "653",
    "control_seed": "654",
}
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),(.)(.).(?:;\w)?>\s*(.*)$")
HEADER = re.compile(r"^<(f[^.>]+)>\s*(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
WORD = re.compile(r"[a-z]+")
SECTIONS = ("A", "B")


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def read(path):
    """[(page, number, language, marker, raw text)] for paragraph loci, in file order"""
    rows, lang = [], {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = LOCUS.match(line)
        if m:
            page, num, marker, kind, text = m.groups()
            if kind != "P":
                continue
            if CONF["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            rows.append((page, int(num), lang.get(page), marker, text))
            continue
        m = HEADER.match(line)
        if m:
            found = re.search(r"\$L=(\w)", m.group(2))
            lang[m.group(1)] = found.group(1) if found else None
    return rows


def words(text, tilde):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".").replace("<~>", "." if tilde == "split" else "")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    if CONF["braces"] == "drop":
        text = re.sub(r"\{[^}]*\}", "", text)
    text = text.replace("{", "").replace("}", "")
    if CONF["comma"] == "join":
        text = text.replace(",", "")
    if CONF["space"] == "drop":
        text = re.sub(r"\s+", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def convert(word, table):
    return "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", word))


def glyph(word):
    """first glyph of a readable word, else None"""
    return GLYPH.match(word).group() if WORD.fullmatch(word) else None


def load(dl):
    table = json.loads(TABLE.read_text(encoding="utf-8"))["GC"]
    raw = {k: read(Path(dl) / f"{v}.txt") for k, v in
           (("ZL", "ZL3b-n"), ("IT", "IT2a-n"), ("GC", "GC2a-n"))}
    by_key = {}
    for name in ("IT", "GC"):
        d = {}
        for page, num, _, _, text in raw[name]:
            w = words(text, CONF["tilde"])
            d[page, num] = [convert(x, table) for x in w] if name == "GC" else w
        by_key[name] = d
    lines = []
    for page, num, lang, _, text in raw["ZL"]:
        if lang not in SECTIONS:
            continue
        zl = words(text, CONF["tilde"])
        it, gc = by_key["IT"].get((page, num)), by_key["GC"].get((page, num))
        lines.append({"page": page, "num": num, "lang": lang, "text": text,
                      "r": [zl, it or [], gc or []], "present": it is not None and gc is not None})
    return raw, lines


def included(line):
    r = line["r"]
    if not (line["present"] and r[0] and len(r[0]) == len(r[1]) == len(r[2])):
        return False
    ok = [all(glyph(x[i]) for x in r) for i in range(len(r[0]))]
    return ok[0] and any(ok[1:])


def end_ok(line, i):
    return line["present"] and all(x and glyph(x[i]) for x in line["r"])


def agree(line, i):
    return len({glyph(x[i]) for x in line["r"]}) == 1


def by_page(rows):
    """[(first agreeing, last agreeing, lines)] per page"""
    pages = {}
    for line in rows:
        p = pages.setdefault(line["page"], [0, 0, 0])
        p[0] += agree(line, 0)
        p[1] += agree(line, -1)
        p[2] += 1
    keys = sorted(pages) if CONF["order"] == "name" else list(pages)
    return [tuple(pages[k]) for k in keys]


def percentile(values, q):
    h = (len(values) - 1) * q
    i = math.floor(h)
    j = min(i + 1, len(values) - 1)
    return values[i] + (h - i) * (values[j] - values[i])


def bootstrap(pages, rng, draws=2000):
    n = len(pages)
    packed = [(f << 40) | (l << 20) | c for f, l, c in pages]
    index = range(n)
    out = []
    for _ in range(draws):
        if CONF["draw"] == "choices":
            total = sum(rng.choices(packed, k=n))
        else:
            total = sum(packed[rng.randrange(n)] for _ in index)
        f, l, c = total >> 40, (total >> 20) & 0xFFFFF, total & 0xFFFFF
        out.append(100 * (f - l) / c)
    out.sort()
    return percentile(out, 0.025), percentile(out, 0.975)


def call(gap, low, high):
    if gap <= -5 and (high < 0 or low > 0):
        return "less reliable"
    if low >= -3 and high <= 3:
        return "as reliable"
    return "undecided"


def row(rows):
    pages = by_page(rows)
    first, last, n = (sum(p[i] for p in pages) for i in range(3))
    low, high = bootstrap(pages, random.Random(int(CONF["boot_seed"])))
    gap = 100 * (first - last) / n
    return {"pages": len(pages), "lines": n,
            "single": sum(min(map(len, line["r"])) == 1 for line in rows),
            "first": first, "last": last, "first_pct": 100 * first / n,
            "last_pct": 100 * last / n, "gap": gap, "low": low, "high": high,
            "call": call(gap, low, high)}


def samples(lines):
    inc = [x for x in lines if included(x)]
    exc = [x for x in lines if not included(x)]
    ends = lambda rows: [x for x in rows if end_ok(x, 0) and end_ok(x, -1)]
    exc_ends = ends(exc)
    multi = [x for x in exc_ends
             if min(map(len, x["r"])) >= 2 and len(set(map(len, x["r"]))) > 1]
    return inc, exc, {"Included": ends(inc), "Excluded": exc_ends, "Unequal-multi": multi}


def control_inventory(lines):
    """ZL lines with both ends readable, as (section, [first glyph of each word or None])"""
    out = []
    for line in lines:
        w = line["r"][0]
        if w and glyph(w[0]) and glyph(w[-1]):
            out.append((line["lang"], [glyph(x) for x in w]))
    return out


def mixes(inv, lines):
    mix = {s: Counter() for s in SECTIONS}
    if CONF["mix"] == "sample":
        for s, g in inv:
            mix[s][g[0]] += 1
    else:
        for line in lines:
            first = next((glyph(w) for w in line["r"][0] if glyph(w)), None)
            if first:
                mix[line["lang"]][first] += 1
    if CONF["repl"] == "list":
        # every occurrence, in line order
        full = {s: [] for s in SECTIONS}
        if CONF["mix"] == "sample":
            for s, g in inv:
                full[s].append(g[0])
        else:
            for line in lines:
                first = next((glyph(w) for w in line["r"][0] if glyph(w)), None)
                if first:
                    full[line["lang"]].append(first)
        return {s: (v, None) for s, v in full.items()}
    return {s: (list(c), list(c.values())) for s, c in mix.items()}


def trial(inv, mix, positions, k, rng, cache):
    """gap in points after replacing k first glyphs among positions [(line, word)]"""
    new = {}
    for i, j in rng.sample(positions, k):
        section, glyphs = inv[i]
        names, weights = mix[section]
        old = glyphs[j]
        if CONF["repl"] == "list":
            if (section, old) not in cache:
                cache[section, old] = [g for g in names if g != old]
            new[i, j] = rng.choice(cache[section, old])
        else:
            keep = [(g, w) for g, w in zip(names, weights) if g != old]
            new[i, j] = rng.choices([g for g, _ in keep], [w for _, w in keep])[0]
    first = last = len(inv)
    for i, j in new:
        first -= j == 0
        last -= j == len(inv[i][1]) - 1
    return 100 * (first - last) / len(inv)


def control_positions(inv):
    opening = [(i, 0) for i in range(len(inv))]
    every = [(i, j) for i, (_, g) in enumerate(inv) for j, x in enumerate(g) if x]
    return opening, every


def controls(inv, mix, rng, trials=20):
    opening, every = control_positions(inv)
    k1, k2 = (len(opening) + 10) // 20, (len(every) + 10) // 20
    a, b, cache = [], [], {}
    if CONF["trials"] == "paired":
        for _ in range(trials):
            a.append(trial(inv, mix, opening, k1, rng, cache))
            b.append(trial(inv, mix, every, k2, rng, cache))
    else:
        a = [trial(inv, mix, opening, k1, rng, cache) for _ in range(trials)]
        b = [trial(inv, mix, every, k2, rng, cache) for _ in range(trials)]
    return {"Opening": {"k": k1, "min": min(a), "max": max(a), "passes": sum(x <= -4 for x in a)},
            "All": {"k": k2, "min": min(b), "max": max(b), "passes": sum(abs(x) < 2 for x in b)}}


def t632_lines(raw_zl):
    """A/B lines of T632's reader: (page, number, section, first-in-paragraph, readable words)"""
    out, seen = [], set()
    for page, num, lang, marker, text in raw_zl:
        if lang not in SECTIONS:
            continue
        w = words(text, CONF["t632_tilde"])
        readable = [x for x in w if WORD.fullmatch(x)]
        start = "<%>" in text or (CONF["para"] == "code" and marker == "@")
        if CONF["para"] == "tag":
            start = start or page not in seen
            seen.add(page)
        elif readable:
            # a start mark on a line with no readable word is lost
            start = start or (page, lang) not in seen
            seen.add((page, lang))
        out.append((page, num, lang, start, readable, w))
    return out


def shares(t632, keep):
    """{section glyph: [opening words, all words]} over later lines in keep"""
    out = {f"{s} {g}": [0, 0] for s in SECTIONS for g in ("y", "t", "ch")}
    for page, num, lang, start, readable, all_words in t632:
        if start or not readable or (keep is not None and (page, num) not in keep):
            continue
        opening = readable[0] if CONF["t632_open"] == "first_readable" else all_words[0]
        for g in ("y", "t", "ch"):
            cell = out[f"{lang} {g}"]
            cell[0] += glyph(opening) == g
            cell[1] += sum(glyph(x) == g for x in readable)
    return out


def run(dl):
    raw, lines = load(dl)
    inc, exc, groups = samples(lines)
    res = {"conf": dict(CONF), "coverage": {}, "rows": {}}
    for label, secs in (("A", "A"), ("B", "B"), ("AB", "AB")):
        sel = lambda rows: [x for x in rows if x["lang"] in secs]
        zl = sel(lines)
        readable = sum(end_ok(x, 0) for x in zl)
        res["coverage"][label] = {
            "zl": len(zl), "readable_start": readable, "fraction": 100 * readable / len(zl),
            "included": len(sel(inc)), "both_in": len(sel(groups["Included"])),
            "excluded": len(sel(exc)), "both_out": len(sel(groups["Excluded"]))}
        for name, rows in groups.items():
            res["rows"][f"{name} {label}"] = row(sel(rows))
    inv = control_inventory(lines)
    zl_first = sum(g[0] == g[0] for _, g in inv)
    res["self"] = {"lines": len(inv), "first": zl_first, "last": zl_first}
    res["controls"] = controls(inv, mixes(inv, lines), random.Random(int(CONF["control_seed"])))
    t632 = t632_lines(raw["ZL"])
    joined = {(x[0], x[1]): [glyph(w) for w in x[4]] for x in t632}
    res["gap_marks"] = sum([glyph(w) for w in x["r"][0] if glyph(w)] != joined[x["page"], x["num"]]
                           for x in lines)
    unanimous = {(x["page"], x["num"]) for x in lines if end_ok(x, 0) and agree(x, 0)}
    res["t632_all"] = shares(t632, None)
    res["t632_unanimous"] = shares(t632, unanimous)
    return res


def configure(args):
    for item in args:
        key, value = item.split("=", 1)
        if key not in CONF:
            raise SystemExit(f"unknown setting {key}")
        CONF[key] = value


def main():
    below_normal()
    dl, out = sys.argv[1], Path(sys.argv[2])
    configure([a for a in sys.argv[3:] if a != "--set"])
    out.mkdir(parents=True, exist_ok=True)
    res = run(dl)
    (out / "recount.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    for key, value in res.items():
        if key != "conf":
            print(key, json.dumps(value))


if __name__ == "__main__":
    main()
