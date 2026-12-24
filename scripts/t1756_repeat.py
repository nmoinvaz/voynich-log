"""T1756: does a scribe repeat the abbreviation choice made in the twin token just written?

Method: results/t1756/plan.md.

Usage: t1756_repeat.py check
       t1756_repeat.py counts DL OUT
       t1756_repeat.py calibrate OUT
       t1756_repeat.py forecast OUT PART SCRATCH   then  t1756_repeat.py merge forecast OUT SCRATCH
       t1756_repeat.py control OUT PART SCRATCH    then  t1756_repeat.py merge control OUT SCRATCH
       t1756_repeat.py score DL OUT PART SCRATCH   then  t1756_repeat.py merge score OUT SCRATCH
"""
import hashlib
import math
import random
import sys
from collections import Counter
from itertools import permutations
from operator import add
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1693  # noqa: E402
import t1752_pool as p  # noqa: E402

t, ROOT = p.t, p.ROOT

PERMS, SEED, PARTS, FLOOR = 10000, 1756, 2, p.FLOOR
CALIBRATE_SEED, FORECAST_SEED, NULL_COPY_SEED, POSITIVE_SEED, NEGATIVE_SEED = 17561, 17562, 17563, 17564, 17565
TARGET, CALIBRATION, COPIES, NEED_COPIES, MOST_NULL = 0.02, 200, 1000, 970, 20
DRAWS, NEED_DRAWS, MOST_FALSE = 20, 18, 1
ALPHA, REFUTE, Z01 = 0.01, 0.05, t1693.Z01
PLACES = "fml"
SUBSETS = ("all", "same_word", "different_words", "within_line", "across_line")
T1693_IT2A = {"excess_points": 1.02, "p": 0.0507}
PINS = {
    "scripts/t1752_pool.py": "95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c",
    "scripts/t1693.py": "f9238bc77242134b63ed18ca16138a468c8654f9ae9473fd5c1f60a676b9ad14",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t1752/manuscripts.json": "a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3",
}


def check_pins():
    for name, digest in PINS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")


# tokens

def page_tokens(ms, twins):
    """Per page, its twin tokens in reading order as (place, twin word, abbreviated, line)."""
    out = [[] for _ in ms["pages"]]
    for number, line in enumerate(ms["lines"]):
        words = line[1]
        for i, word in enumerate(words):
            kind = t.type_of(word)
            if kind and kind[0] in twins:
                place = 0 if i == 0 else 2 if i == len(words) - 1 else 1
                out[line[0]].append((place, kind[0], kind[1], number))
    return out


def subset_masks(tokens):
    """One bit mask per SUBSETS entry; bit i stands for the pair of tokens i and i + 1."""
    masks = [0] * len(SUBSETS)
    for i, (a, b) in enumerate(zip(tokens, tokens[1:])):
        same_word, same_line = a[1] == b[1], a[3] == b[3]
        for s, keep in enumerate((True, same_word, not same_word, same_line, not same_line)):
            masks[s] |= keep << i
    return masks


def margins(ids, labels):
    """cell -> (tokens, abbreviated)."""
    size, ones = Counter(ids), Counter(c for c, x in zip(ids, labels) if x)
    return {c: (n, ones[c]) for c, n in size.items()}


# exact moments of the agreement count when forms are permuted within cells

def chance(at, need):
    """Probability that distinct places hold the wanted forms; `need` is [(cell, form)]."""
    taken, out = {}, 1.0
    for cell, form in need:
        n, k = at[cell]
        a, b = taken.get(cell, (0, 0))
        out *= (k - a if form else n - k - b) / (n - a - b)
        taken[cell] = (a + 1, b) if form else (a, b + 1)
    return out


def agree_chance(at, *pairs):
    """Probability that every pair of places agrees; `pairs` are tuples of cells sharing one form."""
    if len(pairs) == 1:
        return sum(chance(at, [(c, x) for c in pairs[0]]) for x in (0, 1))
    first, second = pairs
    return sum(chance(at, [(c, x) for c in first] + [(c, y) for c in second]) for x in (0, 1) for y in (0, 1))


