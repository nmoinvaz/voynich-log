"""T1707: independent recount of T1286 (conjugate herbal leaves sharing vocabulary).

usage: python3 t1707_recount.py IVTFF_DIR OUT_DIR [gate_loaders]
gate_loaders: comma list of loaders to run the planted control under (default retain).
Standard library only. Every dict/set iteration is sorted.
"""
import csv
import math
import os
import random
import re
import sys

NDRAWS = 20000
NTRIALS = 20
BASE = {"ZL3b": 1286000, "IT2a": 1287000}
LOADERS = ("retain", "delete")
READINGS = ("ZL3b", "IT2a")
HDR = re.compile(r"^<(f[^.>\s]+)>\s+<!\s*(.*)>\s*$")
LOC = re.compile(r"^<(f[^.>\s]+)\.[^,>]*,(.)(\w+)>\s*(.*)$")
FOLIO = re.compile(r"^f(\d+)([rv])(\d*)$")
TOK = re.compile(r"[a-z]+")


def read_headers(path):
    pages = {}
    with open(path, encoding="utf-8") as fh:
        for ln, line in enumerate(fh, 1):
            m = HDR.match(line.rstrip("\n"))
            if not m:
                continue
            kv = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
            pages[m.group(1)] = (ln, kv)
    return pages


def tokens(text, loader):
    t = re.sub(r"<[-~]>", " ", text)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    if loader == "delete":
        t = re.sub(r"\{[^}]*\}", "", t)
    else:
        t = t.replace("{", "").replace("}", "")
    out = []
    for w in re.split(r"[.,\s]+", t):
        if w and TOK.fullmatch(w):
            out.append(w)
    return out


def read_text(path, loader):
    """folio -> list of tokens from P loci, file order; also line counts."""
    by = {}
    nlines = 0
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = LOC.match(line.rstrip("\n"))
            if not m or not m.group(3).startswith("P"):
                continue
            nlines += 1
            by.setdefault(m.group(1), []).extend(tokens(m.group(4), loader))
    return by, nlines


def build_leaves(pages):
    leaves = {}
    notes = []
    for folio in sorted(pages):
        m = FOLIO.match(folio)
        if not m:
            notes.append(f"skip {folio}")
            continue
        _, kv = pages[folio]
        key = (kv.get("Q"), kv.get("F"))
        lf = leaves.setdefault(key, {"pages": [], "B": set(), "I": set(), "L": set(),
                                     "H": set(), "num": set(), "sides": set()})
        lf["pages"].append(folio)
        lf["B"].add(kv.get("B"))
        lf["I"].add(kv.get("I"))
        lf["L"].add(kv.get("L"))
        lf["H"].add(kv.get("H"))
        lf["num"].add(int(m.group(1)))
        lf["sides"].add(m.group(2))
    return leaves, notes


def rank_quires(leaves):
    quires = {}
    for key in sorted(leaves):
        quires.setdefault(key[0], []).append(key)
    rank = {}
    anomalies = []
    for q in sorted(quires):
        order = sorted(quires[q], key=lambda k: min(leaves[k]["num"]))
        if order != sorted(order, key=lambda k: k[1]):
            anomalies.append(f"quire {q}: folio order differs from F order")
        for i, k in enumerate(order, 1):
            rank[k] = i
            if len(leaves[k]["num"]) != 1:
                anomalies.append(f"leaf {k} has folio numbers {sorted(leaves[k]['num'])}")
            if len(leaves[k]["B"]) != 1:
                anomalies.append(f"leaf {k} has several B")
    return rank, anomalies


def eligible_base(lf):
    return (lf["sides"] == {"r", "v"} and lf["I"] == {"H"} and len(lf["L"]) == 1
            and next(iter(lf["L"])) in ("A", "B") and len(lf["H"]) == 1
            and (next(iter(lf["H"])) or "").isdigit() and len(lf["B"]) == 1)


def vec(toks):
    d = {}
    for w in toks:
        d[w] = d.get(w, 0) + 1
    return d


def cosine(a, b):
    if len(a) > len(b):
        a, b = b, a
    dot = sum(c * b[w] for w, c in sorted(a.items()) if w in b)
    na = sum(c * c for c in a.values())
    nb = sum(c * c for c in b.values())
    return dot / math.sqrt(na * nb)


