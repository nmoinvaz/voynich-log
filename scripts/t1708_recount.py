"""T1708: independent recount of T841 (adjacent interior line glyph totals). Standard library only.

usage: python3 -I -B scripts/t1708_recount.py DL OUT [phase]
phase: all (default), inventory, toy, controls, score
"""
import csv
import itertools
import math
import os
import random
import re
import sys
from fractions import Fraction
from multiprocessing import Pool
from operator import sub

READINGS = ("ZL", "IT")
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
LOCUS = re.compile(r"^<([^.>\s]+)\.([^,>\s]+),([@+*=&])(\w+)>\s*(.*?)\s*$")
HEADER = re.compile(r"^<([^.>\s]+)>\s+<!\s.*?\$L=(\w)")
ALT = re.compile(r"\[([^\]]*)\]")
TAG = re.compile(r"<[^>]*>")
NUMPAGE = re.compile(r"f\d+[rv]\d?$")
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
PRIMARY = dict(braces="keep", alt=0, marks="text", nonp="break", apos="drop", pages="all")
REVIEWED = dict(PRIMARY, nonp="skip", apos="glyph", pages="num")
SCORED = REVIEWED
VARIANTS = [
    ("primary", PRIMARY),
    ("braces_deleted", dict(PRIMARY, braces="del")),
    ("alt_second", dict(PRIMARY, alt=1)),
    ("locus_marks", dict(PRIMARY, marks="locus")),
    ("nonp_skipped", dict(PRIMARY, nonp="skip")),
    ("apostrophe_glyph", dict(PRIMARY, apos="glyph")),
    ("numeric_pages", dict(PRIMARY, pages="num")),
    ("reviewed", REVIEWED),
    ("reviewed_braces_deleted", dict(REVIEWED, braces="del")),
]
N_FINAL = 9999
N_GATE = 999
TRIALS = 100
RHO = {"neg": 0.0, "plant": 0.35}
MIN_INT = 4


def glyph_count(text, braces="keep", alt=0, residual=None, apos="drop"):
    t = TAG.sub("", text)

    def pick(m):
        parts = m.group(1).split(":")
        return parts[min(alt, len(parts) - 1)]

    t = ALT.sub(pick, t)
    if braces == "del":
        t = re.sub(r"\{[^}]*\}", "", t)
    else:
        t = t.replace("{", "").replace("}", "")
    if apos == "drop":
        t = t.replace("'", "")
    t = re.sub(r"[.,\-\s]", "", t)
    if residual is not None:
        for ch in t:
            residual[ch] = residual.get(ch, 0) + 1
    return len(UNIT.findall(t))


def load(path):
    """-> (page_lang from headers, records [(page, id, marker, type, text)])"""
    lang, recs = {}, []
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("#") or not line.strip():
                continue
            m = HEADER.match(line)
            if m:
                lang[m.group(1)] = m.group(2)
                continue
            m = LOCUS.match(line)
            if m:
                recs.append((m.group(1), m.group(2), m.group(3), m.group(4), m.group(5)))
    return lang, recs


def paragraphs(recs, lang_map, cfg, residual=None):
    """explicit-mode paragraphs: list of (page, [glyph counts]) on A/B pages."""
    out, cur, curpage, prevpage = [], [], None, None

    def flush():
        nonlocal cur
        if cur:
            out.append((curpage, cur))
        cur = []

    for page, lid, mk, typ, text in recs:
        if page != prevpage:
            flush()
            prevpage = page
        if cfg["pages"] == "num" and not NUMPAGE.match(page):
            flush()
            continue
        if lang_map.get(page) not in ("A", "B"):
            flush()
            continue
        if not typ.startswith("P"):
            if cfg["nonp"] == "break":
                flush()
            continue
        if cfg["marks"] == "text":
            start, end = "<%>" in text, "<$>" in text
        else:
            start, end = mk in "@*", mk == "="
        if start:
            flush()
        curpage = page
        cur.append(glyph_count(text, cfg["braces"], cfg["alt"], residual, cfg["apos"]))
        if end:
            flush()
    flush()
    return out


