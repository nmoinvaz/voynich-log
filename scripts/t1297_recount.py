#!/usr/bin/env python3
"""Recount gallows lines by paragraph role. Usage: IVTFF_DIR REPO_ROOT OUT_DIR [--blind]"""
import csv, math, random, re, sys
from collections import Counter
from operator import itemgetter
from pathlib import Path

DRAWS = 20000
READINGS = ("ZL3b", "IT2a")
SECTIONS = ("A", "B")
CATS = ("within", "across")
GALLOWS = {"k", "t", "p", "f", "cth", "ckh", "cph", "cfh"}
UNITS = ("cth", "ckh", "cph", "cfh", "ch", "sh")

# parsing

# parse steps T636's plan leaves open; True takes the reviewed code's convention
CODE = dict(at_starts=True, end_closes=False, whole_words=True, mark_stays=False, numbered_pages=True)
BLIND = dict(at_starts=False, end_closes=True, whole_words=False, mark_stays=True, numbered_pages=False)

def opening(body, whole_words):
    if whole_words:
        s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", body).replace("<->", ".")
        s = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", s)).replace(",", ".")
        s = next((w for w in s.split(".") if re.fullmatch(r"[a-z]+", w)), "")
    else:
        s = re.sub(r"<[^>]*>", "", body)
        s = re.sub(r"\[([^:\]]*)(?::[^\]]*)*\]", r"\1", s)
        s = re.sub(r"@\d+;", "?", s)
        s = re.sub(r"[{}'\s]", "", s).lower().lstrip(".,")
    if not s:
        return None
    return next((u for u in UNITS if s.startswith(u)), s[0])

def read_pages(path, conv):
    """[(page, section, illustration, [paragraph, ...])], a paragraph being opening strings."""
    name = r"f\d+[rv]\d?" if conv["numbered_pages"] else r"f[^.,>]+"
    pages, cur, fresh = [], None, True
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(rf"<({name})>\s*<!(.*)>", line)
        if m:
            meta = dict(re.findall(r"\$(\w)=(\w+)", m[2]))
            cur, fresh = None, True
            if meta.get("L") in SECTIONS:
                cur = (m[1], meta["L"], meta.get("I", "?"), [])
                pages.append(cur)
            continue
        m = re.match(rf"<{name}\.\d+,([@+*=~&/!]?)(\w)\w*[^>]*>\s*(.*)", line)
        if not m or cur is None or m[2] != "P":
            continue
        body = m[3]
        start = "<%>" in body or (conv["at_starts"] and m[1] == "@")
        op = opening(body, conv["whole_words"])
        if op is not None:
            if start or fresh or not cur[3]:
                cur[3].append([])
                fresh = False
            cur[3][-1].append(op)
        elif start and conv["mark_stays"]:
            fresh = True
        if "<$>" in body and conv["end_closes"]:
            fresh = True
    return [p for p in pages if p[3]]

def role(i, n):
    if n == 1: return "only"
    if i == 0: return "first"
    if i == n - 1: return "last"
    if i == 1: return "second"
    return "middle"

# one section of one reading

class Section:
    def __init__(self, pages):
        self.lines = []   # (page, illustration, role, opening, within flag)
        self.pairs = []   # (upper line, lower line)
        for page, _, illus, paras in pages:
            start = len(self.lines)
            for para in paras:
                for i, op in enumerate(para):
                    self.lines.append((page, illus, role(i, len(para)), op, i > 0))
            self.pairs += [(i, i + 1) for i in range(start, len(self.lines) - 1)]

    def pools(self, null):
        key = {"type": lambda l: (l[1], l[2]), "page": lambda l: (l[0], l[2]),
               "merged": lambda l: l[0]}[null]
        pools = {}
        for i, line in enumerate(self.lines):
            pools.setdefault(key(line), []).append(i)
        return list(pools.values())

    def observed(self, ops):
        out = Counter()
        for a, b in self.pairs:
            if ops[a] in GALLOWS and ops[b] in GALLOWS:
                out["within" if self.lines[b][4] else "across"] += 1
        return out

    def exact(self, null, above, below):
        """Exact expected count per boundary of pairs (upper in above, lower in below)."""
        out = dict.fromkeys(CATS, 0.0)
        ops = [l[3] for l in self.lines]
        if null == "merged":
            for pool in self.pools(null):
                n = len(pool)
                na = sum(ops[i] in above for i in pool)
                for cat, flag in zip(CATS, (True, False)):
                    nb = sum(ops[i] in below and self.lines[i][4] == flag for i in pool)
                    both = sum(ops[i] in below and ops[i] in above and self.lines[i][4] == flag for i in pool)
                    out[cat] += (na * nb - both) / n
            return out
        where, stats = {}, []
        for p, pool in enumerate(self.pools(null)):
            for i in pool:
                where[i] = p
            stats.append((len(pool), sum(ops[i] in above for i in pool),
                          sum(ops[i] in below for i in pool),
                          sum(ops[i] in above and ops[i] in below for i in pool)))
        for a, b in self.pairs:
            cat = "within" if self.lines[b][4] else "across"
            na, up, _, _ = stats[where[a]]
            nb, _, low, _ = stats[where[b]]
            if where[a] != where[b]:
                out[cat] += up / na * low / nb
            elif na > 1:
                out[cat] += (up * low - stats[where[a]][3]) / (na * (na - 1))
        return out

    def movable(self, null):
        return 100 * sum(len(p) for p in self.pools(null) if len(p) > 1) / len(self.lines)