class Shape:
    """The pairs of one page's cell sequence, counted by the cells they join."""

    def __init__(self, ids):
        units = list(zip(ids, ids[1:]))
        self.units = Counter(units)
        self.triples = Counter(zip(ids, ids[1:], ids[2:]))
        adjacent = Counter()
        for (a, b, c), n in self.triples.items():
            adjacent[(a, b), (b, c)] += n
            adjacent[(b, c), (a, b)] += n
        self.apart = {}
        for u, n in self.units.items():
            for v, m in self.units.items():
                count = n * m - (n if u == v else 0) - adjacent[u, v]
                if count:
                    self.apart[u, v] = count
        self.seen = {}

    def moments(self, at):
        """(mean, variance) of the page's agreeing pairs."""
        key = tuple(sorted(at.items()))
        if key not in self.seen:
            e = {u: agree_chance(at, u) for u in self.units}
            mean = sum(n * e[u] for u, n in self.units.items())
            var = sum(n * e[u] * (1 - e[u]) for u, n in self.units.items())
            var += sum(2 * n * (agree_chance(at, (a, b, c)) - e[a, b] * e[b, c])
                       for (a, b, c), n in self.triples.items())
            var += sum(n * (agree_chance(at, u, v) - e[u] * e[v]) for (u, v), n in self.apart.items())
            self.seen[key] = mean, var
        return self.seen[key]


# permutations

def draws(ids, at, masks, rng, perms=PERMS):
    """Per mask, the number of disagreeing pairs in each permutation of the forms within cells."""
    places = {}
    for i, cell in enumerate(ids):
        places.setdefault(cell, []).append(1 << i)
    base, free = 0, []
    for cell, bits in places.items():
        n, k = at[cell]
        if k == n:
            base |= sum(bits)
        elif k:
            # deal the rarer form and flip the cell
            free.append((bits, n, n - k, sum(bits)) if 2 * k > n else (bits, n, k, 0))
    if not free:
        d = base ^ base >> 1
        return [[(d & m).bit_count()] * perms for m in masks]
    out = [[0] * perms for _ in masks]
    pairs, r = list(zip(out, masks)), rng.random
    for j in range(perms):
        x = base
        for bits, n, k, flip in free:
            if k == 1:
                x |= bits[int(r() * n)] ^ flip
            else:
                y = 0
                while k:
                    bit = bits[int(r() * n)]
                    if not y & bit:
                        y |= bit
                        k -= 1
                x |= y ^ flip
        d = x ^ x >> 1
        for row, m in pairs:
            row[j] = (d & m).bit_count()
    return out


def p_of(null, observed):
    """One-sided upper p of the agreements, from disagreement counts."""
    return (1 + sum(x <= observed for x in null)) / (1 + len(null))


# counts

def page_record(tokens, scored, gt):
    ids = [x[0] for x in tokens]
    at = margins(ids, [x[2] for x in tokens])
    return {"places": "".join(PLACES[c] for c in ids), "ones": [at.get(c, (0, 0))[1] for c in range(3)],
            "scored": scored, "gt": gt}


def marked(pages, ms, scored):
    """[(tokens, scored, hand-made)] per page; only the Herne pages carry a hand-made mark."""
    return list(zip(pages, scored, (page.get("gt", False) for page in ms["pages"])))


def corpus_pages(dl):
    """key -> (language, [(tokens, scored, gt)]), after T1752's check of the committed counts."""
    keys, entries = p.committed(ROOT / "results" / "t1752")
    out = {}
    for key, entry, (ms, twins) in zip(keys, entries, p.designs_of(dl, keys, entries)):
        scored = [c[2] >= FLOOR for c in entry["cells"]]
        out[key] = ms["language"], marked(page_tokens(ms, twins), ms, scored)
    return out


def counts_record(language, rows):
    units = Counter()
    for tokens, scored, _ in rows:
        if scored:
            for name, mask in zip(SUBSETS, subset_masks(tokens)):
                units[name] += mask.bit_count()
    chosen = [tokens for tokens, scored, _ in rows if scored]
    return {"language": language, "scored_pages": len(chosen), "scored_tokens": sum(map(len, chosen)),
            "tokens_by_place": {PLACES[c]: sum(x[0] == c for tokens in chosen for x in tokens) for c in range(3)},
            "units": {name: units[name] for name in SUBSETS},
            "pages": [page_record(tokens, scored, gt) for tokens, scored, gt in rows]}


def run_counts(dl, out):
    check_pins()
    records = {key: counts_record(*value) for key, value in corpus_pages(dl).items()}
    total = {name: sum(r["units"][name] for r in records.values()) for name in SUBSETS}
    t.dump(out, "counts.json", {"order": list(records), "manuscripts": records, "units": total})


