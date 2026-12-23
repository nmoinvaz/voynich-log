"""T1034: independent recount of T852.

Usage: t1034_recount.py DL WT OUT [--sum=naive] [--precise] [--order=file] [--norefill]
                        [--tail=ascending] [--digits=N]

T442b adds expected counts with sum(), which Python 3.12 changed to a compensated sum for floats.
The default is that compensated sum, coded here so that 3.10 gives the same result. --sum=naive is
plain left-to-right addition, as sum() does before 3.12. The count threshold applies to the summed
expected count. Each table is also built with it applied to the exact number of occurrences.
--precise refits every table in 40-digit decimals, or N digits with --digits.
"""
import collections, csv, ctypes, hashlib, json, math, random, re, sys
from decimal import Decimal, getcontext
from pathlib import Path

FILES = {"GC": "GC2a-n.txt", "ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CAP, ROUNDS, MAXK, SEED = 15000, 10, 4, 4420
FLOATS = (1.0, 0.0, .05, 1e-7)
PAGE = re.compile(r"<(f\d+[rv]\d?)>\s*<!.*>")
LINE = re.compile(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&/!]?([A-Z]\w?)>\s*(.*)")


def low_priority():
    if sys.platform != "win32": return
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    if not k.SetPriorityClass(k.GetCurrentProcess(), 0x4000): raise OSError("priority not set")


def words(text):
    """Words of one locus, each a tuple of units."""
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = re.sub(r"<!.*?>|<@[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text)
    text = text.replace("<%>", "").replace("<$>", "").replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    parts = ("".join(p.split()) for p in re.split(r"[.,]", text))
    return [tuple(re.findall(r"@\d{3};|.", p)) for p in parts if p]


def read(path):
    """{(page, number): (file line, words)} for paragraph loci."""
    out = {}
    with open(path, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            if PAGE.match(raw): continue
            m = LINE.match(raw.rstrip("\n"))
            if m and m[3].startswith("P"):
                key = (m[1], int(m[2]))
                if key in out: raise ValueError(f"duplicate locus {key} in {path}")
                out[key] = (n, words(m[4]))
    return out


def plain(units):
    s = "".join(units).lower()
    return s if re.fullmatch(r"[a-z]+", s) else None


def pairs(gc, ref, order):
    keys = sorted(set(gc) & set(ref))
    if order == "file": keys = sorted(keys, key=lambda k: gc[k][0])
    out = []
    for k in keys:
        a, b = gc[k][1], ref[k][1]
        if len(a) != len(b): continue
        for x, y in zip(a, b):
            e = plain(y)
            if e and "?" not in x and not any(u[0] == "@" for u in x) and len(e) <= MAXK * len(x):
                out.append((k[0], x, e))
    return out


def naive(values):
    total = 0
    for v in values: total += v
    return total


def compensated(values):
    """Neumaier sum, as CPython 3.12 and later add floats in sum()."""
    total = extra = 0.0
    for v in values:
        t = total + v
        extra += (total - t) + v if abs(total) >= abs(v) else (v - t) + total
        total = t
    return total + extra


def fit(items, numbers, add):
    """EM over (units, eva, weight) items. Returns expected counts and the unaligned weight."""
    one, zero, empty, floor = numbers
    probs, lost = None, 0
    for _ in range(ROUNDS):
        counts, lost = {}, 0
        for xs, e, weight in items:
            n, m = len(xs), len(e)
            sub = [[e[j - k:j] for k in range(min(MAXK, j) + 1)] for j in range(m + 1)]
            if probs is None:
                emit = [[[empty if not s else one for s in row] for row in sub]] * n
            else:
                emit = []
                for u in xs:
                    get = probs[u].get
                    emit.append([[get(s, floor) for s in row] for row in sub])
            alpha = [[one] + [zero] * m]
            for i in range(n):
                prev, table = alpha[i], emit[i]
                row = []
                for j in range(m + 1):
                    total = zero
                    for k, p in enumerate(table[j]):
                        total += prev[j - k] * p
                    row.append(total)
                alpha.append(row)
            z = alpha[n][m]
            if z <= 0:
                lost += weight
                continue
            beta = [zero] * m + [one]
            for i in range(n, 0, -1):
                prev, table, c = alpha[i - 1], emit[i - 1], counts.setdefault(xs[i - 1], {})
                back = [zero] * (m + 1)
                for j in range(m, -1, -1):
                    b = beta[j]
                    if not b: continue
                    for k, p in enumerate(table[j]):
                        a = prev[j - k]
                        if a:
                            s = sub[j][k]
                            post = a * p * b / z
                            if weight != 1: post *= weight
                            c[s] = c.get(s, zero) + post
                            back[j - k] += p * b
                beta = back
        probs = {}
        for u, c in counts.items():
            tot = add(c.values())
            probs[u] = {s: v / tot for s, v in c.items()}
    return counts, lost


def tables_of(counts, train, add):
    """Unit tables with the threshold on the summed count and on the exact occurrence count."""
    exact = collections.Counter(u for _, x, _ in train for u in x)
    summed, strict, rows = {}, {}, []
    for u, c in counts.items():
        tot = add(c.values())
        if abs(float(tot) - exact[u]) > 1e-6: raise ValueError(f"expected count of {u} is not its count")
        best = max(c, key=c.get)
        share = c[best] / tot
        usable = 2 * share >= 1 and u != "?" and u[0] != "@"
        summed[u] = best if usable and (exact[u] if isinstance(tot, Decimal) else tot) >= 10 else "?"
        strict[u] = best if usable and exact[u] >= 10 else "?"
        ranked = sorted(c.values(), reverse=True)
        rows.append(dict(unit=u, count=exact[u], best=best, share=share, usable=usable,
                         gap=(ranked[0] - ranked[1]) / tot if len(ranked) > 1 else 1,
                         summed=tot,
                         naive=naive(c.values()), fsum=math.fsum(float(v) for v in c.values()),
                         eva_summed=summed[u], eva_exact=strict[u]))
    return summed, strict, rows


def render(units, tab):
    return plain([tab.get(u, "?") for u in units])


def write(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def quires_of(wt):
    """{page: quire} from T786's reference tags."""
    out = {}
    with open(wt / "results/t786/pages.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if out.setdefault(row["page"], row["ref_Q"]) != row["ref_Q"]: raise ValueError(row["page"])
    return out


def digest(indices):
    return hashlib.sha256(",".join(map(str, indices)).encode()).hexdigest()


def main():
    low_priority()
    dl, wt, out = map(Path, sys.argv[1:4])
    opts = dict((a[2:].split("=") + ["1"])[:2] for a in sys.argv[4:])
    precise = "precise" in opts
    getcontext().prec = int(opts.get("digits", 40))
    add = naive if precise or opts.get("sum") == "naive" else compensated
    numbers = (Decimal(1), Decimal(0), Decimal("0.05"), Decimal("1e-7")) if precise else FLOATS
    out.mkdir(parents=True, exist_ok=True)
    path = {r: dl / "ivtff" / f for r, f in FILES.items()}
    text = {r: read(p) for r, p in path.items()}
    quire = quires_of(wt)
    pool, source = [], []
    for r in ("ZL", "IT2a"):
        new = pairs(text["GC"], text[r], opts.get("order"))
        pool += new
        source += [r] * len(new)
    rnd = random.Random(SEED)
    first = rnd.sample(range(len(pool)), min(CAP, len(pool)))
    rest = sorted(set(range(len(pool))) - set(first))
    if opts.get("tail") != "ascending": rnd.shuffle(rest)
    priority = first + rest
    natives = [(k, i, w, line) for k, (line, ws) in sorted(text["GC"].items(), key=lambda x: x[1][0])
               for i, w in enumerate(ws, 1)]
    tagged = [t for t in natives if quire.get(t[0][0])]
    quires = sorted(set(q for q in quire.values() if q))
    where = [quire.get(p[0]) for p in pool]

    def solve(indices, name):
        train = [pool[i] for i in indices]
        if precise:
            grouped = collections.Counter((x, e) for _, x, e in train)
            items = [(x, e, w) for (x, e), w in grouped.items()]
        else:
            items = [(x, e, 1) for _, x, e in train]
        counts, lost = fit(items, numbers, add)
        print(name, len(indices), lost, file=sys.stderr, flush=True)
        return (*tables_of(counts, train, add), lost)

    full, full_exact, rows, lost = solve(priority[:CAP], "full")
    summed, strict = {"full": full}, {"full": full_exact}
    allrows = [dict(table="full", **m) for m in rows]
    folds, changes, score, units = [], [], [], []
    base = {id(t): render(t[2], full) for t in tagged}
    base_exact = {id(t): render(t[2], full_exact) for t in tagged}
    exact_totals = collections.Counter(unreadable=sum(v is None for v in base_exact.values()))
    only_exact = 0
    for q in quires:
        candidates = priority[:CAP] if opts.get("norefill") else priority
        chosen = [i for i in candidates if where[i] != q][:CAP]
        tab, tab_exact, rows, qlost = solve(chosen, q)
        lost += qlost
        summed[q], strict[q] = tab, tab_exact
        allrows += [dict(table=q, **m) for m in rows]
        held = [t for t in tagged if quire[t[0][0]] == q]
        row = collections.Counter(words=len(held))
        for t in held:
            a, b = base[id(t)], render(t[2], tab)
            c, d = base_exact[id(t)], render(t[2], tab_exact)
            if c != d:
                exact_totals["lost" if d is None else "gained" if c is None else "spelled"] += 1
                only_exact += a == b
            row["unreadable"] += a is None
            if a == b: continue
            kind = "lost" if b is None else "gained" if a is None else "spelled"
            row[kind] += 1
            (page, num), word, _, line = t
            changes.append(dict(quire=q, page=page, locus=num, word=word, full=int(a is not None),
                                fold=int(b is not None), kind=kind, under_exact_count=int(c != d),
                                source=f"{FILES['GC']}:{line}"))
        score.append(dict(quire=q, **{k: row[k] for k in ("words", "unreadable", "spelled", "lost", "gained")}))
        kept = collections.Counter(source[i] for i in chosen)
        removed = collections.Counter(source[i] for i in priority[:CAP] if where[i] == q)
        folds.append(dict(quire=q, lines=sum(quire.get(k[0]) == q for k in text["GC"]), words=len(held),
                          removed_ZL=removed["ZL"], removed_IT=removed["IT2a"],
                          fitted_ZL=kept["ZL"], fitted_IT=kept["IT2a"],
                          leaked=sum(where[i] == q for i in chosen), index_sha256=digest(chosen)))
        for u in sorted(set(full) | set(tab)):
            if full.get(u, "?") != tab.get(u, "?"):
                units.append(dict(quire=q, unit=u, full=full.get(u, "?"), fold=tab.get(u, "?")))

    totals = dict(loci=len(text["GC"]), words=len(natives), tagged=len(tagged), untagged=len(natives) - len(tagged),
                  pairs=len(pool), sampled=len(first), sample_sha256=digest(first), quires=len(quires),
                  quires_with_words=sum(r["words"] > 0 for r in score), mapped=sum(v != "?" for v in full.values()),
                  unaligned=lost)
    for k in ("unreadable", "spelled", "lost", "gained"):
        totals[k] = sum(r[k] for r in score)
        exact_totals.setdefault(k, 0)
    totals["changed"] = totals["spelled"] + totals["lost"] + totals["gained"]
    exact_totals["changed"] = sum(exact_totals[k] for k in ("spelled", "lost", "gained"))
    totals["supported_one_percent"] = 100 * totals["changed"] <= totals["tagged"]
    totals["exact_count"] = dict(exact_totals, only_under_exact_count=only_exact)
    totals["input_sha256"] = {r: hashlib.sha256(p.read_bytes()).hexdigest() for r, p in path.items()}
    usable = [m for m in allrows if m["count"] >= 10]
    nearest = dict(share=min(usable, key=lambda m: abs(float(m["share"]) - .5)),
                   tie=min((m for m in allrows if m["usable"] and m["count"] >= 10), key=lambda m: m["gap"]))
    totals["margins"] = {k: dict(table=m["table"], unit=m["unit"], count=m["count"],
                                 share_minus_half=str(m["share"] - numbers[0] / 2), gap=str(m["gap"]))
                         for k, m in nearest.items()}
    edge = [dict(table=m["table"], unit=m["unit"], count=m["count"], best=m["best"], share=str(m["share"]),
                 summed_count=str(m["summed"]), naive_count=str(m["naive"]), fsum_count=repr(m["fsum"]), eva_summed=m["eva_summed"],
                 eva_exact=m["eva_exact"])
            for m in allrows if m["count"] == 10 or (m["count"] > 10 and abs(float(m["share"]) - .5) < .01)]
    for name, data in (("totals", totals), ("tables", summed), ("tables_exact_count", strict)):
        with open(out / f"{name}.json", "w", encoding="utf-8", newline="\n") as f:
            json.dump(data, f, indent=1, sort_keys=True)
            f.write("\n")
    write(out / "folds.csv", list(folds[0]), folds)
    write(out / "score.csv", list(score[0]), score)
    write(out / "changes.csv", "quire page locus word full fold kind under_exact_count source".split(), changes)
    write(out / "units.csv", "quire unit full fold".split(), units)
    write(out / "thresholds.csv", list(edge[0]), edge)
    print(json.dumps(totals, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
