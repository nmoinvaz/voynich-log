"""T1034: independent recount of T852.

Usage: t1034_recount.py DL WT OUT [--order=file] [--norefill] [--tail=ascending]
"""
import collections, csv, ctypes, hashlib, json, random, re, sys
from pathlib import Path

FILES = {"GC": "GC2a-n.txt", "ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CAP, ROUNDS, MAXK, SEED, EMPTY, FLOOR = 15000, 10, 4, 4420, .05, 1e-7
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


def fit(train):
    """EM over (units, eva) pairs. Returns expected counts and the pairs that could not align."""
    grouped = collections.Counter((x, e) for _, x, e in train)
    probs, lost = None, 0
    for _ in range(ROUNDS):
        counts, lost = {}, 0
        for (xs, e), weight in grouped.items():
            n, m = len(xs), len(e)
            sub = [[e[j - k:j] for k in range(min(MAXK, j) + 1)] for j in range(m + 1)]
            if probs is None:
                emit = [[[EMPTY if not s else 1.0 for s in row] for row in sub]] * n
            else:
                emit = []
                for u in xs:
                    get = probs[u].get
                    emit.append([[get(s, FLOOR) for s in row] for row in sub])
            alpha = [[1.0] + [0.0] * m]
            for i in range(n):
                prev, table = alpha[i], emit[i]
                row = []
                for j in range(m + 1):
                    total = 0.0
                    for k, p in enumerate(table[j]):
                        total += prev[j - k] * p
                    row.append(total)
                alpha.append(row)
            z = alpha[n][m]
            if z <= 0:
                lost += weight
                continue
            beta = [0.0] * m + [1.0]
            scale = weight / z
            for i in range(n, 0, -1):
                prev, table, c = alpha[i - 1], emit[i - 1], counts.setdefault(xs[i - 1], {})
                back = [0.0] * (m + 1)
                for j in range(m, -1, -1):
                    b = beta[j]
                    if not b: continue
                    for k, p in enumerate(table[j]):
                        a = prev[j - k]
                        if a:
                            s = sub[j][k]
                            c[s] = c.get(s, 0.0) + a * p * b * scale
                            back[j - k] += p * b
                beta = back
        probs = {}
        for u, c in counts.items():
            tot = sum(c.values())
            probs[u] = {s: v / tot for s, v in c.items()}
    return counts, lost


def table(counts, train):
    """Unit table. The count threshold uses the exact number of occurrences, not the float sum."""
    exact = collections.Counter(u for _, x, _ in train for u in x)
    out, margins = {}, []
    for u, c in counts.items():
        tot = sum(c.values())
        if abs(tot - exact[u]) > 1e-6: raise ValueError(f"expected count of {u} is not its occurrence count")
        ranked = sorted(c.values(), reverse=True)
        best = max(c, key=c.get)
        share = c[best] / tot
        ok = exact[u] >= 10 and share >= .5 and u != "?" and u[0] != "@"
        out[u] = best if ok else "?"
        margins.append(dict(unit=u, count=exact[u], float_count=tot, best=best, share=share,
                            gap=(ranked[0] - ranked[1]) / tot if len(ranked) > 1 else 1.0))
    return out, margins


def render(units, tab):
    return plain([tab.get(u, "?") for u in units])


def write(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    low_priority()
    dl, wt, out = map(Path, sys.argv[1:4])
    opts = dict((a[2:].split("=") + ["1"])[:2] for a in sys.argv[4:])
    out.mkdir(parents=True, exist_ok=True)
    path = {r: dl / "ivtff" / f for r, f in FILES.items()}
    text = {r: read(p) for r, p in path.items()}
    with open(wt / "results/t786/pages.csv", encoding="utf-8") as f:
        quire = {}
        for row in csv.DictReader(f):
            if quire.setdefault(row["page"], row["ref_Q"]) != row["ref_Q"]: raise ValueError(row["page"])
    pool = [p for r in ("ZL", "IT2a") for p in pairs(text["GC"], text[r], opts.get("order"))]
    rnd = random.Random(SEED)
    first = rnd.sample(range(len(pool)), min(CAP, len(pool)))
    rest = sorted(set(range(len(pool))) - set(first))
    if opts.get("tail") != "ascending": rnd.shuffle(rest)
    priority = first + rest
    natives = [(k, i, w, line) for k, (line, ws) in sorted(text["GC"].items(), key=lambda x: x[1][0])
               for i, w in enumerate(ws, 1)]
    tagged = [t for t in natives if quire.get(t[0][0])]
    quires = sorted(set(q for q in quire.values() if q))

    def solve(indices, name):
        train = [pool[i] for i in indices]
        counts, lost = fit(train)
        tab, margins = table(counts, train)
        print(name, len(indices), lost, file=sys.stderr, flush=True)
        return tab, margins, lost

    full, margins, lost = solve(priority[:CAP], "full")
    tables, allmargins = {"full": full}, [dict(table="full", **m) for m in margins]
    folds, changes, score, units = [], [], [], []
    base = {id(t): render(t[2], full) for t in tagged}
    for q in quires:
        source = priority[:CAP] if opts.get("norefill") else priority
        chosen = [i for i in source if quire.get(pool[i][0]) != q][:CAP]
        tab, margins, qlost = solve(chosen, q)
        lost += qlost
        tables[q] = tab
        allmargins += [dict(table=q, **m) for m in margins]
        held = [t for t in tagged if quire[t[0][0]] == q]
        row = collections.Counter(words=len(held))
        for t in held:
            a, b = base[id(t)], render(t[2], tab)
            row["unreadable"] += a is None
            if a == b: continue
            kind = "lost" if b is None else "gained" if a is None else "spelled"
            row[kind] += 1
            (page, num), word, _, line = t
            changes.append(dict(quire=q, page=page, locus=num, word=word, full=int(a is not None),
                                fold=int(b is not None), kind=kind, source=f"{FILES['GC']}:{line}"))
        score.append(dict(quire=q, **{k: row[k] for k in ("words", "unreadable", "spelled", "lost", "gained")}))
        folds.append(dict(quire=q, available=sum(quire.get(p[0]) != q for p in pool), used=len(chosen),
                          held_pairs=sum(quire.get(p[0]) == q for p in pool),
                          held_sampled=sum(quire.get(pool[i][0]) == q for i in priority[:CAP]),
                          leaked=sum(quire.get(pool[i][0]) == q for i in chosen),
                          indices_sha256=hashlib.sha256(json.dumps(chosen).encode()).hexdigest()))
        for u in sorted(set(full) | set(tab)):
            if full.get(u, "?") != tab.get(u, "?"):
                units.append(dict(quire=q, unit=u, full=full.get(u, "?"), fold=tab.get(u, "?")))

    totals = dict(loci=len(text["GC"]), words=len(natives), tagged=len(tagged), untagged=len(natives) - len(tagged),
                  pairs=len(pool), sampled=len(first), quires=len(quires),
                  quires_with_words=sum(r["words"] > 0 for r in score), mapped=sum(v != "?" for v in full.values()),
                  unaligned=lost)
    for k in ("unreadable", "spelled", "lost", "gained"): totals[k] = sum(r[k] for r in score)
    totals["changed"] = totals["spelled"] + totals["lost"] + totals["gained"]
    totals["supported_one_percent"] = 100 * totals["changed"] <= totals["tagged"]
    near = dict(
        count=min(allmargins, key=lambda m: abs(m["count"] - 9.5)),
        share=min(allmargins, key=lambda m: abs(m["share"] - .5) if m["count"] >= 10 else 9),
        tie=min(allmargins, key=lambda m: m["gap"] if m["count"] >= 10 else 9))
    totals["margins"] = {k: {f: m[f] for f in ("table", "unit", "count", "float_count", "best", "share", "gap")}
                         for k, m in near.items()}
    totals["units_with_exact_count_10"] = sorted(f"{m['table']}:{m['unit']}:{m['float_count']!r}"
                                                 for m in allmargins if m["count"] == 10)
    totals["input_sha256"] = {r: hashlib.sha256(p.read_bytes()).hexdigest() for r, p in path.items()}
    write(out / "folds.csv", list(folds[0]), folds)
    write(out / "score.csv", list(score[0]), score)
    write(out / "changes.csv", "quire page locus word full fold kind source".split(), changes)
    write(out / "units.csv", "quire unit full fold".split(), units)
    with open(out / "tables.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(tables, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(out / "totals.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(totals, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(totals, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