# planted copies, from counts alone

def copy_pages(out):
    """[(cell ids, abbreviated per cell)] for every scored page, in the committed order."""
    check_pins()
    counted = t.load_json(out, "counts.json")
    pages = []
    for key in counted["order"]:
        for page in counted["manuscripts"][key]["pages"]:
            if page["scored"] and len(page["places"]) > 1:
                pages.append(([PLACES.index(c) for c in page["places"]], page["ones"]))
    return pages


class Copies:
    def __init__(self, pages):
        self.pages = []
        for ids, ones in pages:
            cells = [([i for i, c in enumerate(ids) if c == cell], ones[cell]) for cell in range(3)]
            self.pages.append((ids, cells, Shape(ids)))
        self.units = sum(len(ids) - 1 for ids, _, _ in self.pages)

    def labels(self, c, rng):
        """Forms redealt within cells; then each token takes the one before's form with probability c."""
        out, r = [], rng.random
        for ids, cells, _ in self.pages:
            x = [0] * len(ids)
            for places, k in cells:
                for i in rng.sample(places, k):
                    x[i] = 1
            for i in range(1, len(x)):
                if r() < c:
                    x[i] = x[i - 1]
            out.append(x)
        return out

    def reading(self, labels, variance=True):
        """(agreements, exact mean, exact variance) under the copy's own margins."""
        agree, mean, var = 0, 0.0, 0.0
        for (ids, _, shape), x in zip(self.pages, labels):
            agree += sum(map(int.__eq__, x, x[1:]))
            at = margins(ids, x)
            if variance:
                m, v = shape.moments(at)
                var += v
            else:
                m = sum(n * agree_chance(at, u) for u, n in shape.units.items())
            mean += m
        return agree, mean, var

    def excess(self, c, seed, count):
        total = 0.0
        for k in range(count):
            agree, mean, _ = self.reading(self.labels(c, random.Random(f"{seed}:{k}")), variance=False)
            total += (agree - mean) / self.units
        return total / count

    def score(self, c, seed, k):
        """(excess share, z with a continuity correction) of copy k."""
        agree, mean, var = self.reading(self.labels(c, random.Random(f"{seed}:{k}")))
        return (agree - mean) / self.units, (agree - 0.5 - mean) / math.sqrt(var)

    def permutation(self, labels, rng, perms=PERMS):
        """p of a copy by the same permutations that score the manuscripts."""
        total, observed = [0] * perms, 0
        for (ids, _, _), x in zip(self.pages, labels):
            mask = (1 << len(ids) - 1) - 1
            bits = sum(v << i for i, v in enumerate(x))
            observed += ((bits ^ bits >> 1) & mask).bit_count()
            total = list(map(add, total, draws(ids, margins(ids, x), [mask], rng, perms)[0]))
        return p_of(total, observed)


def run_calibrate(out):
    copies = Copies(copy_pages(out))
    c = t1693.solve(0.0, 0.5, lambda c: copies.excess(c, CALIBRATE_SEED, CALIBRATION) < TARGET)
    t.dump(out, "calibration.json", {"c": c, "target_excess_share": TARGET, "copies": CALIBRATION,
                                     "calibrated_excess_share": copies.excess(c, CALIBRATE_SEED, CALIBRATION)})


def run_forecast(out, part, scratch):
    copies = Copies(copy_pages(out))
    c = t.load_json(out, "calibration.json")["c"]
    data = {}
    for arm, rate, seed in (("planted", c, FORECAST_SEED), ("unplanted", 0.0, NULL_COPY_SEED)):
        data[arm] = [copies.score(rate, seed, k) for k in range(part, COPIES, PARTS)]
    t.dump(scratch, f"forecast_{part}.json", data)


