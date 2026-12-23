"""T1355: independent recount of T184 (hand 2 vs hand 3, herbal B pages, ZL3b).

Standard library only. Usage:
  t1355_recount.py freeze OUTDIR ZL3B            observed JS over the convention grid + primary-cell null
  t1355_recount.py cell OUTDIR ZL3B k=v ...      null for one convention cell (exact, 20000 draws, 200 draws)
Cell keys: lines=all|P  split=dc|d  alt=1|2  brace=keep|drop  q=keep|drop  base=2|e  weight=eq|tok
"""
import csv
import itertools
import math
import random
import re
import sys
from collections import Counter

PRIMARY = dict(lines="all", split="dc", alt="1", brace="keep", q="keep", base="2", weight="eq")
EXTRA = dict(tilde="sep")  # added after the freeze; defaults keep the frozen behavior
TARGET = dict(h2=20, h3=6, js=0.478, null=0.425, p=0.005)


def parse(path):
    pages, order, hdr = {}, [], {}
    cur = None
    with open(path, encoding="latin-1") as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip("\n")
            m = re.match(r"^<(f\w+)>\s+<!(.*)>\s*$", line)
            if m:
                cur = m.group(1)
                kv = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
                hdr[cur] = (kv, ln)
                pages[cur] = []
                order.append(cur)
                continue
            m = re.match(r"^<(f\w+)\.(\w+),([^>]*)>\s+(.*)$", line)
            if m and m.group(1) == cur:
                pages[cur].append((m.group(3), m.group(4), ln))
    return pages, order, hdr


def clean_words(text, cell):
    t = text.replace("<->", ".")
    if cell.get("tilde", "sep") == "sep":
        t = t.replace("<~>", ".")
    t = re.sub(r"<[^>]*>", "", t)
    k = 1 if cell["alt"] == "1" else 2
    t = re.sub(r"\[([^:\]]*):([^\]]*)\]", lambda m: m.group(k), t)
    if cell["brace"] == "keep":
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
    else:
        t = re.sub(r"\{[^}]*\}", "", t)
    seps = r"[.,]" if cell["split"] == "dc" else r"[.]"
    ws = [w for w in re.split(seps, t) if w]
    if cell["q"] == "strict":
        ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    elif cell["q"] == "drop":
        ws = [w for w in ws if "?" not in w and "@" not in w]
    return ws


def page_counts(pages, pid, cell):
    c = Counter()
    for loc, text, _ in pages[pid]:
        if cell["lines"] == "P" and not loc[1:2] == "P":
            continue
        c.update(clean_words(text, cell))
    return c


def select(pages, order, hdr):
    h2 = [p for p in order if hdr[p][0].get("I") == "H" and hdr[p][0].get("L") == "B" and hdr[p][0].get("H") == "2"]
    h3 = [p for p in order if hdr[p][0].get("I") == "H" and hdr[p][0].get("L") == "B" and hdr[p][0].get("H") == "3"]
    return h2, h3


def js_counts(c1, c2, base, weight):
    n1, n2 = sum(c1.values()), sum(c2.values())
    a, b = (0.5, 0.5) if weight == "eq" else (n1 / (n1 + n2), n2 / (n1 + n2))
    lg = math.log2 if base == "2" else math.log
    s = 0.0
    for w in set(c1) | set(c2):
        p = c1.get(w, 0) / n1
        q = c2.get(w, 0) / n2
        m = a * p + b * q
        if p:
            s += a * p * lg(p / m)
        if q:
            s += b * q * lg(q / m)
    return s


def js_fast(tot, n_tot, c3, n3, base, weight):
    """JS between (tot - c3) and c3, sparse over c3's types."""
    n2 = n_tot - n3
    a, b = (0.5, 0.5) if weight == "eq" else (n2 / n_tot, n3 / n_tot)
    lg = math.log2 if base == "2" else math.log
    s = 0.0
    seen_p = 0.0
    for t, k3 in c3.items():
        q = k3 / n3
        k2 = tot[t] - k3
        p = k2 / n2
        seen_p += p
        m = a * p + b * q
        if p:
            s += a * p * lg(p / m)
        s += b * q * lg(q / m)
    s += a * (1.0 - seen_p) * lg(1.0 / a)
    return s


