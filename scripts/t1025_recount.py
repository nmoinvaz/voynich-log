"""Independent recount of T880. Usage: python3 -I -B t1025_recount.py DATA_IVTFF TABLES_JSON OUT"""
import bisect
import collections
import ctypes
import hashlib
import itertools
import json
import math
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt", "FG": "FG2a-n.txt", "CD": "CD2a-n.txt"}
LOCUS = re.compile(r"^<([^>.,]+)\.(\d+),([^>]+)>\s*(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
READABLE = re.compile(r"[a-z]+")
# Reviewed code's choice for each step the plans leave unstated; False gives the blind choice.
CONVENTIONS = {"folio_pages_only": True, "bare_brackets_resolved": True, "unit_wise_unreadable": True}
FOLIO = re.compile(r"f\d+[rv]\d?")


def words(text, conv):
    text = re.sub(r"<!.*?>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    colon = "?" if conv["bare_brackets_resolved"] else ""
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)" + colon + r"\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,]", text.strip()) if w]


def render(word, table, conv):
    if table is None:
        return word.lower()
    units = sorted(table, key=len, reverse=True)
    out, i = [], 0
    while i < len(word):
        for u in units:
            if word.startswith(u, i):
                break
        else:
            u = word[i]
        eva = table.get(u, "?")
        if eva == "?" and not conv["unit_wise_unreadable"]:
            return "?"
        out.append(eva)
        i += len(u)
    return "".join(out).lower()


def load(path, table, conv):
    lines = {}
    with open(path, encoding="utf-8") as handle:
        for number, raw in enumerate(handle, 1):
            found = LOCUS.match(raw.rstrip("\r\n"))
            if not found or found[3][1] != "P":
                continue
            if conv["folio_pages_only"] and not FOLIO.fullmatch(found[1]):
                continue
            key = (found[1], int(found[2]))
            assert key not in lines, (path, number)
            lines[key] = ([render(w, table, conv) for w in words(found[4], conv)], number)
    return lines


def readable(word):
    return READABLE.fullmatch(word) is not None


def reference(zl, it):
    total, by_page = collections.Counter(), collections.defaultdict(collections.Counter)
    disputes = []
    stats = collections.Counter()
    stats["unpaired"] = len(set(zl) ^ set(it))
    for key in sorted(set(zl) & set(it)):
        a, b = zl[key][0], it[key][0]
        if len(a) != len(b):
            stats["unequal"] += 1
            continue
        stats["aligned"] += 1
        for slot, (x, y) in enumerate(zip(a, b)):
            if not (readable(x) and readable(y)):
                stats["unreadable"] += 1
            elif x == y:
                stats["identical"] += 1
                total[x] += 1
                by_page[key[0]][x] += 1
            else:
                stats["disputed"] += 1
                disputes.append((key, slot, x, y))
    return total, by_page, disputes, stats


def rank(total, by_page, disputes, stats, remove_page=True):
    ranked = []
    for key, slot, x, y in disputes:
        page = by_page.get(key[0], {}) if remove_page else {}
        fx = total[x] - page.get(x, 0)
        fy = total[y] - page.get(y, 0)
        if fx == fy:
            stats["ties"] += 1
        else:
            ranked.append((key, slot, x, y, fx > fy))
    stats["ranked"] = len(ranked)
    return ranked


def sites(ranked, zl, older):
    kept, loss = [], collections.Counter()
    for key, slot, x, y, zl_more in ranked:
        if key not in older:
            loss["missing"] += 1
            continue
        line, number = older[key]
        if len(line) != len(zl[key][0]):
            loss["unequal"] += 1
            continue
        if line[slot] not in (x, y):
            loss["neither"] += 1
            continue
        equal = len(GLYPH.findall(x)) == len(GLYPH.findall(y))
        kept.append((key, slot, zl_more, line[slot] == x, equal, zl[key][1], number))
    loss["kept"] = len(kept)
    return kept, loss


