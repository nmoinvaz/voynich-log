"""T1749: independent recount of T1713. Method: results/t1749/plan.md.

Usage: t1749.py check | gates FILE DL OUT | score FILE DL OUT
"""
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from operator import mul
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DRAWS, NULL_SEED, EPS = 10000, 1713, 1e-9
HEADER = re.compile(r"<(f\w+)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f\w+)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
UNIT = re.compile(r"@\d{3};|.")


def words_of(text, table):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<!.*?>|<@[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text)
    text = text.replace("<%>", "").replace("<$>", "").replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    out = []
    for piece in re.split(r"[.,]", text):
        units = UNIT.findall("".join(piece.split()))
        if not units:
            continue
        native = "".join("@" if len(u) > 1 else u for u in units)
        word = "".join(table.get(u, "?") for u in units) if table else "".join(units)
        word = word.replace("'", "")
        if "?" not in word and "?" not in native and "!" not in native:
            out.append(word)
    return out


def load(raw, table):
    meta, lines = {}, []
    for row in raw:
        h = HEADER.match(row)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = LOCUS.match(row.rstrip("\n"))
        if not m or m[3] not in ("@", "+") or not m[4].startswith("P"):
            continue
        words = words_of(m[5], table)
        if len(words) >= 4:
            h = meta.get(m[1], {})
            lines.append((m[1], h.get("L", "?"), h.get("I", "?"), h.get("H", "?"), words))
    return lines


def twin_lists(name):
    pairs = json.loads((REPO / "results/t1607/pairs.json").read_text())["GC2a"]["pairs"]["ch"]
    plume = [(row[0], row[1]) for row in pairs]
    runs, file, kind = {"e": [], "i": []}, None, None
    for row in (REPO / "results/t1679/t1639_pairs.md").read_text().splitlines():
        if row.startswith("## "):
            file = row[3:].strip()
        elif row.startswith("### "):
            kind = row[4]
        elif file == name and row.startswith("| `"):
            a, b = re.findall(r"`(\w+)`", row)[:2]
            if (a, b) != ("aiiin", "aiin"):
                runs[kind].append((a, b))
    return plume, runs


def tokens(name, dl):
    table = None
    if name == "GC2a":
        table = json.loads((REPO / "results/t442/t442b_tables.json").read_text())["GC"]
    with open(Path(dl) / "ivtff" / f"{name}-n.txt", encoding="utf-8") as f:
        lines = load(f, table)
    plume, runs = twin_lists(name)
    pmap, rmap = {}, {}
    for ch, sh in plume:
        pmap[ch], pmap[sh] = (ch, 0), (ch, 1)
    for kind, twins in runs.items():
        for longer, shorter in twins:
            for word, y in ((longer, 1), (shorter, 0)):
                rmap.setdefault(word, []).append((kind, longer + "/" + shorter, y))
    out, pages = [], {}
    for page, lang, section, hand, words in lines:
        pages.setdefault(page, (lang, section, hand))
        n = len(words)
        for i in range(1, n - 1):
            w = words[i]
            fifth = 5 * i // (n - 1)
            p, r = pmap.get(w), rmap.get(w, [])
            if p or r:
                out.append((page, fifth, p, r))
    return out, pages, len(lines), (len(plume), len(runs["e"]), len(runs["i"]))


def entries(toks, pages, kinds=("e", "i"), drop_shared=False, split=False):
    """Two lists, plume and run, of (page, stratum, y, shared)."""
    plume, run = [], []
    for page, fifth, p, r in toks:
        lang, section, hand = pages[page]
        group = (lang, section, hand) if split else (lang,)
        mine = [x for x in r if x[0] in kinds]
        shared = bool(p and mine)
        if shared and drop_shared:
            continue
        if p:
            plume.append((page, group + ("ch", p[0], fifth), p[1], shared))
        for kind, twin, y in mine:
            run.append((page, group + (kind, twin, fifth), y, shared))
    return plume, run


def cells(ents):
    """page -> [n, E, V, O]."""
    size, ones = Counter(), Counter()
    local = Counter()
    for page, s, y, _ in ents:
        size[s] += 1
        ones[s] += y
        local[page, s] += 1
    out = defaultdict(lambda: [0, 0.0, 0.0, 0])
    for (page, s), n in local.items():
        big, k = size[s], ones[s]
        c = out[page]
        c[0] += n
        c[1] += n * k / big
        if big > 1:
            c[2] += n * (big - n) * k * (big - k) / (big * big * (big - 1))
    for page, _, y, _ in ents:
        out[page][3] += y
    return out


class Frame:
    """The entered pages, their weights and the fixed permutations."""

    def __init__(self, plume, run, pages, floors=False, only=None, perm_split=False, draws=DRAWS):
        cp, cr = cells(plume), cells(run)
        self.pages = []
        for page in pages:
            if page not in cp or page not in cr or (only and pages[page][0] != only):
                continue
            a, b = cp[page], cr[page]
            if floors:
                ok = a[2] >= 2 - EPS and b[2] >= 1 - EPS
            else:
                ok = a[0] >= 10 and b[0] >= 10 and a[2] > EPS and b[2] > EPS
            if ok:
                self.pages.append(page)
        self.stat = {page: ((cp[page][1], cp[page][2]), (cr[page][1], cr[page][2])) for page in self.pages}
        self.w = [cp[p][0] + cr[p][0] for p in self.pages]
        groups = defaultdict(list)
        for i, page in enumerate(self.pages):
            groups[pages[page] if perm_split else pages[page][:1]].append(i)
        rng = random.Random(NULL_SEED)
        self.perms = []
        for _ in range(draws):
            perm = list(range(len(self.pages)))
            for key in sorted(groups):
                shuffled = groups[key][:]
                rng.shuffle(shuffled)
                for i, j in zip(groups[key], shuffled):
                    perm[i] = j
            self.perms.append(perm)

    def z(self, side, ones):
        out = []
        for page in self.pages:
            e, v = self.stat[page][side]
            out.append((ones[page] - e) / math.sqrt(v))
        return out

    def prepare(self, x, y):
        w = self.w
        total = sum(w)
        mx = sum(map(mul, w, x)) / total
        a = [wi * (xi - mx) for wi, xi in zip(w, x)]
        sxx = sum(ai * (xi - mx) for ai, xi in zip(a, x))
        wy = list(map(mul, w, y))
        return total, a, sxx, wy, list(map(mul, wy, y))

    def r(self, x, y):
        total, a, sxx, wy, wyy = self.prepare(x, y)
        syy = sum(wyy) - sum(wy) ** 2 / total
        return sum(map(mul, a, y)) / math.sqrt(sxx * syy)

    def null(self, x, y):
        total, a, sxx, _, _ = self.prepare(x, y)
        w, yy, get_w = self.w, [v * v for v in y], y.__getitem__
        get_yy = yy.__getitem__
        for perm in self.perms:
            yp = list(map(get_w, perm))
            s1 = sum(map(mul, w, yp))
            s2 = sum(map(mul, w, map(get_yy, perm)))
            yield sum(map(mul, a, yp)) / math.sqrt(sxx * (s2 - s1 * s1 / total))

    def test(self, x, y):
        r = self.r(x, y)
        up = down = 0
        total = square = 0.0
        for v in self.null(x, y):
            up += v >= r - EPS
            down += v <= r + EPS
            total += v
            square += v * v
        n = len(self.perms)
        mean = total / n
        return {"pages": len(self.pages), "r": r, "p_upper": (1 + up) / (n + 1),
                "p_lower": (1 + down) / (n + 1), "null_mean": mean,
                "null_sd": math.sqrt(max(square / n - mean * mean, 0))}

    def passes(self, x, y):
        """p upper below .01, stopping once it cannot be."""
        r = self.r(x, y)
        limit = 0.01 * (len(self.perms) + 1) - 1
        up = 0
        for v in self.null(x, y):
            if v >= r - EPS:
                up += 1
                if up >= limit - EPS:
                    return False
        return True


def observed(frame, plume, run):
    op, orun = Counter(), Counter()
    for page, _, y, _ in plume:
        op[page] += y
    for page, _, y, _ in run:
        orun[page] += y
    return frame.z(0, op), frame.z(1, orun)


def strata(ents):
    out = defaultdict(list)
    for page, s, _, _ in ents:
        out[s].append(page)
    ones = Counter()
    for _, s, y, _ in ents:
        ones[s] += y
    return [(out[s], ones[s]) for s in sorted(out)]


def deal(rng, table, lean):
    """Redeal each stratum's counted labels; returns counted form per page."""
    got = Counter()
    rand = rng.random
    for members, k in table:
        n = len(members)
        if k == 0 or k == n:
            if k:
                got.update(members)
            continue
        base = k / (n - k)
        qs = []
        for page in members:
            odds = base * math.exp(lean.get(page, 0.0))
            qs.append(odds / (1 + odds))
        while True:
            hits = [page for page, q in zip(members, qs) if rand() < q]
            if len(hits) == k:
                break
        got.update(hits)
    return got


def copies(frame, plume, run, pages, own, shared, number, seed):
    rng = random.Random(seed)
    tp, tr = strata(plume), strata(run)
    for _ in range(number):
        lp, lr = {}, {}
        for page in pages:
            a = rng.choice((-1, 1)) * own[0] if own else 0.0
            b = rng.choice((-1, 1)) * own[1] if own else 0.0
            c = rng.choice((-1, 1)) * shared if shared else 0.0
            lp[page], lr[page] = a + c, b + c
        yield frame.z(0, deal(rng, tp, lp)), frame.z(1, deal(rng, tr, lr))


def count_passes(frame, *args):
    return sum(frame.passes(x, y) for x, y in copies(frame, *args))


def write(out, name, value):
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / name).write_text(json.dumps(value, indent=1, sort_keys=True) + "\n")
    print(name, flush=True)