def keep(paras):
    """-> kept [(page, interior)], n_short, n_empty"""
    kept, short, empty = [], 0, 0
    for page, lines in paras:
        inter = lines[1:-1]
        if len(inter) < MIN_INT:
            short += 1
        elif min(inter) == 0:
            empty += 1
        else:
            kept.append((page, inter))
    return kept, short, empty


def edge_sum(v):
    return sum(map(abs, map(sub, v, v[1:])))


def summarize(kept, lang_map, only=None):
    obs, null, pairs, npar = 0, Fraction(0), 0, 0
    for page, v in kept:
        if only and lang_map[page] != only:
            continue
        n = len(v)
        pw = sum(abs(a - b) for a, b in itertools.combinations(v, 2))
        obs += edge_sum(v)
        null += Fraction(2 * pw, n)
        pairs += n - 1
        npar += 1
    return npar, pairs, obs, null


def stat_row(kept, lang_map, only=None):
    npar, pairs, obs, null = summarize(kept, lang_map, only)
    s = Fraction(obs, pairs)
    nm = null / pairs
    red = 100 * (1 - s / nm)
    return dict(paragraphs=npar, pairs=pairs, obs_sum=obs, S=float(s), null_mean=float(nm),
                reduction=float(red))


# ---------------------------------------------------------------- toy
def toy(OUT):
    rows = []

    def add(name, ok, detail=""):
        rows.append((name, "pass" if ok else "FAIL", detail))

    for ms in ([1, 1, 2, 5, 5], [3, 3, 3, 3], [1, 2, 3, 4, 10, 10], [0, 7, 7, 7, 9, 12]):
        n = len(ms)
        perms = list(itertools.permutations(range(n)))
        tot = sum(edge_sum([ms[i] for i in p]) for p in perms)
        enum = Fraction(tot, len(perms))
        pw = sum(abs(a - b) for a, b in itertools.combinations(ms, 2))
        form = Fraction(2 * pw, n)
        add("exact_mean_%s" % "-".join(map(str, ms)), enum == form, "%s vs %s" % (enum, form))
        add("reversal_%s" % "-".join(map(str, ms)), edge_sum(ms) == edge_sum(ms[::-1]))
    L = {"p1": "A", "p2": "B", "p3": "C"}

    def rec(page, i, mk, typ, text):
        return (page, str(i), mk, typ, text)

    body = ["a b c d", "ab", "abc", "abcd", "abcde", "abcdef", "x"]
    r = [rec("p1", i, "+", "P0", body[i % 7]) for i in range(1, 9)]
    r[0] = rec("p1", 1, "@", "P0", "<%>" + body[0])
    r[-1] = rec("p1", 8, "=", "P0", body[0] + "<$>")
    r += [rec("p2", i, "+", "P0", "abcd") for i in range(1, 8)]
    r += [rec("p3", i, "+", "P0", "abcd") for i in range(1, 8)]
    ps = paragraphs(r, L, PRIMARY)
    add("page_break_and_language", [p for p, _ in ps] == ["p1", "p2"], str([(p, len(x)) for p, x in ps]))
    add("para_lengths", [len(x) for _, x in ps] == [8, 7], str([len(x) for _, x in ps]))
    r2 = [rec("p1", 1, "@", "P0", "<%>ab")] + [rec("p1", i, "+", "P0", "abcd") for i in range(2, 5)]
    r2 += [rec("p1", 5, "+", "P0", "abcd<$>")] + [rec("p1", 6, "+", "P0", "<%>abcd")]
    r2 += [rec("p1", i, "+", "P0", "abcd") for i in range(7, 12)] + [rec("p1", 12, "+", "P0", "ab<$>")]
    ps = paragraphs(r2, L, PRIMARY)
    add("end_and_start_marks", [len(x) for _, x in ps] == [5, 7], str([len(x) for _, x in ps]))
    r3 = [rec("p1", 1, "@", "P0", "<%>ab"), rec("p1", 2, "+", "P0", "abc"), rec("p1", 3, "+", "L0", "abc"),
          rec("p1", 4, "+", "P0", "abc"), rec("p1", 5, "+", "P0", "abc")]
    ps = paragraphs(r3, L, PRIMARY)
    add("nonP_breaks", [len(x) for _, x in ps] == [2, 2], str([len(x) for _, x in ps]))
    ps = paragraphs(r3, L, dict(REVIEWED, pages="all"))
    add("nonP_skipped_in_reviewed_mode", [len(x) for _, x in ps] == [4], str([len(x) for _, x in ps]))
    add("apostrophe_glyph_in_reviewed_mode", glyph_count("o'y", apos="glyph") == 3)
    ps = [("p1", [5, 3, 4, 0, 6, 7, 2])]
    k, sh, em = keep(ps)
    add("empty_interior_rejected", (k, sh, em) == ([], 0, 1), str((k, sh, em)))
    ps = [("p1", [5, 3, 4, 4, 6])]
    k, sh, em = keep(ps)
    add("short_omitted", (k, sh, em) == ([], 1, 0), str((k, sh, em)))
    ps = [("p1", [5, 3, 4, 4, 6, 7, 1]), ("p1", [9, 1, 2, 3, 9])]
    k, sh, em = keep(ps)
    add("min_interior_four_kept", len(k) == 1 and k[0][1] == [3, 4, 4, 6, 7], str(k))
    # deliberate failure: bridging two paragraphs into one changes the pair count
    a = [3, 4, 4, 6]
    b = [7, 9, 9, 1]
    add("bridge_is_detected", edge_sum(a + b) != edge_sum(a) + edge_sum(b))
    for g, want in (("ochthy", 5), ("qokeey", 6), ("sh", 1), ("cfhey", 3), ("o{ck}y", 4),
                    ("[cth:oto]r", 2), ("@175;a", 2), ("o'y", 2), ("ab<->cd", 4)):
        add("glyphs_%s" % g, glyph_count(g) == want, "%d vs %d" % (glyph_count(g), want))
    path = os.path.join(OUT, "toy.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["check", "result", "detail"])
        w.writerows(rows)
    return all(r[1] == "pass" for r in rows)


# ---------------------------------------------------------------- controls
def gate_inputs(DL):
    out = {}
    lang, _ = load(os.path.join(DL, "ivtff", FILES["ZL"]))
    for rd in READINGS:
        _, recs = load(os.path.join(DL, "ivtff", FILES[rd]))
        kept, _, _ = keep(paragraphs(recs, lang, SCORED))
        out[rd] = [sorted(v) for _, v in kept]
    return out


def gate_job(args):
    DL, rd, arm = args
    sorted_paras = gate_inputs(DL)[rd]
    rho = RHO[arm]
    c = math.sqrt(1 - rho * rho)
    rows = []
    for t in range(1, TRIALS + 1):
        rs = random.Random("t1708|%s|%s|%d|scores" % (rd, arm, t))
        rx = random.Random("t1708|%s|%s|%d|exch" % (rd, arm, t))
        seqs = []
        for sv in sorted_paras:
            n = len(sv)
            z, prev = [], 0.0
            for i in range(n):
                prev = rs.gauss(0, 1) if i == 0 else rho * prev + c * rs.gauss(0, 1)
                z.append(prev)
            order = sorted(range(n), key=z.__getitem__)
            v = [0] * n
            for j, pos in enumerate(order):
                v[pos] = sv[j]
            seqs.append(v)
        obs = sum(edge_sum(v) for v in seqs)
        pool = [list(sv) for sv in sorted_paras]
        hits = 0
        for _ in range(N_GATE):
            tot = 0
            for v in pool:
                rx.shuffle(v)
                tot += sum(map(abs, map(sub, v, v[1:])))
            if tot <= obs:
                hits += 1
                if hits >= 50:
                    break
        rows.append((rd, arm, t, obs, hits, int((1 + hits) / (N_GATE + 1) <= 0.05)))
    return rows


def controls(DL, OUT):
    jobs = [(DL, rd, arm) for rd in READINGS for arm in ("neg", "plant")]
    with Pool(4) as p:
        res = p.map(gate_job, jobs)
    rows = sorted(r for rs in res for r in rs)
    with open(os.path.join(OUT, "trials.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "arm", "trial", "obs_sum", "hits_capped_at_50", "called"])
        w.writerows(rows)
    gate = {}
    for rd in READINGS:
        neg = sum(r[5] for r in rows if r[0] == rd and r[1] == "neg")
        pl = sum(r[5] for r in rows if r[0] == rd and r[1] == "plant")
        gate[rd] = (neg, pl)
    with open(os.path.join(OUT, "gate.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "negatives_called_of_100", "plants_called_of_100", "bar_met"])
        for rd in READINGS:
            neg, pl = gate[rd]
            w.writerow([rd, neg, pl, int(neg <= 10 and pl >= 80)])
    return gate


# ---------------------------------------------------------------- score
def score_job(args):
    DL, rd = args
    lang, _ = load(os.path.join(DL, "ivtff", FILES["ZL"]))
    _, recs = load(os.path.join(DL, "ivtff", FILES[rd]))
    kept, _, _ = keep(paragraphs(recs, lang, SCORED))
    obs = sum(edge_sum(v) for _, v in kept)
    pool = [list(v) for _, v in kept]
    rx = random.Random("t1708|final|%s" % rd)
    hits = 0
    for _ in range(N_FINAL):
        tot = 0
        for v in pool:
            rx.shuffle(v)
            tot += sum(map(abs, map(sub, v, v[1:])))
        if tot <= obs:
            hits += 1
    return rd, obs, hits


def main():
    DL, OUT = sys.argv[1], sys.argv[2]
    phase = sys.argv[3] if len(sys.argv) > 3 else "all"
    os.makedirs(OUT, exist_ok=True)
    lang, _ = load(os.path.join(DL, "ivtff", FILES["ZL"]))
    # inventory
    inv = []
    resid = {}
    for name, cfg in VARIANTS:
        for rd in READINGS:
            _, recs = load(os.path.join(DL, "ivtff", FILES[rd]))
            ps = paragraphs(recs, lang, cfg, resid if name == "primary" else None)
            kept, short, empty = keep(ps)
            for scope in (None, "A", "B"):
                r = stat_row(kept, lang, scope)
                inv.append([name, rd, scope or "Pooled", r["paragraphs"], r["pairs"], r["obs_sum"],
                            "%.3f" % r["S"], "%.3f" % r["null_mean"], "%.2f" % r["reduction"],
                            len(ps), short, empty])
            if name == "primary":
                with open(os.path.join(OUT, "paragraphs_%s.csv" % rd), "w", newline="") as f:
                    w = csv.writer(f, lineterminator="\n")
                    w.writerow(["page", "lang", "n_interior", "interior_glyphs"])
                    for page, v in kept:
                        w.writerow([page, lang[page], len(v), " ".join(map(str, v))])
    with open(os.path.join(OUT, "inventory.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "reading", "scope", "paragraphs", "pairs", "obs_sum", "S", "null_mean",
                    "reduction_pct", "paragraphs_total_AB", "short_omitted", "empty_omitted"])
        w.writerows(inv)
    with open(os.path.join(OUT, "residual_chars.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["char", "count"])
        for ch, n in sorted(resid.items()):
            w.writerow([ch, n])
    if phase == "inventory":
        return
    ok = toy(OUT)
    print("toy", "pass" if ok else "FAIL", flush=True)
    if phase == "toy" or not ok:
        return
    gate = controls(DL, OUT)
    print("gate", gate, flush=True)
    if phase == "controls":
        return
    if not all(n <= 10 and p >= 80 for n, p in gate.values()):
        print("control failed; not scoring")
        return
    with Pool(2) as p:
        res = p.map(score_job, [(DL, rd) for rd in READINGS])
    with open(os.path.join(OUT, "draws.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "obs_sum", "hits_at_or_below", "draws", "p"])
        for rd, obs, hits in sorted(res):
            w.writerow([rd, obs, hits, N_FINAL, "%.4f" % ((1 + hits) / (N_FINAL + 1))])


if __name__ == "__main__":
    main()