def mean_sd(xs):
    n = len(xs)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(v)


def setup(pages, order, hdr, cell):
    h2, h3 = select(pages, order, hdr)
    ids = h2 + h3
    pc = [page_counts(pages, p, cell) for p in ids]
    tot = Counter()
    for c in pc:
        tot.update(c)
    return h2, h3, ids, pc, tot


def null_run(pc, tot, n_tot, size, cell, draws, seed):
    rng = random.Random(seed)
    out = []
    for _ in range(draws):
        idx = rng.sample(range(len(pc)), size)
        c3 = Counter()
        for i in idx:
            c3.update(pc[i])
        out.append(js_fast(tot, n_tot, c3, sum(c3.values()), cell["base"], cell["weight"]))
    return out


def exact_null(pc, tot, n_tot, size, cell):
    vals = []
    for idx in itertools.combinations(range(len(pc)), size):
        c3 = {}
        for i in idx:
            for t, k in pc[i].items():
                c3[t] = c3.get(t, 0) + k
        vals.append(js_fast(tot, n_tot, c3, sum(c3.values()), cell["base"], cell["weight"]))
    return vals


def controls():
    ok = []
    P = Counter({"a": 3, "b": 1})
    ok.append(("JS(P,P)=0", abs(js_counts(P, P, "2", "eq")) < 1e-12))
    ok.append(("disjoint=1 bit", abs(js_counts(Counter({"a": 2}), Counter({"b": 5}), "2", "eq") - 1) < 1e-12))
    Q = Counter({"a": 1, "c": 4})
    ok.append(("symmetric", abs(js_counts(P, Q, "2", "eq") - js_counts(Q, P, "2", "eq")) < 1e-12))
    n = Counter({"a": 3, "b": 1, "c": 4})
    tot = P + Q
    ok.append(("fast==direct", abs(js_fast(tot, 9, Q, 5, "2", "eq") - js_counts(P, Q, "2", "eq")) < 1e-12))
    ok.append(("fast==direct tok/ln", abs(js_fast(tot, 9, Q, 5, "e", "tok") - js_counts(P, Q, "e", "tok")) < 1e-12))
    return ok


def cell_name(cell):
    return " ".join(f"{k}={cell[k]}" for k in PRIMARY)


def grid():
    keys = list(PRIMARY)
    opts = dict(lines=["all", "P"], split=["dc", "d"], alt=["1", "2"], brace=["keep", "drop"],
                q=["keep", "drop"], base=["2", "e"], weight=["eq", "tok"])
    for vals in itertools.product(*[opts[k] for k in keys]):
        yield dict(zip(keys, vals))


def fmt(x):
    return f"{x:.6f}"