def gates(name, dl, out):
    toks, pages, _, _ = tokens(name, dl)
    plume, run = entries(toks, pages)
    frame = Frame(plume, run, pages)
    args = (plume, run, pages)
    write(out, f"calibration_{name}.json",
          {"passes": count_passes(frame, *args, (0.4, 0.6), 0, 20, 17131), "copies": 20})
    write(out, f"forecast_{name}.json",
          {"passes": count_passes(frame, *args, None, 0.4, 1000, 17132), "copies": 1000,
           "pages": len(frame.pages)})
    write(out, f"control_{name}.json",
          {"passes": count_passes(frame, *args, None, 0.4, 20, 17133), "copies": 20})


def reading(toks, pages, build=None, **frame_args):
    plume, run = entries(toks, pages, **(build or {}))
    frame = Frame(plume, run, pages, **frame_args)
    x, y = observed(frame, plume, run)
    return frame.test(x, y)


def premise(toks):
    p = [t for t in toks if t[2]]
    r = [t for t in toks if t[3]]
    both = [t for t in toks if t[2] and t[3]]
    long = {s: [t[3][0][2] for t in both if t[2][1] == s] for s in (0, 1)}
    return {"plume_tokens": len(p), "run_tokens": len(r), "both": len(both),
            "long_share_sh": sum(long[1]) / len(long[1]), "long_share_ch": sum(long[0]) / len(long[0])}


