"""T1631: does the scribe copy the twin form seen in the line above?
Usage: python3 -I -B t1631_run.py DL MODE SOURCE OUT
  MODE   twins | control | score
  SOURCE IT2a | ZL3b
Writes only under OUT (results/t1631). Standard library only.
"""
import csv, hashlib, random, re, sys
from collections import Counter

CLASSES = ("ch/sh", "o/qo", "t/k")
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
MINTOK = 30
MINWORDS = 4
NULL_REPS = 10000
SEED = 1631
FIELD = 32
MASK = (1 << FIELD) - 1


def units(w):
    return UNIT.findall(w)


def parse(path):
    """List of lines: dict(page, para, idx (index in paragraph), words)."""
    lines, para, last_page, idx = [], -1, None, 0
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\w+)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw.rstrip("\n"))
        if not m:
            continue
        page, mark, t = m[1], m[3], m[4]
        start = page != last_page or mark in "@*" or "<%>" in t
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = t.replace("<->", ".").replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = t.replace("{", "").replace("}", "").replace(",", ".")
        words = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if start:
            para += 1
            idx = 0
        else:
            idx += 1
        last_page = page
        lines.append({"page": page, "para": para, "idx": idx, "words": words})
    return lines


def eligible(line):
    return len(line["words"]) >= MINWORDS


def mid_types(lines):
    c = Counter()
    for ln in lines:
        if eligible(ln):
            for w in ln["words"][1:-1]:
                c[w] += 1
    return c


def twin_pairs(counts):
    """{class: sorted list of (A, B)} from type counts alone."""
    ok = {w for w, n in counts.items() if n >= MINTOK}
    out = {c: set() for c in CLASSES}
    for a in ok:
        if a.startswith("ch") and "sh" + a[2:] in ok:
            out["ch/sh"].add((a, "sh" + a[2:]))
        if a.startswith("o") and "q" + a in ok:
            out["o/qo"].add((a, "q" + a))
        u = units(a)
        for i, x in enumerate(u):
            if x == "t":
                b = "".join(u[:i] + ["k"] + u[i + 1:])
                if b in ok:
                    out["t/k"].add((a, b))
    return {c: sorted(v) for c, v in out.items()}


def class_maps(pairs):
    """{class: {type: form}} and {class: {type: first twin}}; ambiguous types dropped."""
    form, twin = {}, {}
    for c in CLASSES:
        a_types = {a for a, b in pairs[c]}
        b_types = {b for a, b in pairs[c]}
        amb = a_types & b_types
        f, t = {}, {}
        for a, b in pairs[c]:
            if a in amb or b in amb:
                continue
            f[a], f[b] = 0, 1
            t.setdefault(a, b)
            t.setdefault(b, a)
        form[c], twin[c] = f, t
    return form, twin


def line_tokens(words, fm):
    """Per class: list of (index, form) for mid-line twin tokens; n = words."""
    n = len(words)
    out = []
    for c in CLASSES:
        f = fm[c]
        out.append([(i, f[words[i]]) for i in range(1, n - 1) if words[i] in f])
    return out


def pair_counts(lo, n, up, m):
    """Per class (pairs, agree) from lower tokens lo (line of n words), upper up (m words)."""
    res = []
    for cl, cu in zip(lo, up):
        np_ = na = 0
        for i, f in cl:
            best = None
            for j, g in cu:
                d = abs(i * (m - 1) - j * (n - 1))
                if 100 * d <= 15 * (n - 1) * (m - 1):
                    if best is None or d < best[0]:
                        best = (d, g)
            if best is not None:
                np_ += 1
                na += best[1] == f
        res.append((np_, na))
    return res


def pack(res):
    v = 0
    for k, (n, a) in enumerate(res):
        v |= n << (FIELD * (2 * k)) | a << (FIELD * (2 * k + 1))
    return v


def unpack(v):
    f = [(v >> (FIELD * k)) & MASK for k in range(6)]
    return [(f[0], f[1]), (f[2], f[3]), (f[4], f[5])]