def merge_forecast(out, scratch):
    parts = [t.load_json(scratch, f"forecast_{part}.json") for part in range(PARTS)]
    rows = {arm: [None] * COPIES for arm in ("planted", "unplanted")}
    for part, data in enumerate(parts):
        for arm in rows:
            rows[arm][part::PARTS] = data[arm]
    calibration = t.load_json(out, "calibration.json")
    above = sum(z > Z01 for _, z in rows["planted"])
    false = sum(z > Z01 for _, z in rows["unplanted"])
    data = {"c": calibration["c"], "copies": COPIES, "p_below_01": above, "need": NEED_COPIES,
            "planted_mean_excess_share": math.fsum(e for e, _ in rows["planted"]) / COPIES,
            "planted_min_z": min(z for _, z in rows["planted"]),
            "unplanted_p_below_01": false, "unplanted_most": MOST_NULL,
            "unplanted_mean_excess_share": math.fsum(e for e, _ in rows["unplanted"]) / COPIES,
            "unplanted_mean_z": math.fsum(z for _, z in rows["unplanted"]) / COPIES,
            "unplanted_mean_z_squared": math.fsum(z * z for _, z in rows["unplanted"]) / COPIES,
            "pass": above >= NEED_COPIES and false <= MOST_NULL}
    if above < NEED_COPIES:
        copies = Copies(copy_pages(out))

        def passing(c):
            return sum(copies.score(c, FORECAST_SEED, k)[1] > Z01 for k in range(COPIES))

        c97 = t1693.solve(calibration["c"], 1.0, lambda c: passing(c) < NEED_COPIES)
        data["c_for_97"] = c97
        data["excess_share_for_97"] = copies.excess(c97, FORECAST_SEED, CALIBRATION)
    t.dump(out, "forecast.json", data)


def gates(out, names):
    for name in names:
        if not t.load_json(out, f"{name}.json")["pass"]:
            raise SystemExit(f"{name} missed its bar, so nothing more is run")


def run_control(out, part, scratch):
    gates(out, ("forecast",))
    copies = Copies(copy_pages(out))
    c = t.load_json(out, "calibration.json")["c"]
    data = {}
    for arm, rate, seed in (("planted", c, POSITIVE_SEED), ("unplanted", 0.0, NEGATIVE_SEED)):
        rows = []
        for k in range(part, DRAWS, PARTS):
            labels = copies.labels(rate, random.Random(f"{seed}:{k}"))
            agree, mean, _ = copies.reading(labels, variance=False)
            rows.append({"excess_share": (agree - mean) / copies.units,
                         "p": copies.permutation(labels, random.Random(f"{seed}:{k}:perm"))})
            print(arm, k, "done", flush=True)
        data[arm] = rows
    t.dump(scratch, f"control_{part}.json", data)


def merge_control(out, scratch):
    parts = [t.load_json(scratch, f"control_{part}.json") for part in range(PARTS)]
    data = {"copies": DRAWS, "positive_need": NEED_DRAWS, "negative_most": MOST_FALSE}
    for arm in ("planted", "unplanted"):
        rows = [None] * DRAWS
        for part, found in enumerate(parts):
            rows[part::PARTS] = found[arm]
        data[arm] = {"draws": rows, "p_below_01": sum(r["p"] < ALPHA for r in rows)}
    data["pass"] = data["planted"]["p_below_01"] >= NEED_DRAWS and data["unplanted"]["p_below_01"] <= MOST_FALSE
    t.dump(out, "control.json", data)


# score

def page_sums(rows, by_word, part=0, parts=1, perms=PERMS):
    """Sums over this part's pages, keyed by "key|scored|gt".

    `rows` is [(key, page number, tokens, scored, gt)]. Each page has its own generator, so the sums
    do not depend on the split."""
    groups = {}
    for key, number, tokens, scored, gt in rows[part::parts]:
        if len(tokens) < 2:
            continue
        ids = [(x[0], x[1]) if by_word else x[0] for x in tokens]
        labels = [x[2] for x in tokens]
        at, masks = margins(ids, labels), subset_masks(tokens)
        bits = sum(v << i for i, v in enumerate(labels))
        d = bits ^ bits >> 1
        chances = {u: agree_chance(at, u) for u in set(zip(ids, ids[1:]))}
        expected = [0.0] * len(SUBSETS)
        for i, u in enumerate(zip(ids, ids[1:])):
            for s, mask in enumerate(masks):
                if mask >> i & 1:
                    expected[s] += chances[u]
        rng = random.Random(f"{SEED}:{'word' if by_word else 'place'}:{key}:{number}")
        null = draws(ids, at, masks, rng, perms)
        name = f"{key}|{int(scored)}|{int(gt)}"
        group = groups.setdefault(name, {"units": [0] * len(SUBSETS), "disagree": [0] * len(SUBSETS),
                                         "expected": [[] for _ in SUBSETS],
                                         "null": [[0] * perms for _ in SUBSETS]})
        for s, mask in enumerate(masks):
            group["units"][s] += mask.bit_count()
            group["disagree"][s] += (d & mask).bit_count()
            group["expected"][s].append(expected[s])
            group["null"][s] = list(map(add, group["null"][s], null[s]))
    for group in groups.values():
        group["expected"] = [math.fsum(x) for x in group["expected"]]
    return groups


