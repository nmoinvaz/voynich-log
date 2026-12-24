"""Blind recount. Stages: power (sees no observed openings), observe."""
import collections, csv, math, random, sys, unicodedata
import t1722_load
from t1722_load import IDS, ROOT, load, language, pool

OUT = ROOT / "results" / "t1722"
BLIND = "--blind" in sys.argv
SHOWN = ("-", "=")

def clean(lines):
    """Drop lines with no alphabetic token."""
    return [x for x in lines if x["toks"]]

def split_filter(wid, lines, voc):
    """Return (kept lines as dict(init, block, first), counts)."""
    choices = t1722_load.CHOICES
    endings = SHOWN if "endings" in choices else ("-", "‐", "‑", "⸗", "=", "¬")
    c = collections.Counter(physical=len(clean(lines)))
    out, previous = [], None
    for x in clean(lines):
        toks, why = x["toks"], None
        same = previous is not None and previous["block"] == x["block"]
        first = not same or x["pil"]
        near = same or ("cross-block" in choices and previous is not None)
        if wid[0] == "D":
            if x.get("linked", False) or (near and previous["hyphen"]):
                why = "marked"
        elif wid[0] == "V":
            if same and previous["raw"].endswith("¬"):
                why = "marked"
        elif (same if "first-lines" in choices else not first):
            v = voc[pool(wid)]
            if previous["raw"].endswith(endings):
                why = "marked"
            elif v[previous["toks"][-1] + toks[0]] > v[toks[0]]:
                why = "joined"
            elif not v[toks[0]] and not unicodedata.category(previous["raw"][-1]).startswith("P"):
                why = "rare"
        if why:
            c[why] += 1
            toks = toks[1:]
        previous = x
        if not toks:
            c["empty"] += 1
            continue
        c["first" if first else "later"] += 1
        out.append(dict(init=[t[0] for t in toks], block=x["block"], first=first))
    return out, c

def vocabularies(data):
    voc = collections.defaultdict(collections.Counter)
    for wid, lines in data.items():
        if pool(wid):
            for x in lines:
                voc[pool(wid)].update(x["toks"][1:-1])
    return voc

def table(rows):
    """Letter -> (total, open, expected, variance) over lists of initials."""
    total, opened = collections.Counter(), collections.Counter()
    exp, var = collections.defaultdict(list), collections.defaultdict(list)
    for r in rows:
        n = len(r)
        opened[r[0]] += 1
        for a, k in collections.Counter(r).items():
            total[a] += k
            exp[a].append(k / n)
            var[a].append(k / n * (1 - k / n))
    return {a: (total[a], opened[a], math.fsum(exp[a]), math.fsum(var[a]))
            for a in sorted(total) if total[a] >= 100}

def z(o, e, v):
    return (o - e) / math.sqrt(v) if v > 0 else 0.0

def is_high(o, e, v):
    return o >= 2.4 * e and abs(z(o, e, v)) >= 5

def is_low(o, e, v):
    return o <= 0.4 * e and abs(z(o, e, v)) >= 5

def sized(t):
    hi = {a for a, (_, o, e, v) in t.items() if is_high(o, e, v)}
    lo = {a for a, (_, o, e, v) in t.items() if is_low(o, e, v)}
    return bool(hi) and bool(lo) and len(hi | lo) > 1

def choose(rows):
    t = table(rows)
    only, has = collections.Counter(), collections.Counter()
    for r in rows:
        s = set(r)
        has.update(s)
        if len(s) == 1:
            only.update(s)
    low, high = {}, {}
    for a, (_, _, e, v) in t.items():
        c = math.floor(0.4 * e)
        if c >= only[a] and abs(z(c, e, v)) >= 5:
            low[a] = (e, z(c, e, v))
        c = math.ceil(2.4 * e)
        if c <= has[a] and abs(z(c, e, v)) >= 5:
            high[a] = (e, z(c, e, v))
    pairs = [(low[a][0], high[b][0], a, b) for a in low for b in high if a != b]
    if not pairs:
        return t, None
    _, _, a, b = max(pairs)
    return t, (a, low[a][1], b, high[b][1])

def plant(rows, a, b, t, rng):
    rows = [list(r) for r in rows]
    if "planting" not in t1722_load.CHOICES:
        excess = sum(r[0] == a for r in rows) - math.floor(0.4 * t[a][2])
        for r in rows:
            if excess <= 0:
                break
            if r[0] == a:
                for j, x in enumerate(r):
                    if x != a:
                        r[0], r[j] = x, a
                        excess -= 1
                        break
        need = math.ceil(2.4 * t[b][2]) - sum(r[0] == b for r in rows)
        for r in rows:
            if need <= 0:
                break
            if r[0] != b and b in r:
                j = r.index(b)
                r[0], r[j] = b, r[0]
                need -= 1
        return rows
    opened = sum(r[0] == a for r in rows)
    want = math.floor(0.4 * t[a][2])
    where = [i for i, r in enumerate(rows) if r[0] == a and any(x != a for x in r)]
    rng.shuffle(where)
    for i in where:
        if opened <= want:
            break
        r = rows[i]
        j = rng.choice([j for j, x in enumerate(r) if x != a])
        r[0], r[j] = r[j], r[0]
        opened -= 1
    opened = sum(r[0] == b for r in rows)
    want = math.ceil(2.4 * t[b][2])
    where = [i for i, r in enumerate(rows) if r[0] != b and b in r]
    rng.shuffle(where)
    for i in where:
        if opened >= want:
            break
        r = rows[i]
        j = r.index(b)
        r[0], r[j] = r[j], r[0]
        opened += 1
    return rows