def structure(leaves, rank, elig):
    """elig: sorted list of leaf keys. Returns pair list and strata info."""
    strata = {}
    for k in elig:
        lf = leaves[k]
        s = (k[0], next(iter(lf["H"])), next(iter(lf["L"])))
        strata.setdefault(s, []).append(k)
    pairs = []
    for s in sorted(strata):
        ks = sorted(strata[s], key=lambda k: rank[k])
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i], ks[j]
                conj = next(iter(leaves[a]["B"])) == next(iter(leaves[b]["B"]))
                pairs.append({"s": s, "a": a, "b": b, "dist": abs(rank[a] - rank[b]),
                              "conj": conj})
    for p in pairs:
        p["id"] = (p["s"], p["a"], p["b"])
    targets = []
    for p in pairs:
        if p["conj"]:
            pool = [q for q in pairs if (not q["conj"]) and q["s"] == p["s"]
                    and q["dist"] == p["dist"]]
            targets.append((p, pool))
    return pairs, targets


def run_test(vecs, targets, seed, ndraws=NDRAWS):
    rows = []
    for p, pool in targets:
        if not pool:
            continue
        c = cosine(vecs[p["a"]], vecs[p["b"]])
        pc = [cosine(vecs[q["a"]], vecs[q["b"]]) for q in pool]
        mean = math.fsum(pc) / len(pc)
        rows.append((p, c, mean, pc))
    m = len(rows)
    if m == 0:
        return None
    diffs = [c - mean for _, c, mean, _ in rows]
    D = math.fsum(diffs) / m
    offs = [[x - mean for x in pc] for _, _, mean, pc in rows]
    rng = random.Random(seed)
    up = lo = 0
    for _ in range(ndraws):
        pd = math.fsum(o[rng.randrange(len(o))] for o in offs) / m
        if pd >= D:
            up += 1
        if pd <= D:
            lo += 1
    maxd = math.fsum(max(pc) - mean for _, _, mean, pc in rows) / m
    pos = sum(1 for d in diffs if d > 0)
    return {"m": m, "D": D, "up": up, "lo": lo, "pup": (1 + up) / (ndraws + 1),
            "plo": (1 + lo) / (ndraws + 1), "maxD": maxd, "pos": pos, "rows": rows}


def plant(toks, leaves_elig_conj, seed):
    rng = random.Random(seed)
    new = {k: list(v) for k, v in toks.items()}
    for a, b in leaves_elig_conj:
        recv, donor = (a, b) if rng.random() < 0.5 else (b, a)
        n = len(toks[recv])
        k = int(math.floor(0.05 * n + 0.5))
        pos = rng.sample(range(n), k)
        for i in sorted(pos):
            new[recv][i] = rng.choice(toks[donor])
    return new


