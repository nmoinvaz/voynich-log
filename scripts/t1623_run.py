"""T1623: the mid-line glyph drift in paragraph-first lines against other paragraph lines.

python scripts/t1623_run.py check
python scripts/t1623_run.py pairs|control|score <dl>
"""
import collections
import ctypes
import hashlib
import json
import operator
import os
import random
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("T1623_OUT") or os.path.join(ROOT, "results", "t1623")

FILES = {
    "IT2a": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
    "ZL3b": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
}
PAIRS = ("ch", "o", "t")
LABEL = {"ch": "ch / sh", "o": "o / qo", "t": "t / k"}
MIN_TOKENS = 30
MIN_TWINS = 5
BOOT = 1000
BOOT_SEED = 1623
COPIES = 20
CAL_COPIES = 200
TARGET = 0.04

GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
PAGE = re.compile(r"^<([^.>,]+)>")
LOCUS = re.compile(r"^<([^.>]+)\.[^,>]+,(.)([A-Za-z])[^>]*>\s*(.*)$")


def words_of(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}'\s]", "", text)
    return [tuple(GLYPH.findall(w)) for w in re.split(r"[.,]", text)
            if w and "?" not in w and "!" not in w]


def parse(rows):
    """Paragraphs in file order, each a list of kept lines."""
    lang, units, current, page = {}, [], None, None
    for row in rows:
        row = row.rstrip("\r\n")
        head = PAGE.match(row)
        if head:
            found = re.search(r"\$L=(\w)", row)
            lang[head.group(1)] = found.group(1) if found else None
            continue
        locus = LOCUS.match(row)
        if not locus or locus.group(3) != "P":
            continue
        name, locator, _, text = locus.groups()
        if name != page:
            page, current = name, None
        starts = "<%>" in text
        first = locator == "@" or starts
        if first or current is None:
            current = []
            units.append(current)
        if first or locator == "+":
            words = words_of(text)
            if len(words) >= 4:
                current.append({"first": first, "t1600": locator in "@+", "lang": lang.get(name),
                                "words": words})
        if "<$>" in text:
            current = None
    return [u for u in units if u]


def load(dl, name):
    filename, digest = FILES[name]
    with open(os.path.join(dl, "ivtff", filename), "rb") as handle:
        data = handle.read()
    if hashlib.sha256(data).hexdigest() != digest:
        sys.exit(filename + ": SHA-256 differs from the plan")
    return parse(data.decode("latin-1").split("\n"))


def in_family(word, pair):
    if pair == "t":
        return "t" in word or "cth" in word
    return word[0] == pair


def partners(word, pair):
    if not in_family(word, pair):
        return []
    if pair == "ch":
        return [("sh",) + word[1:]]
    if pair == "o":
        return [("q",) + word]
    swap = {"t": "k", "cth": "ckh"}
    return [word[:i] + (swap[g],) + word[i + 1:] for i, g in enumerate(word) if g in swap]


def twin_list(units, pair):
    counts = collections.Counter(w for u in units for line in u for w in line["words"][1:-1])
    found = set()
    for a in counts:
        for b in partners(a, pair):
            if counts[a] >= MIN_TOKENS and counts.get(b, 0) >= MIN_TOKENS:
                found.add((a, b))
    return [(a, b, counts[a], counts[b]) for a, b in sorted(found)]