def reading(groups, subset="all", keys=None, scored=(1,), gt=(0, 1)):
    s = SUBSETS.index(subset)
    chosen = []
    for name in sorted(groups):
        key, is_scored, is_gt = name.split("|")
        if (keys is None or key in keys) and int(is_scored) in scored and int(is_gt) in gt:
            chosen.append(groups[name])
    units = sum(g["units"][s] for g in chosen)
    if not units:
        return {"units": 0, "p": None}
    observed = sum(g["disagree"][s] for g in chosen)
    null = [sum(column) for column in zip(*(g["null"][s] for g in chosen))]
    agree, expected = units - observed, math.fsum(g["expected"][s] for g in chosen)

    def points(agreements):
        return 100 * (agreements - expected) / units

    excess = sorted(points(units - x) for x in null)
    mean = math.fsum(excess) / len(excess)
    return {"units": units, "agree": agree, "expected": expected, "excess_points": points(agree),
            "agree_share": agree / units, "expected_share": expected / units,
            "hits": sum(x <= observed for x in null), "p": p_of(null, observed),
            "null_mean": mean, "null_sd": math.sqrt(math.fsum((x - mean) ** 2 for x in excess) / len(excess)),
            "null_q95": t.t1663.quantile(excess, 95), "null_q99": t.t1663.quantile(excess, 99)}


def verdict(value):
    return "supported" if value < ALPHA else "refuted" if value > REFUTE else "mixed"


def score_rows(pages):
    return [(key, number, tokens, scored, gt) for key, (_, rows) in pages.items()
            for number, (tokens, scored, gt) in enumerate(rows)]


def run_score(dl, out, part, scratch):
    gates(out, ("forecast", "control"))
    pages = corpus_pages(dl)
    committed = t.load_json(out, "counts.json")["manuscripts"]
    for key, value in pages.items():
        if counts_record(*value) != committed[key]:
            raise ValueError(f"{key}: counts differ from the committed file")
    rows = score_rows(pages)
    t.dump(scratch, f"score_{part}.json",
           {"place": page_sums(rows, False, part, PARTS), "word": page_sums(rows, True, part, PARTS),
            "languages": {key: value[0] for key, value in pages.items()}})


def joined(parts):
    out = {}
    for groups in parts:
        for name, g in groups.items():
            if name not in out:
                out[name] = g
                continue
            have = out[name]
            for field in ("units", "disagree", "expected"):
                have[field] = list(map(add, have[field], g[field]))
            have["null"] = [list(map(add, a, b)) for a, b in zip(have["null"], g["null"])]
    return out


def merge_score(out, scratch):
    found = [t.load_json(scratch, f"score_{part}.json") for part in range(PARTS)]
    place, word = joined(f["place"] for f in found), joined(f["word"] for f in found)
    counted = t.load_json(out, "counts.json")
    keys, languages = counted["order"], found[0]["languages"]
    herne = [k for k in keys if languages[k] == "Middle Dutch"]
    deciding = reading(place)
    if deciding["units"] != counted["units"]["all"]:
        raise ValueError("unit count differs from the committed file")
    side = {
        **{name: reading(place, name) for name in SUBSETS[1:]},
        "per_manuscript": {k: reading(place, keys=[k]) for k in keys},
        "without_H1": reading(place, keys=[k for k in keys if k != "H1"]),
        "herne_hand_made_pages": reading(place, keys=herne, gt=(1,)),
        "herne_htr_pages": reading(place, keys=herne, gt=(0,)),
        "all_pages_no_floor": reading(place, scored=(0, 1)),
        "word_held": {name: reading(word, name) for name in SUBSETS},
        "word_held_without_H1": reading(word, keys=[k for k in keys if k != "H1"]),
    }
    t.dump(out, "score.json", {"deciding": deciding, "verdict": verdict(deciding["p"]),
                               "not_deciding": side, "voynich_T1693_IT2a": T1693_IT2A})