def main():
    ivtff, out = sys.argv[1], sys.argv[2]
    gate_loaders = (sys.argv[3] if len(sys.argv) > 3 else "retain").split(",")
    os.makedirs(out, exist_ok=True)
    zl = os.path.join(ivtff, "ZL3b-n.txt")
    pages = read_headers(zl)
    leaves, notes = build_leaves(pages)
    rank, anomalies = rank_quires(leaves)

    counts, leafrows, pairrows, scorerows, gaterows, trialrows, ctxrows = [], [], [], [], [], [], []
    for loader in LOADERS:
        for rd in READINGS:
            text, nlines = read_text(os.path.join(ivtff, rd + "-n.txt"), loader)
            toks = {}
            for k in sorted(leaves):
                lf = leaves[k]
                t = []
                for side in ("r", "v"):
                    for fol in sorted(f for f in lf["pages"] if FOLIO.match(f).group(2) == side):
                        t.extend(text.get(fol, []))
                toks[k] = t
            elig = [k for k in sorted(leaves, key=lambda k: (k[0], rank[k]))
                    if eligible_base(leaves[k]) and toks[k]]
            ctxrows.append((loader, rd, nlines, sum(len(v) for v in text.values()),
                            len(elig), sum(len(toks[k]) for k in elig)))
            for k in sorted(leaves, key=lambda k: (k[0], rank[k])):
                lf = leaves[k]
                leafrows.append((loader, rd, k[0], k[1], rank[k], "/".join(sorted(lf["B"])),
                                 "+".join(sorted(lf["pages"])), "".join(sorted(lf["I"])),
                                 "".join(sorted(x or "?" for x in lf["L"])),
                                 "".join(sorted(x or "?" for x in lf["H"])),
                                 int(k in elig), len(toks[k])))
            pairs, targets = structure(leaves, rank, elig)
            vecs = {k: vec(toks[k]) for k in elig}
            res = run_test(vecs, targets, BASE[rd] + 100)
            for q in sorted({k[0] for k in leaves}):
                ec = sum(1 for p in pairs if p["conj"] and p["s"][0] == q)
                op = sum(1 for p in pairs if not p["conj"] and p["s"][0] == q)
                mc = sum(1 for p, pool in targets if pool and p["s"][0] == q)
                counts.append((loader, rd, q, ec, op, mc))
            matched = [(p, pool) for p, pool in targets if pool]
            union = sorted({q["id"] for _, pool in matched for q in pool})
            hands = sorted({(p["s"][1], p["s"][2]) for p, _ in matched})
            nel = len(elig)
            ctxrows.append((loader, rd, "summary", "eligible_leaves", nel, ""))
            ctxrows.append((loader, rd, "summary", "eligible_conj", sum(1 for p in pairs if p["conj"]), ""))
            ctxrows.append((loader, rd, "summary", "other_pairs", sum(1 for p in pairs if not p["conj"]), ""))
            ctxrows.append((loader, rd, "summary", "matched", len(matched), ""))
            ctxrows.append((loader, rd, "summary", "unmatched", len(targets) - len(matched), ""))
            ctxrows.append((loader, rd, "summary", "pool_union_distinct", len(union), ""))
            ctxrows.append((loader, rd, "summary", "pool_size_sum", sum(len(pl) for _, pl in matched), ""))
            ctxrows.append((loader, rd, "summary", "matched_hand_lang", ";".join(f"H{h}L{l}" for h, l in hands), ""))
            for p, pool in targets:
                f = lambda k: str(min(leaves[k]["num"]))
                pairrows.append((loader, rd, p["s"][0], p["dist"], p["s"][1], p["s"][2],
                                 f(p["a"]) + "-" + f(p["b"]), len(pool),
                                 ";".join(f(q["a"]) + "-" + f(q["b"]) for q in pool)))
            if res:
                scorerows.append((loader, rd, res["m"], f"{res['D']:.10f}", res["up"], res["lo"],
                                  f"{res['pup']:.10g}", f"{res['plo']:.10g}", res["pos"],
                                  f"{res['maxD']:.10f}"))
                for p, c, mean, pc in res["rows"]:
                    f = lambda k: str(min(leaves[k]["num"]))
                    ctxrows.append((loader, rd, "contrast", p["s"][0] + str(p["dist"]) + " " + f(p["a"]) + "-" + f(p["b"]),
                                    f"{c:.10f}", f"{mean:.10f}"))
            if loader in gate_loaders:
                conjp = [(p["a"], p["b"]) for p in pairs if p["conj"]]
                hits = 0
                for t in range(1, NTRIALS + 1):
                    ptoks = plant({k: toks[k] for k in elig}, conjp, BASE[rd] + t)
                    pv = {k: vec(ptoks[k]) for k in elig}
                    r = run_test(pv, targets, BASE[rd] + 100 + t)
                    ok = r["pup"] < 0.01
                    hits += ok
                    trialrows.append((loader, rd, t, r["m"], f"{r['D']:.10f}", r["up"], f"{r['pup']:.10g}", int(ok)))
                gaterows.append((loader, rd, hits, NTRIALS, 16, int(hits >= 16)))

    def wr(name, header, rows):
        with open(os.path.join(out, name), "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)

    wr("counts.csv", "loader reading quire eligible_conj other_pairs matched_conj".split(), counts)
    wr("leaves.csv", "loader reading Q F rank B pages I L H eligible tokens".split(), leafrows)
    wr("pairs.csv", "loader reading Q dist H L conjugate pool_size pool".split(), pairrows)
    wr("scores.csv", "loader reading matched D upper_hits lower_hits upper_p lower_p positive max_pseudoD".split(), scorerows)
    wr("gate.csv", "loader reading detections trials required pass".split(), gaterows)
    wr("trials.csv", "loader reading trial matched D upper_hits upper_p detected".split(), trialrows)
    wr("context.csv", "loader reading what value1 value2 value3".split(), ctxrows)
    with open(os.path.join(out, "notes.txt"), "w") as fh:
        for n in notes + anomalies:
            fh.write(n + "\n")


main()