def build_table(lines, fm, offset):
    """Lower-line records: (observed packed value, [candidate packed values])."""
    tok = [line_tokens(ln["words"], fm) if eligible(ln) else None for ln in lines]
    by_page = {}
    for k, ln in enumerate(lines):
        if tok[k] is not None:
            by_page.setdefault(ln["page"], []).append(k)
    # true partner: the line `offset` back in the same paragraph (consecutive file records)
    table = []
    for k, ln in enumerate(lines):
        if tok[k] is None or ln["idx"] < offset:
            continue
        p = k - offset
        if p < 0 or lines[p]["para"] != ln["para"] or lines[p]["idx"] != ln["idx"] - offset:
            continue
        if tok[p] is None:
            continue
        cands = [c for c in by_page[ln["page"]] if c != k and c != p]
        if not cands:
            continue
        n = len(ln["words"])
        obs = pack(pair_counts(tok[k], n, tok[p], len(lines[p]["words"])))
        cv = [pack(pair_counts(tok[k], n, tok[c], len(lines[c]["words"]))) for c in cands]
        table.append((obs, cv))
    return table


def score_table(table, seed):
    obs = sum(o for o, _ in table)
    vals = [cv for _, cv in table]
    ks = [len(cv) for cv in vals]
    rng = random.Random(seed)
    rnd = rng.random
    nulls = []
    for _ in range(NULL_REPS):
        nulls.append(sum([v[int(rnd() * k)] for v, k in zip(vals, ks)]))
    return unpack(obs), [unpack(x) for x in nulls], len(table)


def share(parts, which):
    if which == 3:
        n = sum(x[0] for x in parts)
        a = sum(x[1] for x in parts)
    else:
        n, a = parts[which]
    return (a / n if n else 0.0), n


def summarize(obs, nulls):
    rows = []
    for which in range(4):
        s, n = share(obs, which)
        ns = [share(x, which)[0] for x in nulls]
        mean = sum(ns) / len(ns)
        ge = sum(1 for x in ns if x >= s)
        sd = (sum((x - mean) ** 2 for x in ns) / len(ns)) ** 0.5
        p99 = sorted(ns)[int(0.99 * len(ns))]
        rows.append({"class": (CLASSES + ("pooled",))[which], "pairs": n, "share": s,
                     "null_mean": mean, "null_sd": sd, "null_p99": p99,
                     "excess": s - mean, "p": (1 + ge) / (len(ns) + 1)})
    return rows


def fmt_rows(rows):
    return [{k: (f"{v:.6f}" if isinstance(v, float) else v) for k, v in r.items()} for r in rows]


def verdict(pooled):
    if pooled["pairs"] < 300:
        return "undecided"
    if pooled["excess"] > 0 and pooled["p"] < 0.01:
        return "supported"
    if pooled["p"] > 0.05 or pooled["excess"] <= 0:
        return "refuted"
    return "mixed"


def passes(pooled):
    return pooled["excess"] > 0 and pooled["p"] < 0.01


def shuffled_copy(lines, rng):
    """Contents of eligible lines permuted among eligible slots of the same page."""
    new = [dict(ln) for ln in lines]
    pages = {}
    for k, ln in enumerate(lines):
        if eligible(ln):
            pages.setdefault(ln["page"], []).append(k)
    for page in sorted(pages):
        slots = pages[page]
        order = slots[:]
        rng.shuffle(order)
        for s, o in zip(slots, order):
            new[s]["words"] = list(lines[o]["words"])
    return new


def plant(lines, fm, tw, rng, prob=0.10):
    for k, ln in enumerate(lines):
        if not eligible(ln) or ln["idx"] < 1:
            continue
        p = k - 1
        if p < 0 or lines[p]["para"] != ln["para"] or not eligible(lines[p]):
            continue
        for ci, c in enumerate(CLASSES):
            n, m = len(ln["words"]), len(lines[p]["words"])
            lo = line_tokens(ln["words"], fm)[ci]
            up = line_tokens(lines[p]["words"], fm)[ci]
            for i, f in lo:
                best = None
                for j, g in up:
                    d = abs(i * (m - 1) - j * (n - 1))
                    if 100 * d <= 15 * (n - 1) * (m - 1):
                        if best is None or d < best[0]:
                            best = (d, g)
                if best is None:
                    continue
                if rng.random() < prob and best[1] != f:
                    ln["words"][i] = tw[c][ln["words"][i]]
    return lines