def check():
    check_pins()
    # exact mean and variance, and the permutation law, against every order within cells
    rng = random.Random(5)
    for trial in range(60):
        ids = [rng.randrange(3) for _ in range(rng.randrange(2, 9))]
        labels = [rng.randrange(2) for _ in ids]
        at = margins(ids, labels)
        values = []
        orders = [[]]
        for cell in sorted(at):
            where = [i for i, c in enumerate(ids) if c == cell]
            orders = [o + list(zip(where, perm)) for o in orders
                      for perm in permutations([labels[i] for i in where])]
        for o in orders:
            x = dict(o)
            values.append(sum(x[i] == x[i + 1] for i in range(len(ids) - 1)))
        mean = sum(values) / len(values)
        var = sum((v - mean) ** 2 for v in values) / len(values)
        got = Shape(ids).moments(at)
        assert abs(got[0] - mean) < 1e-9 and abs(got[1] - var) < 1e-9, (ids, labels, got, mean, var)
        if trial < 15:
            n = len(ids) - 1
            null = draws(ids, at, [(1 << n) - 1], random.Random(trial), 20000)[0]
            for v in set(values):
                exact = values.count(v) / len(values)
                assert abs(sum(n - x == v for x in null) / len(null) - exact) < 0.015, (ids, labels, v)

    # places, subsets, reading order
    short = ("dē", True, "de")
    full = ("de", False, None)
    ms = {"language": "Middle Dutch", "pages": [{"id": "a", "gt": True}],
          "lines": [(0, [full, ("x", False, None), short]), (0, [short])]}
    tokens = page_tokens(ms, {"de": (5, 5)})[0]
    assert tokens == [(0, "de", 0, 0), (2, "de", 1, 0), (0, "de", 1, 1)], tokens
    assert subset_masks(tokens) == [3, 3, 0, 1, 2]
    unmarked = {**ms, "language": "German", "pages": [{"id": "a"}]}
    assert marked([tokens], unmarked, [True]) == [(tokens, True, False)]

    # a planted habit is found and its absence is not
    pages = [([0] + [1] * 18 + [2], [rng.randrange(2), 9, rng.randrange(2)]) for _ in range(60)]
    copies = Copies(pages)
    assert abs(copies.excess(0.0, 1, 100)) < 0.005 and copies.excess(0.1, 1, 100) > 0.03
    assert copies.score(0.2, 2, 0)[1] > Z01
    assert copies.permutation(copies.labels(0.2, random.Random(1)), random.Random(2), 999) < ALPHA
    null = [copies.permutation(copies.labels(0.0, random.Random(k)), random.Random(k + 99), 199)
            for k in range(40)]
    assert sum(x < 0.05 for x in null) <= 8, null

    # tokens to reading, and the same sums for any split of the pages
    rows = []
    for number in range(30):
        x = [0] * 20
        for i in range(20):
            x[i] = x[i - 1] if i and rng.random() < 0.3 else rng.randrange(2)
        rows.append(("A" if number < 15 else "B", number, [(1, "de", v, i // 5) for i, v in enumerate(x)],
                     True, number % 2 == 0))
    whole = page_sums(rows, False, perms=500)
    split = joined([page_sums(rows, False, part, 2, perms=500) for part in range(2)])
    a, b = reading(whole), reading(split)
    assert a["units"] == 30 * 19 and a["p"] < ALPHA and a == b
    assert reading(whole, "within_line")["units"] == 30 * 16 and reading(whole, "across_line")["units"] == 90
    assert reading(whole, "different_words")["units"] == 0
    assert reading(whole, keys=["A"])["units"] == 15 * 19 and reading(whole, gt=(1,))["units"] == 15 * 19
    assert verdict(0.001) == "supported" and verdict(0.05) == "mixed" and verdict(0.0501) == "refuted"
    print("check passed")


def main():
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    elif phase == "counts":
        run_counts(*args)
    elif phase == "calibrate":
        run_calibrate(*args)
    elif phase in ("forecast", "control"):
        {"forecast": run_forecast, "control": run_control}[phase](args[0], int(args[1]), args[2])
    elif phase == "score":
        run_score(args[0], args[1], int(args[2]), args[3])
    elif phase == "merge":
        {"forecast": merge_forecast, "control": merge_control, "score": merge_score}[args[0]](*args[1:])
    else:
        raise SystemExit(f"unknown step: {phase}")


if __name__ == "__main__":
    main()