class Model:
    """Mid-line words of one file as integer codes, for one glyph pair."""

    def __init__(self, units, pair, twins, keep=lambda line: True):
        columns = collections.defaultdict(list)
        for k, (a, b, _, _) in enumerate(twins):
            columns[a].append(2 * k)
            columns[b].append(2 * k + 1)
        codes = {}
        self.ntwins = len(twins)
        self.fam, self.cols, self.lines = [], [], []
        kept = [[line for line in u if keep(line)] for u in units]
        kept = [u for u in kept if u]
        self.nunits = len(kept)
        for index, unit in enumerate(kept):
            for line in unit:
                mids = []
                for word in line["words"][1:-1]:
                    if word not in codes:
                        codes[word] = len(self.fam)
                        self.fam.append(in_family(word, pair))
                        self.cols.append(tuple(columns.get(word, ())))
                    mids.append(codes[word])
                if any(self.cols[w] for w in mids):
                    self.lines.append((index, 1 if line["first"] else 0, mids))

    def table(self, lines):
        """(group, column) -> paragraph -> [sum of rightwardness, tokens]."""
        out = collections.defaultdict(dict)
        cols = self.cols
        for unit, group, mids in lines:
            span = len(mids) + 1
            for i, w in enumerate(mids):
                for c in cols[w]:
                    cell = out[(group, c)].setdefault(unit, [0.0, 0])
                    cell[0] += (i + 1) / span
                    cell[1] += 1
        return out

    def difference(self, sums, counts):
        """D, twin pairs used and tokens, from per-column sums and counts of one group."""
        total, weight, used = 0.0, 0, 0
        for k in range(self.ntwins):
            na, nb = counts[2 * k], counts[2 * k + 1]
            if na and nb:
                total += (na + nb) * (sums[2 * k] / na - sums[2 * k + 1] / nb)
                weight += na + nb
                used += 1
        return (total / weight if weight else None), used, weight

    def point(self, lines):
        table = self.table(lines)
        out = []
        for group in (1, 0):
            sums, counts = [0.0] * (2 * self.ntwins), [0] * (2 * self.ntwins)
            for c in range(2 * self.ntwins):
                for s, n in table.get((group, c), {}).values():
                    sums[c] += s
                    counts[c] += n
            d, used, tokens = self.difference(sums, counts)
            out.append({"D": d, "twins": used, "tokens": tokens})
        first, other = out
        diff = None if first["D"] is None or other["D"] is None else first["D"] - other["D"]
        return {"first": first, "other": other, "diff": diff}

    def interval(self, lines, draws):
        table = self.table(lines)
        cells = []
        for key in sorted(table):
            units = sorted(table[key])
            cells.append((key, units, [table[key][u][0] for u in units],
                          [table[key][u][1] for u in units]))
        values, dropped = [], 0
        for mult in draws:
            sums = [[0.0] * (2 * self.ntwins) for _ in range(2)]
            counts = [[0] * (2 * self.ntwins) for _ in range(2)]
            for (group, c), units, s, n in cells:
                picked = list(map(mult.__getitem__, units))
                sums[group][c] = sum(map(operator.mul, picked, s))
                counts[group][c] = sum(map(operator.mul, picked, n))
            first = self.difference(sums[1], counts[1])[0]
            other = self.difference(sums[0], counts[0])[0]
            if first is None or other is None:
                dropped += 1
            else:
                values.append(first - other)
        values.sort()
        return {"lo": values[24], "hi": values[-25], "dropped": dropped}


def draws_for(nunits):
    rng = random.Random(BOOT_SEED)
    out = []
    for _ in range(BOOT):
        mult = [0] * nunits
        for _ in range(nunits):
            mult[rng.randrange(nunits)] += 1
        out.append(mult)
    return out


def shuffled(model, seed):
    """A within-line shuffle, and the draws each family word will use in the plant."""
    rng = random.Random(seed)
    out = []
    for unit, group, mids in model.lines:
        mids = mids[:]
        rng.shuffle(mids)
        moves = [(i, rng.random(), rng.random())
                 for i in range(len(mids) - 1, -1, -1) if model.fam[mids[i]]]
        out.append((unit, group, mids, moves))
    return out


def plant(model, copy, p):
    """p maps a group to the probability that its family words move right."""
    fam = model.fam
    out = []
    for unit, group, mids, moves in copy:
        prob = p.get(group, 0.0)
        if prob:
            mids = mids[:]
            for i, u1, u2 in moves:
                if u1 < prob:
                    right = [j for j in range(i + 1, len(mids)) if not fam[mids[j]]]
                    if right:
                        j = right[int(u2 * len(right))]
                        mids[i], mids[j] = mids[j], mids[i]
        out.append((unit, group, mids))
    return out