def main():
    dl, mode, source, out = sys.argv[1:5]
    path = f"{dl}/ivtff/{source}-n.txt"
    lines = parse(path)
    pairs = twin_pairs(mid_types(lines))
    fm, tw = class_maps(pairs)

    if mode == "twins":
        counts = {s: mid_types(parse(f"{dl}/ivtff/{s}-n.txt")) for s in ("IT2a", "ZL3b")}
        with open(f"{out}/twins.csv", "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["source", "class", "A_type", "B_type", "A_midline_tokens", "B_midline_tokens"])
            for s in ("IT2a", "ZL3b"):
                pr = twin_pairs(counts[s])
                for c in CLASSES:
                    for a, b in pr[c]:
                        w.writerow([s, c, a, b, counts[s][a], counts[s][b]])
        return

    # twin list from file must equal the recomputed list (it was fixed first)
    with open(f"{out}/twins.csv", newline="") as fh:
        listed = [r for r in csv.DictReader(fh) if r["source"] == source]
    chk = [(c, a, b) for c in CLASSES for a, b in pairs[c]]
    assert [(r["class"], r["A_type"], r["B_type"]) for r in listed] == chk, "twins.csv mismatch"

    if mode == "control":
        master = random.Random(SEED)
        lines_out = []
        res = {"unplanted": [], "planted": []}
        for arm in ("unplanted", "planted"):
            for i in range(20):
                s = master.randrange(2 ** 31)
                cp = shuffled_copy(lines, random.Random(f"{s}-copy"))
                if arm == "planted":
                    plant(cp, fm, tw, random.Random(f"{s}-plant"))
                table = build_table(cp, fm, 1)
                obs, nulls, nl = score_table(table, f"{s}-null")
                pooled = summarize(obs, nulls)[3]
                res[arm].append(pooled)
                lines_out.append({"arm": arm, "draw": i, "seed": s, "pairs": pooled["pairs"],
                                  "share": f"{pooled['share']:.6f}", "null_mean": f"{pooled['null_mean']:.6f}",
                                  "null_sd": f"{pooled['null_sd']:.6f}", "excess": f"{pooled['excess']:.6f}",
                                  "p": f"{pooled['p']:.6f}", "pass": int(passes(pooled))})
                print(arm, i, lines_out[-1]["pairs"], lines_out[-1]["excess"], lines_out[-1]["p"], flush=True)
        with open(f"{out}/control_{source}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(lines_out[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(lines_out)
        pp = sum(passes(x) for x in res["planted"])
        up = sum(passes(x) for x in res["unplanted"])
        ok = pp >= 18 and up <= 1
        with open(f"{out}/control_{source}.txt", "w") as fh:
            fh.write(f"source {source}\nplanted passes {pp}/20 (bar >= 18)\nunplanted passes {up}/20 (bar <= 1)\n"
                     f"control {'passed' if ok else 'control-failed'}\n")
        print("planted", pp, "unplanted", up, "ok" if ok else "control-failed")
        return

    if mode == "score":
        report, pooled = [], None
        for offset in (1, 2):
            table = build_table(lines, fm, offset)
            obs, nulls, nl = score_table(table, SEED)
            raw = summarize(obs, nulls)
            if offset == 1:
                pooled = raw[3]
            rows = fmt_rows(raw)
            for r in rows:
                r["offset"] = offset
                r["lower_lines"] = nl
            report.extend(rows)
        with open(f"{out}/scores_{source}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["offset", "class", "lower_lines", "pairs", "share", "null_mean",
                                               "null_sd", "null_p99", "excess", "p"], lineterminator="\n")
            w.writeheader()
            w.writerows(report)
        with open(f"{out}/verdict_{source}.txt", "w") as fh:
            fh.write(f"source {source}\npooled pairs {pooled['pairs']}\nexcess {pooled['excess']:.6f}\n"
                     f"p {pooled['p']:.6f}\nverdict {verdict(pooled)}\n")
        print(open(f"{out}/verdict_{source}.txt").read())


if __name__ == "__main__":
    main()