def word_tie(toks, pages, frame, plume, run):
    """r of copies with no lean that keep each shared token's two labels together."""
    rng = random.Random(17490)
    labels, keys = [], []
    for page, fifth, p, r in toks:
        group = (pages[page][0],)
        s1 = group + ("ch", p[0], fifth) if p else None
        s2 = group + (r[0][0], r[0][1], fifth) if r else None
        key = (s1, s2) if p and r else (s1 or s2, "alone")
        keys.append(key)
        labels.append((page, p[1] if p else None, r[0][2] if r else None))
    members = defaultdict(list)
    for i, key in enumerate(keys):
        members[key].append(i)
    order = [members[k] for k in sorted(members, key=repr)]
    values = []
    for _ in range(1000):
        op, orun = Counter(), Counter()
        for idx in order:
            src = idx[:]
            rng.shuffle(src)
            for i, j in zip(idx, src):
                page = labels[i][0]
                if labels[j][1] is not None:
                    op[page] += labels[j][1]
                if labels[j][2] is not None:
                    orun[page] += labels[j][2]
        values.append(frame.r(frame.z(0, op), frame.z(1, orun)))
    mean = sum(values) / len(values)
    return {"mean_r": mean, "sd": math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))}


def score(name, dl, out):
    toks, pages, lines, sizes = tokens(name, dl)
    plume, run = entries(toks, pages)
    frame = Frame(plume, run, pages)
    x, y = observed(frame, plume, run)
    result = {"lines": lines, "twins": sizes, "premise": premise(toks),
              "page_z": {p: [a, b, w] for p, a, b, w in zip(frame.pages, x, y, frame.w)},
              "word_tie": word_tie(toks, pages, frame, plume, run)}
    result["readings"] = {
        "deciding": frame.test(x, y),
        "e_only": reading(toks, pages, {"kinds": ("e",)}),
        "i_only": reading(toks, pages, {"kinds": ("i",)}),
        "b_only": reading(toks, pages, only="B"),
        "no_shared": reading(toks, pages, {"drop_shared": True}),
        "floors": reading(toks, pages, floors=True),
        "perm_split": reading(toks, pages, perm_split=True),
        "strata_split": reading(toks, pages, {"split": True}, perm_split=True),
    }
    write(out, f"score_{name}.json", result)
    bare_p, bare_r = entries(toks, pages, drop_shared=True)
    bare = Frame(bare_p, bare_r, pages)
    power = {"no_shared": {"passes": count_passes(bare, bare_p, bare_r, pages, None, 0.4, 1000, 17132),
                           "copies": 1000, "pages": len(bare.pages)}}
    rows = [frame.test(a, b) for a, b in copies(frame, plume, run, pages, (0.4, 0.6), 0.4, 200, 17134)]
    rs = sorted(row["r"] for row in rows)
    boot = random.Random(17491)
    mins = [min(boot.choices(rs, k=len(rs))) for _ in range(2000)]
    mean = sum(mins) / len(mins)
    power["beside"] = {"passes": sum(row["p_upper"] < 0.01 for row in rows), "copies": 200,
                       "above_05": sum(row["p_upper"] > 0.05 for row in rows), "min_r": rs[0],
                       "min_r_se": math.sqrt(sum((v - mean) ** 2 for v in mins) / len(mins))}
    write(out, f"power_{name}.json", power)