def margins(kept):
    pages = collections.defaultdict(lambda: [0, 0, 0, 0])
    for key, _, zl_more, older_zl, *_ in kept:
        row = pages[key[0]]
        row[0] += 1
        row[1] += zl_more
        row[2] += older_zl
        row[3] += zl_more and older_zl
    return {page: tuple(row) for page, row in pages.items()}


def distribution(pages):
    dist = {0: 1}
    for n, k, m, _ in pages:
        step = {x: math.comb(k, x) * math.comb(n - k, m - x)
                for x in range(max(0, m - (n - k)), min(k, m) + 1)}
        new = collections.defaultdict(int)
        for a, wa in dist.items():
            for b, wb in step.items():
                new[a + b] += wa * wb
        dist = dict(new)
    return dist


def score(kept):
    pages = margins(kept)
    rows = pages.values()
    count = len(kept)
    x = sum(r[3] for r in rows)
    common = sum(n - k - m + 2 * j for n, k, m, j in rows)
    expected_x = sum(Fraction(k * m, n) for n, k, m, _ in rows)
    expected = sum(n - k - m for n, k, m, _ in rows) + 2 * expected_x
    dist = distribution(rows)
    total = sum(dist.values())
    assert total == math.prod(math.comb(n, m) for n, _, m, _ in rows)
    tail = sum(w for v, w in dist.items() if v >= x)
    cutoff = next(c for c in sorted(dist) if 20 * sum(w for v, w in dist.items() if v >= c) <= total)
    false = Fraction(sum(w for v, w in dist.items() if v >= cutoff), total)
    tilted = {v: w * 4 ** v for v, w in dist.items()}
    power = Fraction(sum(w for v, w in tilted.items() if v >= cutoff), sum(tilted.values()))
    frozen = sorted((page, k, n - k, m) for page, (n, k, m, _) in pages.items())
    return {
        "sites": count, "common": common, "share": 100 * Fraction(common, count),
        "expected_share": 100 * expected / count, "p": Fraction(tail, total),
        "pages": len(pages),
        "variable": sum(min(k, m) > max(0, m - (n - k)) for n, k, m, _ in rows),
        "x": x, "expected_x": expected_x,
        "digest": hashlib.sha256(repr(frozen).encode()).hexdigest(),
        "cutoff": cutoff, "false": false, "power": power,
    }


def toy_control():
    pages = [(5, 2, 3, 0), (4, 4, 1, 0), (6, 3, 2, 0)]
    brute = collections.Counter({0: 1})
    for n, k, m, _ in pages:
        step = collections.Counter(sum(i < k for i in pick) for pick in itertools.combinations(range(n), m))
        new = collections.Counter()
        for a, wa in brute.items():
            for b, wb in step.items():
                new[a + b] += wa * wb
        brute = new
    return dict(brute) == distribution(pages)


def fixed(value, places):
    scaled = round(value * 10 ** places)
    return f"{scaled // 10 ** places}.{scaled % 10 ** places:0{places}d}"


def side_rows(zl, it, older):
    row = collections.Counter()
    for key in set(zl) & set(it) & set(older):
        a, b, c = zl[key][0], it[key][0], older[key][0]
        if not len(a) == len(b) == len(c):
            continue
        for x, y, z in zip(a, b, c):
            if x != y:
                row["positions"] += 1
                row["zl" if z == x else "it" if z == y else "neither"] += 1
    return "/".join(str(row[k]) for k in ("positions", "zl", "it", "neither"))


def draws(dists):
    rng, drawn = random.Random(880), {}
    for reader, (dist, cut) in dists.items():
        for odds in (1, 4):
            cdf = list(itertools.accumulate(dist.get(v, 0) * odds ** v for v in range(max(dist) + 1)))
            drawn[reader, odds] = [bisect.bisect_right(cdf, rng.randrange(cdf[-1])) for _ in range(200)]
    return drawn