def moments(total, square, n=DRAWS):
    mean = total / n
    return mean, math.sqrt(max(square / n - mean * mean, 0) / (n - 1))

def run_null(sec, null, directed, rng):
    """Draws from one null. Returns gallows stats per cat and directed-pair stats."""
    ops = [l[3] for l in sec.lines]
    obs = sec.observed(ops)
    names = sorted(set(ops))
    code = {o: i for i, o in enumerate(names)}
    gal = [o in GALLOWS for o in names]
    pools = sec.pools(null)
    values = [[code[ops[i]] * 2 + sec.lines[i][4] for i in p] for p in pools]
    slot = {}
    for p in pools:
        for i in p:
            slot[i] = len(slot)
    upper = itemgetter(*(slot[a] for a, b in sec.pairs))
    cat_pairs = {c: [(slot[a], slot[b]) for a, b in sec.pairs if sec.lines[b][4] == (c == "within")]
                 for c in CATS}
    getters = {c: (itemgetter(*(a for a, b in v)), itemgetter(*(b for a, b in v)))
               for c, v in cat_pairs.items() if len(v) > 1}
    if null == "merged":
        all_up = upper
        all_low = itemgetter(*(slot[b] for a, b in sec.pairs))
    isgal = [gal[v // 2] for v in range(2 * len(names))]
    sums = {c: [0, 0, 0] for c in CATS}   # total, sum of squares, draws <= observed
    wanted = {c: {} for c in (*CATS, "all")}
    for a, b in directed:
        if a in code and b in code:
            for c in wanted:
                wanted[c][(a, b)] = [code[a] * 128 + code[b], 0, 0]
    for _ in range(DRAWS):
        flat = []
        for v in values:
            rng.shuffle(v)
            flat += v
        if null == "merged":
            got = Counter()
            for a, b in zip(all_up(flat), all_low(flat)):
                if isgal[a] and isgal[b]:
                    got["within" if b & 1 else "across"] += 1
        else:
            got = {}
            for c, (up, low) in getters.items():
                got[c] = sum(map(lambda a, b: isgal[a] and isgal[b], up(flat), low(flat)))
        for c in CATS:
            x = got.get(c, 0)
            s = sums[c]
            s[0] += x; s[1] += x * x; s[2] += x <= obs[c]
        if directed:
            every = Counter()
            for c, (up, low) in getters.items():
                found = Counter((a >> 1) * 128 + (b >> 1) for a, b in zip(up(flat), low(flat)))
                every.update(found)
                for w in wanted[c].values():
                    x = found[w[0]]
                    w[1] += x; w[2] += x * x
            for w in wanted["all"].values():
                x = every[w[0]]
                w[1] += x; w[2] += x * x
    out = {}
    for c in CATS:
        mean, se = moments(sums[c][0], sums[c][1])
        out[c] = dict(O=obs[c], E=mean, se=se, p=(1 + sums[c][2]) / (DRAWS + 1),
                      exact=sec.exact(null, GALLOWS, GALLOWS)[c])
    dirs = {}
    for c, d in wanted.items():
        for pair, w in d.items():
            dirs[c, pair] = moments(w[1], w[2])
    return out, dirs

def plant(sec, ops, pool_of, cat, rng):
    """Copy of ops with half (rounded up) of the cat target pairs broken, or None."""
    ops = list(ops)
    pairs = [(a, b) for a, b in sec.pairs if sec.lines[b][4] == (cat == "within")]
    touching = {}
    for a, b in pairs:
        touching.setdefault(a, []).append((a, b))
        touching.setdefault(b, []).append((a, b))
    hit = lambda ab: ops[ab[0]] in GALLOWS and ops[ab[1]] in GALLOWS
    count = sum(map(hit, pairs))
    if not count:
        return None
    goal = count - math.ceil(count / 2)
    while count > goal:
        ends = [e for ab in pairs if hit(ab) for e in ab]
        rng.shuffle(ends)
        for x in ends:
            others = [y for y in pool_of[x] if ops[y] not in GALLOWS]
            rng.shuffle(others)
            done = False
            for y in others:
                affected = set(touching.get(x, []) + touching.get(y, []))
                before = {ab for ab in affected if hit(ab)}
                ops[x], ops[y] = ops[y], ops[x]
                after = {ab for ab in affected if hit(ab)}
                new = count - len(before) + len(after)
                if after <= before and goal <= new < count:
                    count, done = new, True
                    break
                ops[x], ops[y] = ops[y], ops[x]
            if done:
                break
        else:
            return None
    return ops

def permuted(sec, null, stats, rng):
    """20 further permutations with a planted copy per boundary."""
    original = [l[3] for l in sec.lines]
    pools = sec.pools(null)
    pool_of = {i: p for p in pools for i in p}
    states = []
    for _ in range(20):
        ops = list(original)
        for p in pools:
            vals = [original[i] for i in p]
            rng.shuffle(vals)
            for i, v in zip(p, vals):
                ops[i] = v
        states.append((ops, {c: plant(sec, ops, pool_of, c, rng) for c in CATS}))
    return states

def tails(sec, null, seed, thresholds):
    """Replay the null stream and count draws at or below each threshold."""
    rng = random.Random(seed)
    ops = [l[3] for l in sec.lines]
    pools = sec.pools(null)
    values = [[ops[i] in GALLOWS for i in p] for p in pools]
    slot = {}
    for p in pools:
        for i in p:
            slot[i] = len(slot)
    getters = {}
    for c in CATS:
        v = [(slot[a], slot[b]) for a, b in sec.pairs if sec.lines[b][4] == (c == "within")]
        if len(v) > 1:
            getters[c] = (itemgetter(*(a for a, b in v)), itemgetter(*(b for a, b in v)))
    hist = {c: Counter() for c in CATS}
    for _ in range(DRAWS):
        flat = []
        for v in values:
            rng.shuffle(v)
            flat += v
        for c, (up, low) in getters.items():
            hist[c][sum(map(lambda a, b: a and b, up(flat), low(flat)))] += 1
    return {(c, t): (1 + sum(n for x, n in hist[c].items() if x <= t)) / (DRAWS + 1)
            for c, t in thresholds}

# comparison with the reviewed tables

def tables(path):
    """{heading: [(line number, row dict)]} from the markdown tables."""
    out, head, cols = {}, None, None
    for n, line in enumerate(Path(path).read_text().splitlines(), 1):
        if line.startswith("## "):
            head, cols = line[3:], None
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cols is None:
                cols = cells
                out[head] = []
            elif set(cells[0]) - set("- "):
                out[head].append((n, dict(zip(cols, cells))))
    return out

def main():
    ivtff, root, outdir = map(Path, sys.argv[1:4])
    conv = BLIND if "--blind" in sys.argv else CODE
    tab = tables(root / "results/t636/tables.md")
    merged_t, controls, decisions, directed_t = (tab[k] for k in (
        "Merged roles, moving lower flag", "Controls out of 20", "Gallows decisions",
        "Fixed directed pairs"))
    directed = {s: list(dict.fromkeys((r["Above"], r["Below"]) for _, r in directed_t
                                      if r["Section"] == s)) for s in SECTIONS}
    secs, stats, dirs, cal = {}, {}, {}, {}
    counts = []
    for reading in READINGS:
        pages = read_pages(ivtff / f"{reading}-n.txt", conv)
        for s in SECTIONS:
            sec = secs[reading, s] = Section([p for p in pages if p[1] == s])
            counts.append((reading, s, len({l[0] for l in sec.lines}), len(sec.lines),
                           sum(map(len, (p[3] for p in pages if p[1] == s))),
                           sum(l[3] in GALLOWS for l in sec.lines),
                           sum(sec.lines[b][4] for a, b in sec.pairs),
                           sum(not sec.lines[b][4] for a, b in sec.pairs)))
            for null in ("type", "page", "merged"):
                seed = f"t1297|{reading}|{s}|{null}"
                rng = random.Random(seed)
                st, d = run_null(sec, null, directed[s] if null != "merged" else [], rng)
                stats[reading, s, null], dirs[reading, s, null] = st, d
                if null == "merged":
                    continue
                states = permuted(sec, null, st, rng)
                res = {c: dict(completed=0, detected=0, false=0) for c in CATS}
                found = []
                for ops, planted in states:
                    for c in CATS:
                        for kind, o in (("false", ops), ("detected", planted[c])):
                            if o is None:
                                continue
                            if kind == "detected":
                                res[c]["completed"] += 1
                            found.append((c, kind, sec.observed(o)[c]))
                p = tails(sec, null, seed, {(c, x) for c, _, x in found})
                for c, kind, x in found:
                    E = st[c]["E"]
                    res[c][kind] += bool(E and x / E < 0.7 and p[c, x] < 0.01)
                cal[reading, s, null] = res
    passed = {(s, null, c): all(cal[r, s, null][c]["detected"] >= 18 and cal[r, s, null][c]["false"] <= 1
                                for r in READINGS)
              for s in SECTIONS for null in ("type", "page") for c in CATS}
    label = {}
    for s in SECTIONS:
        for c in CATS:
            v = [stats[r, s, "type"][c] for r in READINGS]
            if not passed[s, "type", c]:
                label[s, c] = "withheld"
            elif all(x["O"] / x["E"] < 0.7 and x["p"] < 0.01 for x in v):
                label[s, c] = "avoidance"
            elif all(0.85 <= x["O"] / x["E"] <= 1.15 for x in v):
                label[s, c] = "position sufficient"
            else:
                label[s, c] = "undecided"

    rows = []
    def add(name, t, mine, tol, deciding, ok, source):
        rows.append((name, t, mine, tol, "yes" if deciding else "no", "yes" if ok else "no", source))
    def exact(name, t, mine, deciding, source):
        add(name, t, mine, "exact", deciding, str(t) == str(mine), source)
    def near(name, t, mine, tol, deciding, source):
        add(name, t, f"{mine:.5f}", f"{tol:.5f}", deciding, abs(float(t) - mine) <= tol, source)
    def expected(name, t, E, se, ex, deciding, source):
        near(name, t, E, 3 * se, deciding, source)
        add("exact pool " + name, t, f"{ex:.5f}", "3 decimals", False, f"{ex:.3f}" == t, source)
    def ratio(name, t, x, deciding, source):
        near(name, t, x["O"] / x["E"], 3 * x["se"] * x["O"] / x["E"] ** 2, deciding, source)
    def is_deciding(s, pool, c):
        return pool == "type" and (s == "B" or (s == "A" and c == "within"))

    T = "results/t636/tables.md:"
    for n, r in merged_t:
        for c, col in (("within", "Within-E"), ("across", "Across-E")):
            x = stats[r["Reading"], r["Section"], "merged"][c]
            expected(f"merged {r['Reading']} {r['Section']} {c} E", r[col], x["E"], x["se"], x["exact"],
                     r["Section"] == "B" and c == "across", T + str(n))
    for n, r in controls:
        rd, s, null, c = r["Reading"], r["Section"], r["Pool"], r["Pairs"]
        name, src, k = f"control {rd} {s} {null} {c}", T + str(n), cal[rd, s, null][c]
        x = stats[rd, s, null][c]
        mov = f"{secs[rd, s].movable(null):.2f}%"
        add(name + " movable", r["Movable"], mov, "2 decimals", False, mov == r["Movable"], src)
        expected(name + " E", r["E"], x["E"], x["se"], x["exact"], False, src)
        for col, key in (("Completed", "completed"), ("Detected", "detected"), ("False", "false")):
            q = k[key] / 20
            tol = 3 * math.sqrt(20 * q * (1 - q))
            add(f"{name} {key}", r[col], k[key], f"{tol:.3f}", False, abs(int(r[col]) - k[key]) <= tol, src)
        ok = "pass" if k["detected"] >= 18 and k["false"] <= 1 else "fail"
        exact(name + " status", r["Status"], ok, is_deciding(s, null, c), src)
    for n, r in decisions:
        s, null, c, src = r["Section"], r["Pool"], r["Pairs"], T + str(n)
        if r["Reading"] == "both":
            exact(f"{s} {null} {c} withheld", r["Decision"],
                  "secondary" if passed[s, null, c] and null == "page" else
                  (label[s, c] if null == "type" else "withheld"),
                  s == "A" and null == "type", src)
            continue
        rd = r["Reading"]
        x, dec, name = stats[rd, s, null][c], is_deciding(s, null, c), f"{rd} {s} {null} {c}"
        exact(name + " O", r["O"], x["O"], dec or (s == "B" and c == "across"), src)
        expected(name + " E", r["E"], x["E"], x["se"], x["exact"], dec or (s == "B" and c == "across"), src)
        ratio(name + " O/E", r["O/E"], x, dec, src)
        near(name + " p", r["p"], x["p"], 3 * math.sqrt(x["p"] * (1 - x["p"]) / 2000), False, src)
        mine = label[s, c] if null == "type" else ("secondary" if passed[s, null, c] else "withheld")
        exact(name + " label", r["Decision"], mine, dec, src)
    for n, r in directed_t:
        rd, s, c, pair = r["Reading"], r["Section"], r["Pairs"], (r["Above"], r["Below"])
        sec, src, name = secs[rd, s], T + str(n), f"directed {rd} {s} {c} {pair[0]}>{pair[1]}"
        O = sum(sec.lines[a][3] == pair[0] and sec.lines[b][3] == pair[1]
                and c in ("all", "within" if sec.lines[b][4] else "across") for a, b in sec.pairs)
        exact(name + " O", r["O"], O, False, src)
        for null, ecol, rcol in (("type", "Type-E", "Type-O/E"), ("page", "Page-E", "Page-O/E")):
            E, se = dirs[rd, s, null].get((c, pair), (0.0, 0.0))
            e = sec.exact(null, {pair[0]}, {pair[1]})
            ex = e["within"] + e["across"] if c == "all" else e[c]
            expected(f"{name} {null} E", r[ecol], E, se, ex, False, src)
            if r[rcol] == "-" or not E:
                add(f"{name} {null} O/E", r[rcol], "-" if not E else f"{O / E:.5f}", "dash", False,
                    r[rcol] == "-" and not E, src)
            else:
                ratio(f"{name} {null} O/E", r[rcol], dict(O=O, E=E, se=se), False, src)

    # F714 and README statements not printed as a table cell
    F = "findings.csv:715"
    printed = {(r["Reading"], r["Pairs"]): float(r["O/E"]) for _, r in decisions
               if r["Section"] == "B" and r["Pool"] == "type"}
    for c, a, b in (("within", "1.05", "1.01"), ("across", "1.07", "1.02")):
        for r, t in (("ZL3b", a), ("IT2a", b)):
            exact(f"F714 {r} B {c} O/E against tables.md", t, f"{printed[r, c]:.2f}", False, F)
    scored = [cal[r, s, null][c]["detected"] for (s, null, c), ok in passed.items() if ok for r in READINGS]
    q = min(scored) / 20
    tol = 3 * math.sqrt(20 * q * (1 - q))
    add("F714 lowest planted count in scored cells", 19, min(scored), f"{tol:.3f}", False,
        abs(19 - min(scored)) <= tol or min(scored) > 19, F)
    false = max(k[c]["false"] for k in cal.values() for c in CATS)
    q = false / 20
    tol = 3 * math.sqrt(20 * q * (1 - q))
    add("README most unmodified detections in a cell", 0, false, f"{tol:.3f}", False, false <= tol,
        "results/t636/README.md:43")
    done = all(k[c]["completed"] == 20 for k in cal.values() for c in CATS)
    exact("README every planted reduction feasible", True, done, False, "results/t636/README.md:42")

    with open(outdir / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("name", "T636", "recount", "tolerance", "deciding", "pass", "source"))
        w.writerows(rows)
    with open(outdir / "counts.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("reading", "section", "pages", "lines", "paragraphs", "gallows_lines",
                    "within_pairs", "across_pairs"))
        w.writerows(counts)
    for c in counts:
        print(*c)
    print("rows", len(rows), "failed", sum(r[5] == "no" for r in rows),
          "deciding", sum(r[4] == "yes" for r in rows),
          "deciding failed", sum(r[4] == "yes" and r[5] == "no" for r in rows))
    for r in rows:
        if r[5] == "no" and not r[0].startswith("directed"):
            print("FAIL", *r)

if __name__ == "__main__":
    main()