def check():
    assert words_of("<%>ch{e}dy.[a:b]y,s?y<->o'k!<$>", None) == ["chedy", "ay", "ok!"][:2]
    lines = load(["<f1r> <! $L=A $H=1>", "<f1r.1,@P0> a.b.c.d", "<f1r.2,@Lc> a.b.c.d"], None)
    assert [ln[:4] for ln in lines] == [("f1r", "A", "?", "1")]
    c = cells([("p", 1, 1, False), ("p", 1, 0, False), ("q", 1, 1, False), ("q", 1, 0, False)])
    assert c["p"][:2] == [2, 1.0] and abs(c["p"][2] - 1 / 3) < 1e-12
    pages = {str(i): ("A", "H", "1") for i in range(4)}
    ents = [(p, 1, i % 2, False) for p in pages for i in range(12)]
    frame = Frame(ents, ents, pages, draws=50)
    x = [1.0, 2.0, 3.0, 5.0]
    assert abs(frame.r(x, x) - 1) < 1e-12
    for perm, v in zip(frame.perms, frame.null(x, x)):
        assert abs(v - frame.r(x, [x[j] for j in perm])) < 1e-9
    got = deal(random.Random(1), strata(ents), {})
    assert sum(got.values()) == 24
    print("ok")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        {"gates": gates, "score": score}[sys.argv[1]](*sys.argv[2:5])