def differing(zl, it, older, other):
    """Positions where the two renderings of an older file change a pooled side row."""
    def side(x, y, z):
        return "zl" if z == x else "it" if z == y else "neither"
    for key in sorted(set(zl) & set(it) & set(older)):
        a, b, c, d = zl[key][0], it[key][0], older[key][0], other[key][0]
        if not len(a) == len(b) == len(c):
            continue
        for slot, (x, y, z, w) in enumerate(zip(a, b, c, d)):
            if x != y and side(x, y, z) != side(x, y, w):
                yield key, slot, side(x, y, z), side(x, y, w)


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(",".join(str(v) for v in row) + "\n")


def main(data, tables_path, out):
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        assert kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)
    tables = json.loads(Path(tables_path).read_text(encoding="utf-8"))
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    runs = {}
    for name in (None, *CONVENTIONS):
        conv = dict(CONVENTIONS)
        if name:
            conv[name] = False
        runs[name] = evaluate(data, tables, conv)
    checks, site_rows, margin_rows, loaded = runs[None]
    write(out / "checks.csv", checks)
    write(out / "sites.csv", site_rows)
    write(out / "margins.csv", margin_rows)

    effects = [("convention", "check", "reader", "reviewed", "blind", "decides")]
    cases = [("convention", "check", "reader", "zl_case", "older_case", "slot", "reviewed", "blind")]
    for name in CONVENTIONS:
        other = runs[name]
        changed = [(a, b) for a, b in zip(checks, other[0]) if a[3] != b[3]]
        effects += [(name, a[0], a[1], a[3], b[3], a[5]) for a, b in changed] or [(name, "none", "", "", "", "")]
    zl, it = loaded["ZL"], loaded["IT"]
    blind_zl = runs["folio_pages_only"][3]["ZL"]
    for key in sorted(set(blind_zl) - set(zl)):
        cases.append(("folio_pages_only", "reference_unpaired", "both",
                      f"{FILES['ZL']}:{blind_zl[key][1]}", "", "", "skipped", "unpaired"))
    for reader in ("FG", "CD"):
        other = runs["unit_wise_unreadable"][3][reader]
        for key, slot, a, b in differing(zl, it, loaded[reader], other):
            cases.append(("unit_wise_unreadable", "pooled_side_row", reader, f"{FILES['ZL']}:{zl[key][1]}",
                          f"{FILES[reader]}:{loaded[reader][key][1]}", slot + 1, a, b))
    write(out / "unstated.csv", effects)
    write(out / "cases.csv", cases)
    for row in checks[1:]:
        print(row[4], row[5], row[0], row[1], str(row[2])[:16], str(row[3])[:16])
    print(*effects, sep="\n")
    print(collections.Counter(c[:3] for c in cases[1:]))