def calibrate(model, pair, group):
    key = "first" if group == 1 else "other"
    copies = [[row for row in shuffled(model, f"1623:{pair}:cal-{key}:{i}") if row[1] == group]
              for i in range(CAL_COPIES)]

    def mean(p):
        values = [model.point(plant(model, c, {group: p}))[key]["D"] for c in copies]
        return sum(values) / len(values)

    top = mean(1.0)
    if top < TARGET:
        return 1.0, top
    low, high = 0.0, 1.0
    for _ in range(20):
        mid = (low + high) / 2
        if mean(mid) < TARGET:
            low = mid
        else:
            high = mid
    return high, mean(high)


def text_of(word):
    return "".join(word)


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as handle:
        handle.write(content)


def write_json(name, data):
    write(name, json.dumps(data, indent=1, sort_keys=True) + "\n")


def read_json(name):
    with open(os.path.join(OUT, name), encoding="utf-8") as handle:
        return json.load(handle)


def committed_twins(units, name, pair):
    stored = [(tuple(GLYPH.findall(a)), tuple(GLYPH.findall(b)), na, nb)
              for a, b, na, nb in read_json("pairs.json")[name][pair]]
    if stored != twin_list(units, pair):
        sys.exit("pairs.json differs from the recomputed list")
    return stored


def run_pairs(dl):
    out, md = {}, ["# T1623 twin pairs", "",
                   "Mid-line token counts over all paragraph lines, listed before any position is computed.", ""]
    for name in FILES:
        units = load(dl, name)
        lines = [line for u in units for line in u]
        md += [f"## {name}", "",
               f"{len(units)} paragraphs, {sum(l['first'] for l in lines)} first lines and "
               f"{sum(not l['first'] for l in lines)} other lines with 4 or more words.", "",
               "| Pair | Twins | A / B (tokens) |", "|---|---:|---|"]
        out[name] = {}
        for pair in PAIRS:
            twins = twin_list(units, pair)
            out[name][pair] = [[text_of(a), text_of(b), na, nb] for a, b, na, nb in twins]
            listed = ", ".join(f"{text_of(a)} {na} / {text_of(b)} {nb}" for a, b, na, nb in twins)
            md.append(f"| {LABEL[pair]} | {len(twins)} | {listed} |")
        md.append("")
    write_json("pairs.json", out)
    write("pairs.md", "\n".join(md))


KINDS = ("positive", "unplanted", "same-drift")