def power(initials, seed=641, runs=20):
    base = [sorted(r) for r in initials]
    t, pair = choose(base)
    rng = random.Random(seed)
    false = found = 0
    for _ in range(runs):
        if "planting" in t1722_load.CHOICES:
            rows = [list(r) for r in base]
            for r in rows:
                rng.shuffle(r)
        else:
            rows = [rng.sample(r, len(r)) for r in base]
        false += sized(table(rows))
        if pair:
            a, _, b, _ = pair
            got = table(plant(rows, a, b, t, rng))
            found += is_low(*got[a][1:]) and is_high(*got[b][1:])
    return len(t), pair, false, found

def controls():
    saved = set(t1722_load.CHOICES)
    t1722_load.CHOICES.update(t1722_load.ALL_CHOICES)
    mk = lambda raw, block=1: dict(raw=raw, block=block, toks=raw.replace("-", "").replace(".", "").split(),
                                   pil=False, mark=None)
    voc = collections.defaultdict(collections.Counter)
    voc["Latin"].update({"a": 9, "domini": 5, "et": 9, "in": 7, "mini": 1})
    lines = [mk("a et do-"), mk("mini et"), mk("a et do"), mk("mini in"), mk("a et."),
             mk("zzz in"), mk("a et"), mk("qqq in")]
    kept, c = split_filter("L1", lines, voc)
    assert (c["marked"], c["joined"], c["rare"]) == (1, 1, 1), c
    rng = random.Random(1)
    syn = [[rng.choice("abcde") for _ in range(8)] for _ in range(2000)]
    n, pair, false, found = power(syn)
    assert pair and false <= 1 and found >= 18, (pair, false, found)
    t1722_load.CHOICES.clear()
    t1722_load.CHOICES.update(saved)
    print("controls: split fixture 1/1/1; synthetic shuffles flagged %d/20, plants %d/20" % (false, found))

def write(name, head, rows):
    if BLIND:
        name = "blind_" + name
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)

def main(stage):
    if BLIND:
        t1722_load.CHOICES.update(t1722_load.ALL_CHOICES)
    controls()
    data = {w: load(w) for w in IDS}
    voc = vocabularies(data)
    kept = {w: split_filter(w, data[w], voc) for w in IDS}
    screen = []
    admitted = []
    for w in IDS:
        rows, c = kept[w]
        later = [r["init"] for r in rows if not r["first"]]
        eligible, pair, false, found = power(later)
        ok = pair is not None and false <= 1 and found >= 18
        admit = ok and len(later) >= 1000
        if admit:
            admitted.append(w)
        a, za, b, zb = pair or ("", None, "", None)
        screen.append([w, c["physical"], c["first"], c["later"], c["marked"], c["joined"] + c["rare"],
                       c["empty"], eligible, a, "" if za is None else "%.3f" % za, b,
                       "" if zb is None else "%+.3f" % zb, false, found,
                       "yes" if ok else "no", "yes" if admit else "no"])
    write("screen.csv", "id physical first later marked guessed empty eligible low low_z high high_z "
          "false found power admit".split(), screen)
    print("screened %d, power %d, admitted %d, latin %d, later %d" % (
        len(screen), sum(r[-2] == "yes" for r in screen), len(admitted),
        sum(language(w) == "Latin" for w in admitted),
        sum(kept[w][1]["later"] for w in admitted)))
    if stage == "power":
        return
    openings, adjacent, passed = [], [], []
    for w in admitted:
        rows = kept[w][0]
        for kind, first in (("Later", False), ("First", True)):
            t = table([r["init"] for r in rows if r["first"] == first])
            for a, (total, o, e, v) in sorted(t.items(), key=lambda kv: (-kv[1][0], kv[0])):
                openings.append([w, kind, a, total, o, "%.3f" % e, "%.3f" % (o / e), "%+.3f" % z(o, e, v)])
            if not first and sized(t):
                passed.append(w)
        blocks = collections.defaultdict(list)
        for r in rows:
            if not ("adjacent" in t1722_load.CHOICES and r["first"]):
                blocks[r["block"]].append(r["init"][0])
        same = expected = 0.0
        for s in blocks.values():
            same += sum(x == y for x, y in zip(s, s[1:]))
            expected += sum(k * (k - 1) for k in collections.Counter(s).values()) / len(s)
        adjacent.append([w, int(same), "%.3f" % expected, "%.3f" % (same / expected)])
    write("openings.csv", "id lines letter total open expected oe z".split(), openings)
    write("adjacent.csv", "id same expected oe".split(), adjacent)
    share = len(passed) / len(admitted)
    call = "ordinary" if share >= 0.25 else "unusual" if not passed else "mixed"
    print("voynich-sized %d/%d: %s" % (len(passed), len(admitted), call))

if __name__ == "__main__":
    main(sys.argv[1])