def evaluate(data, tables, conv):
    loaded = {name: load(Path(data) / file, tables.get(name), conv) for name, file in FILES.items()}
    zl, it = loaded["ZL"], loaded["IT"]

    checks = [("check", "reader", "expected", "observed", "pass", "decides", "case")]

    def check(name, reader, expected, observed, decides=False):
        checks.append((name, reader, expected, observed,
                       "yes" if str(expected) == str(observed) else "no", "yes" if decides else "no", ""))

    total, by_page, disputes, stats = reference(zl, it)
    ranked = rank(total, by_page, disputes, stats)
    for name, expected in (("unpaired", 1), ("unequal", 1166), ("aligned", 2952), ("unreadable", 217),
                           ("identical", 22041), ("disputed", 1614), ("ties", 401), ("ranked", 1213)):
        check("reference_" + name, "both", expected, stats[name])

    want = {
        "FG": dict(side="1154/312/589/253", loss=(64, 379, 109, 661), equal_loss=288, sites=661, common=402,
                   share="60.82", expected="54.9", pages=165, variable=74, x=165, ex="145.57",
                   p="0.00004217", eq_sites=373, eq_common=232, eq_share="62.20", eq_expected="57.3",
                   eq_p="0.01023", cutoff=155, false="0.032374", power="0.999999",
                   digest="011ce830b2e194553ca580dc3b12b011678ad452843100e6f8962e2f79b6b0b8"),
        "CD": dict(side="524/263/134/127", loss=(691, 183, 41, 298), equal_loss=104, sites=298, common=195,
                   share="65.44", expected="56.5", pages=93, variable=32, x=132, ex="118.71",
                   p="0.00002704", eq_sites=194, eq_common=120, eq_share="61.86", eq_expected="53.2",
                   eq_p="0.001354", cutoff=125, false="0.035876", power="0.994610",
                   digest="fa22e69bb905e078fe9b2bf293698e27c7a25d7b784f2a580ff06ef3e3bdb2ac"),
    }
    site_rows = [("reader", "zl_line", "older_line", "page", "locus", "slot",
                  "zl_more", "older_zl", "equal_glyphs")]
    margin_rows = [("reader", "subset", "page", "sites", "zl_more", "older_zl", "both")]
    no_removal = rank(total, by_page, disputes, collections.Counter(), remove_page=False)
    dists = {}
    for reader, w in want.items():
        older = loaded[reader]
        kept, loss = sites(ranked, zl, older)
        check("pooled_side_row", reader, w["side"], side_rows(zl, it, older))
        for name, expected in zip(("missing", "unequal", "neither", "kept"), w["loss"]):
            check("loss_" + name, reader, expected, loss[name])
        equal = [s for s in kept if s[4]]
        check("loss_equal_length", reader, w["equal_loss"], len(kept) - len(equal))
        full, part = score(kept), score(equal)
        dists[reader] = (distribution(margins(kept).values()), full["cutoff"])
        check("sites", reader, w["sites"], full["sites"], True)
        check("common_matches", reader, w["common"], full["common"], True)
        check("share_2dp", reader, w["share"], fixed(full["share"], 2))
        check("expected_share_1dp", reader, w["expected"], fixed(full["expected_share"], 1), True)
        check("pages", reader, w["pages"], full["pages"])
        check("variable_pages", reader, w["variable"], full["variable"])
        check("x", reader, w["x"], full["x"])
        check("expected_x_2dp", reader, w["ex"], fixed(full["expected_x"], 2))
        check("p_4sig", reader, w["p"], fixed(full["p"], len(w["p"]) - 2))
        check("equal_sites", reader, w["eq_sites"], part["sites"], True)
        check("equal_common", reader, w["eq_common"], part["common"], True)
        check("equal_share_2dp", reader, w["eq_share"], fixed(part["share"], 2))
        check("equal_expected_1dp", reader, w["eq_expected"], fixed(part["expected_share"], 1), True)
        check("equal_p_4sig", reader, w["eq_p"], fixed(part["p"], len(w["eq_p"]) - 2))
        check("margin_sha256", reader, w["digest"], full["digest"])
        check("cutoff", reader, w["cutoff"], full["cutoff"])
        check("false_call_rate", reader, w["false"], fixed(full["false"], 6))
        check("power", reader, w["power"], fixed(full["power"], 6))
        without, _ = sites(no_removal, zl, older)
        check("control_no_page_removal_differs", reader, True,
              score(without)["digest"] != full["digest"])
        flipped = [(k, s, not zm, not oz, eq, a, b) for k, s, zm, oz, eq, a, b in kept]
        other = score(flipped)
        check("control_swapped_references", reader, True,
              (other["common"], other["p"]) == (full["common"], full["p"]))
        for k, s, zm, oz, eq, a, b in kept:
            site_rows.append((reader, f"{FILES['ZL']}:{a}", f"{FILES[reader]}:{b}", k[0], k[1], s + 1,
                              int(zm), int(oz), int(eq)))
        for subset, chosen in (("all", kept), ("equal", equal)):
            for page, row in sorted(margins(chosen).items()):
                margin_rows.append((reader, subset, page) + row)
    check("control_toy_exhaustive", "both", True, toy_control())
    drawn = draws(dists)
    for reader, uniform, tilted in (("FG", 6, 200), ("CD", 11, 199)):
        for name, expected, odds in (("uniform", uniform, 1), ("tilted", tilted, 4)):
            check(name + "_calls_of_200", reader, expected,
                  sum(x >= dists[reader][1] for x in drawn[reader, odds]))
    return checks, site_rows, margin_rows, loaded


if __name__ == "__main__":
    main(*sys.argv[1:4])