def run_control(dl):
    units = load(dl, "IT2a")
    out = {}
    for pair in PAIRS:
        twins = committed_twins(units, "IT2a", pair)
        if len(twins) < MIN_TWINS:
            out[pair] = {"state": "undecided", "twins": len(twins)}
            continue
        model = Model(units, pair, twins)
        draws = draws_for(model.nunits)
        p1, mean1 = calibrate(model, pair, 1)
        p0, mean0 = calibrate(model, pair, 0)
        probs = {"positive": {1: p1}, "unplanted": {}, "same-drift": {1: p1, 0: p0}}
        entry = {"twins": len(twins), "p_first": p1, "p_other": p0, "cal_mean_first": mean1,
                 "cal_mean_other": mean0, "copies": {}, "above": {}, "below": {}}
        for kind in KINDS:
            rows = []
            for i in range(COPIES):
                lines = plant(model, shuffled(model, f"1623:{pair}:{kind}:{i}"), probs[kind])
                got = model.point(lines)
                row = {"D_first": got["first"]["D"], "D_other": got["other"]["D"], "diff": got["diff"]}
                row.update(model.interval(lines, draws))
                rows.append(row)
            entry["copies"][kind] = rows
            entry["above"][kind] = sum(r["lo"] > 0 for r in rows)
            entry["below"][kind] = sum(r["hi"] < 0 for r in rows)
            print(pair, kind, entry["above"][kind], entry["below"][kind], file=sys.stderr, flush=True)
        ok = (entry["above"]["positive"] >= 18
              and all(entry["above"][k] + entry["below"][k] <= 3 for k in KINDS[1:]))
        entry["state"] = "decidable" if ok else "control-failed"
        out[pair] = entry
    write_json("control.json", out)

    md = ["# T1623 control, IT2a", "",
          "Within-line shuffled copies. Positive: +.04 planted in first lines, bar 18 of 20 above 0. "
          "Negative: unplanted, and +.04 in both groups, bar 3 of 20 excluding 0 each.", "",
          "| Pair | p first | p other | Positive above 0 | Positive below 0 | Unplanted excluding 0 | "
          "Same drift excluding 0 | Gate |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    stats = ["", "Mean over the 20 copies.", "", "| Pair | Copy | D first | D other | Difference |",
             "|---|---|---:|---:|---:|"]
    for pair, e in ((p, out[p]) for p in PAIRS):
        if "copies" not in e:
            md.append(f"| {LABEL[pair]} |  |  |  |  |  |  | undecided, {e['twins']} twins |")
            continue
        md.append(f"| {LABEL[pair]} | {e['p_first']:.3f} | {e['p_other']:.3f} | {e['above']['positive']} | "
                  f"{e['below']['positive']} | {e['above']['unplanted'] + e['below']['unplanted']} | "
                  f"{e['above']['same-drift'] + e['below']['same-drift']} | {e['state']} |")
        for kind in KINDS:
            means = [sum(r[k] for r in e["copies"][kind]) / COPIES for k in ("D_first", "D_other", "diff")]
            stats.append(f"| {LABEL[pair]} | {kind} | " + " | ".join(f"{v:+.4f}" for v in means) + " |")
    write("control.md", "\n".join(md + stats) + "\n")


def measure(units, pair, twins, keep=lambda line: True):
    model = Model(units, pair, twins, keep)
    got = model.point(model.lines)
    got.update(model.interval(model.lines, draws_for(model.nunits)))
    return got


def groups_of(units, pair, twins):
    out = {}
    for name in ("A", "B"):
        model = Model(units, pair, twins, lambda line: line["lang"] == name)
        out[name] = model.point(model.lines)
    return out


def verdict_of(states, excluding):
    decidable = [p for p in PAIRS if states[p] == "decidable"]
    if len(decidable) < 2:
        return "control-failed" if "control-failed" in states.values() else "undecided"
    hits = sum(excluding[p] for p in decidable)
    return "supported" if hits >= 2 else "refuted" if hits == 0 else "mixed"


def run_score(dl):
    control = read_json("control.json")
    states = {p: control[p]["state"] for p in PAIRS}
    decidable = [p for p in PAIRS if states[p] == "decidable"]
    out = {"states": states, "IT2a": {}, "ZL3b": {}, "IT2a_t1600_units": {}}
    excluding = {}
    if len(decidable) >= 2:
        for name in ("IT2a", "ZL3b"):
            units = load(dl, name)
            for pair in decidable:
                twins = committed_twins(units, name, pair)
                got = measure(units, pair, twins)
                got["currier"] = groups_of(units, pair, twins)
                out[name][pair] = got
                if name == "IT2a":
                    excluding[pair] = got["lo"] > 0 or got["hi"] < 0
                    narrow = [[line for line in u if line["t1600"]] for u in units]
                    narrow = [u for u in narrow if u]
                    out["IT2a_t1600_units"][pair] = measure(narrow, pair, twin_list(narrow, pair))
    out["verdict"] = verdict_of(states, excluding)
    write_json("score.json", out)

    md = ["# T1623 score", "", f"**Verdict: {out['verdict']}.** IT2a decides.", ""]
    for key, title in (("IT2a", "IT2a (deciding)"), ("ZL3b", "ZL3b (exploratory)"),
                       ("IT2a_t1600_units", "IT2a, `@` and `+` loci only (not deciding)")):
        if not out[key]:
            continue
        md += [f"## {title}", "",
               "| Pair | D first | D other | Difference | 95% low | 95% high | Excludes 0 | "
               "Twins first / other | Tokens first / other |", "|---|---:|---:|---:|---:|---:|---|---|---|"]
        for pair, g in ((p, out[key][p]) for p in PAIRS if p in out[key]):
            md.append(f"| {LABEL[pair]} | {g['first']['D']:+.4f} | {g['other']['D']:+.4f} | {g['diff']:+.4f} | "
                      f"{g['lo']:+.4f} | {g['hi']:+.4f} | {'yes' if g['lo'] > 0 or g['hi'] < 0 else 'no'} | "
                      f"{g['first']['twins']} / {g['other']['twins']} | "
                      f"{g['first']['tokens']} / {g['other']['tokens']} |")
        md.append("")
    for name in ("IT2a", "ZL3b"):
        if not out[name]:
            continue
        md += [f"## {name} by Currier language (not deciding)", "",
               "| Pair | Language | D first | D other | Difference | Tokens first / other |",
               "|---|---|---:|---:|---:|---|"]
        for pair in (p for p in PAIRS if p in out[name]):
            for lang, g in sorted(out[name][pair]["currier"].items()):
                cells = ["" if v is None else f"{v:+.4f}"
                         for v in (g["first"]["D"], g["other"]["D"], g["diff"])]
                md.append(f"| {LABEL[pair]} | {lang} | " + " | ".join(cells) +
                          f" | {g['first']['tokens']} / {g['other']['tokens']} |")
        md.append("")
    write("score.md", "\n".join(md))