def main():
    mode, outdir, zl = sys.argv[1], sys.argv[2], sys.argv[3]
    pages, order, hdr = parse(zl)
    out = []
    ctl = controls()
    for name, ok in ctl:
        out.append(f"control {name}: {'pass' if ok else 'FAIL'}")
    if not all(ok for _, ok in ctl):
        out.append("CONTROL FAILED")
        print("\n".join(out))
        sys.exit(1)

    if mode == "freeze":
        h2, h3 = select(pages, order, hdr)
        rows = [("kind", "key", "value")]
        rows.append(("pages", "hand2_n", len(h2)))
        rows.append(("pages", "hand3_n", len(h3)))
        for p in h2:
            rows.append(("page", "h2:" + p, hdr[p][1]))
        for p in h3:
            rows.append(("page", "h3:" + p, hdr[p][1]))
        for cell in grid():
            c2, c3 = Counter(), Counter()
            for p in h2:
                c2.update(page_counts(pages, p, cell))
            for p in h3:
                c3.update(page_counts(pages, p, cell))
            js = js_counts(c2, c3, cell["base"], cell["weight"])
            rows.append(("obs", cell_name(cell),
                         f"tok2={sum(c2.values())};tok3={sum(c3.values())};typ2={len(c2)};typ3={len(c3)};"
                         f"union={len(set(c2)|set(c3))};js={fmt(js)}"))
        with open(f"{outdir}/counts_frozen.csv", "w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        print("\n".join(out))
        print("wrote counts_frozen.csv", len(rows), "rows")
        return

    cell = dict(PRIMARY, **EXTRA)
    for kv in sys.argv[4:]:
        k, v = kv.split("=")
        cell[k] = v
    h2, h3, ids, pc, tot = setup(pages, order, hdr, cell)
    n_tot = sum(tot.values())
    c2, c3 = Counter(), Counter()
    for c in pc[: len(h2)]:
        c2.update(c)
    for c in pc[len(h2):]:
        c3.update(c)
    obs = js_counts(c2, c3, cell["base"], cell["weight"])
    out.append("cell: " + " ".join(f"{k}={v}" for k, v in cell.items()))
    out.append(f"hand2 pages {len(h2)}  hand3 pages {len(h3)}  tokens {sum(c2.values())}/{sum(c3.values())}")
    out.append(f"observed JS {obs:.6f}")
    size = len(h3)

    ex = exact_null(pc, tot, n_tot, size, cell)
    em, esd = mean_sd(ex)
    k_ex = sum(1 for v in ex if v >= obs - 1e-12)
    out.append(f"exact splits {len(ex)}  null mean {em:.6f}  sd {esd:.6f}  max {max(ex):.6f}")
    out.append(f"exact p {k_ex}/{len(ex)} = {k_ex/len(ex):.6f}")

    big = null_run(pc, tot, n_tot, size, cell, 20000, 13550)
    bm, bsd = mean_sd(big)
    kb = sum(1 for v in big if v >= obs - 1e-12)
    out.append(f"MC 20000 (seed 13550) mean {bm:.6f} sd {bsd:.6f} SE {bsd/math.sqrt(20000):.6f}  k {kb}  p(1+k)/(N+1) {(1+kb)/20001:.6f}")

    sm = null_run(pc, tot, n_tot, size, cell, 200, 1355)
    mm, msd = mean_sd(sm)
    ks = sum(1 for v in sm if v >= obs - 1e-12)
    out.append(f"MC 200 (seed 1355) mean {mm:.6f} sd {msd:.6f} SE {msd/math.sqrt(200):.6f}  k {ks}  p(1+k)/(N+1) {(1+ks)/201:.6f}  k/N {ks/200:.6f}")

    rng = random.Random(99)
    floor_n = 0
    means = []
    for _ in range(1000):
        d = [ex[rng.randrange(len(ex))] for _ in range(200)]
        means.append(sum(d) / 200)
        if not any(v >= obs - 1e-12 for v in d):
            floor_n += 1
    out.append(f"1000 replications of 200 draws from the exact null: at floor {floor_n}/1000; "
               f"mean of means {sum(means)/1000:.6f}, sd of means {mean_sd(means)[1]:.6f}")

    se_t = esd / math.sqrt(200)
    tol_mean = 4 * se_t + 0.0005
    pe = k_ex / len(ex)
    se_p = math.sqrt(pe * (1 - pe) / 200) if pe > 0 else 0.0
    tol_p = 4 * se_p + 0.0005
    r = []
    r.append(("R1", "hand-2 pages", TARGET["h2"], len(h2), len(h2) == TARGET["h2"]))
    r.append(("R2", "hand-3 pages", TARGET["h3"], len(h3), len(h3) == TARGET["h3"]))
    r.append(("R3", "JS", TARGET["js"], f"{obs:.6f}", round(obs, 3) == TARGET["js"]))
    r.append(("R4", "null mean (exact; tol %.4f)" % tol_mean, TARGET["null"], f"{em:.6f}",
              abs(em - TARGET["null"]) <= tol_mean))
    p_ok = (ks == 0) and (pe <= 0.01)
    r.append(("R5", "p (200-draw k=%d, exact %.6f; tol-form %s)" % (ks, pe, abs(pe - TARGET["p"]) <= tol_p),
              TARGET["p"], f"{(1+ks)/201:.6f}", p_ok))
    r.append(("R6", "call p<.01", "differ", "differ" if (pe < 0.01 and (1 + ks) / 201 < 0.01) else "not differ",
              pe < 0.01 and (1 + ks) / 201 < 0.01))
    out.append("")
    for row in r:
        out.append("%s %s target %s own %s -> %s" % (row[0], row[1], row[2], row[3], "match" if row[4] else "MISMATCH"))
    with open(f"{outdir}/cell_{'_'.join(f'{k}-{cell[k]}' for k in cell)}.txt", "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