def run_check():
    rows = ["<f1r>      <! $L=A>",
            "<f1r.1,@P0>   <%>aa.bb<->cc,dd.e?<!note here>",
            "<f1r.2,+P0>   [o:a]k.{ct}hy.@123;.qo'l<$>",
            "<f1r.3,=Pt>   title",
            "<f1r.4,*P0>   <%>a.b.c.d",
            "<f1r.5,+P0>   a.b.c",
            "<f1r.6,@L0>   a.b.c.d"]
    units = parse(rows)
    assert [[l["first"] for l in u] for u in units] == [[True, False], [True]]
    assert [l["t1600"] for u in units for l in u] == [True, True, False]
    assert units[0][0]["words"] == [("a", "a"), ("b", "b"), ("c", "c"), ("d", "d")]
    assert units[0][1]["words"] == [("o", "k"), ("cth", "y"), ("@123;",), ("q", "o", "l")]
    assert partners(("cth", "o", "t"), "t") == [("ckh", "o", "t"), ("cth", "o", "k")]
    assert partners(("ch", "y"), "ch") == [("sh", "y")]
    assert partners(("o", "l"), "o") == [("q", "o", "l")]
    a, b, x = ("ch", "y"), ("sh", "y"), ("x",)
    toy = [[{"first": True, "lang": "A", "words": [x, b, x, a, x]}],
           [{"first": False, "lang": "A", "words": [x, a, x, b, x]}]]
    model = Model(toy, "ch", [(a, b, 2, 2)])
    got = model.point(model.lines)
    assert got["first"]["D"] == 0.5 and got["other"]["D"] == -0.5 and got["diff"] == 1.0
    moved = plant(model, [(0, 1, model.lines[0][2][:], [(2, 0.0, 0.0)]),
                          (1, 0, model.lines[1][2][:], [(0, 0.0, 0.0)])], {0: 1.0})
    assert moved[0][2] == model.lines[0][2]
    assert moved[1][2] != model.lines[1][2] and model.fam[moved[1][2][1]]
    assert verdict_of(dict(ch="decidable", o="decidable", t="control-failed"),
                      dict(ch=True, o=False)) == "mixed"
    print("check passed")


def lower_priority():
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            sys.exit("could not lower the priority")
    else:
        os.nice(10)


def main():
    lower_priority()
    command = sys.argv[1]
    if command == "check":
        run_check()
    else:
        {"pairs": run_pairs, "control": run_control, "score": run_score}[command](sys.argv[2])


if __name__ == "__main__":
    main()
