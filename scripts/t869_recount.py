"""T869: independent recount of T860's i-run direction. See results/t869/plan.md.

Standalone: standard library only, no imports from the reviewed scripts.
Usage: t869_recount.py DL_DIR OUT_DIR T860_RESULTS_DIR
"""
import csv
import itertools
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

DL, OUT, REF = (Path(a) for a in sys.argv[1:4])
FILES = {"ZL": DL / "ivtff/ZL3b-n.txt", "IT": DL / "ivtff/IT2a-n.txt"}
CAP = 4
HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")
ALT = re.compile(r"\[([^:\]]*)(:[^\]]*)?\]")
LIG = re.compile(r"\{([^}]*)\}")
WORD = re.compile(r"[a-z]+")
TAG = re.compile(r"<[^>]*>")


# ---------------------------------------------------------------- parsing
def locus_lines(path):
    """Yield (file line number, page, locus number, text, page variables) for paragraph loci."""
    meta = {}
    with open(path, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            raw = raw.rstrip("\n")
            h = HEAD.match(raw)
            if h:
                meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
                continue
            m = LOCUS.match(raw)
            if m and m[4].startswith("P"):
                yield n, m[1], int(m[2]), m[5], meta


def words_stated(text, tilde="join"):
    """Retained words as the T412b loader reads them: <-> is a word space; every other tag is deleted
    (so <~> joins its neighbours unless tilde == 'space'); {x} -> x; first of [a:b]; ',' = '.'; a-z words only."""
    t = ALT.sub(r"\1", text).replace("<->", ".")
    if tilde == "space":
        t = t.replace("<~>", ".")
    t = LIG.sub(r"\1", TAG.sub("", t)).replace(",", ".")
    return [w for w in t.split(".") if WORD.fullmatch(w)]


def retained_lines(path, tilde="join"):
    """page -> [(file line, locus num, words)] for pages with $L=A/B and lines with at least one word; page -> layout."""
    pages, layout = defaultdict(list), {}
    for n, pg, num, text, meta in locus_lines(path):
        lg = meta.get(pg, {}).get("L")
        if lg not in ("A", "B"):
            continue
        ws = words_stated(text, tilde)
        if ws:
            pages[pg].append((n, num, ws))
            layout[pg] = lg
    return pages, layout


def tokens_numeric(text):
    """Raw tokens with unreadable slots kept (None): <-> and <~> both separate tokens."""
    t = ALT.sub(r"\1", text.replace("<%>", "").replace("<$>", ""))
    t = re.sub(r"<!.*?>|<@[^>]*>", "", t)
    t = LIG.sub(r"\1", t).replace("<->", ".").replace("<~>", ".")
    t = TAG.sub("", t).replace(",", ".")
    toks = [re.sub(r"\s", "", x) for x in t.split(".")]
    return [x if WORD.fullmatch(x) else None for x in toks if x]


# ---------------------------------------------------------------- pairing
def irun(word):
    """(frame, run length) when the word has exactly one maximal run of i, else None. Frame = text either side."""
    runs = [m for m in re.finditer(r"i+", word)]
    if len(runs) != 1:
        return None
    m = runs[0]
    return (word[:m.start()], word[m.end():]), m.end() - m.start()


def compare(a, b, cap=CAP):
    x, y = irun(a), irun(b)
    if x and y and x[0] == y[0]:
        return min(x[1], cap), min(y[1], cap)
    return None


def pair_stated(zl, it, cap=CAP):
    """Rows (layout, page, line idx, word idx, ZL length, IT length, ZL file line, IT file line, raw lens)."""
    zp, zlay = zl
    ip, _ = it
    rows = []
    for pg in sorted(zp):
        if pg not in ip or len(zp[pg]) != len(ip[pg]):
            continue
        for i, (a, b) in enumerate(zip(zp[pg], ip[pg]), 1):
            if len(a[2]) != len(b[2]):
                continue
            for j, (u, v) in enumerate(zip(a[2], b[2]), 1):
                r = compare(u, v, cap)
                if r:
                    rows.append((zlay[pg], pg, i, j, *r, a[0], b[0], irun(u)[1], irun(v)[1]))
    return rows


def pair_numeric(zpath, ipath, cap=CAP):
    def keyed(path):
        d, meta_all = {}, {}
        for n, pg, num, text, meta in locus_lines(path):
            d[pg, num] = tokens_numeric(text)
            meta_all[pg] = meta.get(pg, {})
        return d, meta_all
    z, zm = keyed(zpath)
    t, _ = keyed(ipath)
    rows = []
    for pg, num in sorted(z.keys() & t.keys()):
        lg = zm.get(pg, {}).get("L")
        a, b = z[pg, num], t[pg, num]
        if lg not in ("A", "B") or not a or len(a) != len(b):
            continue
        for j, (u, v) in enumerate(zip(a, b), 1):
            if u and v:
                r = compare(u, v, cap)
                if r:
                    rows.append((lg, pg, num, j, *r))
    return rows


# ---------------------------------------------------------------- statistics
def by_page(rows):
    n, plus, minus = Counter(), Counter(), Counter()
    for r in rows:
        k = (r[0], r[1])
        n[k] += 1
        plus[k] += r[4] > r[5]
        minus[k] += r[4] < r[5]
    return n, plus, minus


def tail_dp(weights, d):
    """P(|S| >= |d|) over independent sign flips of the integer weights, with an integer array DP."""
    tot = sum(weights)
    arr = [0] * (2 * tot + 1)
    arr[tot] = 1
    for w in weights:
        new = [0] * len(arr)
        for s, c in enumerate(arr):
            if c:
                new[s + w] += c
                new[s - w] += c
        arr = new
    k = len(weights)
    hit = sum(c for s, c in enumerate(arr) if abs(s - tot) >= abs(d))
    assert sum(arr) == 2 ** k
    return Fraction(hit, 2 ** k)


def tail_brute(weights, d):
    k = len(weights)
    hit = sum(abs(sum(w * s for w, s in zip(weights, sg))) >= abs(d)
              for sg in itertools.product((-1, 1), repeat=k))
    return Fraction(hit, 2 ** k)


def swap_test(per_page):
    d = sum(per_page)
    return d, tail_dp(sorted(abs(v) for v in per_page if v), d)


def summarize(rows, keys_filter):
    n, plus, minus = by_page(rows)
    ks = [k for k in sorted(n) if keys_filter(k)]
    cnt = (sum(n[k] for k in ks), sum(plus[k] for k in ks), sum(minus[k] for k in ks))
    d, p = swap_test([plus[k] - minus[k] for k in ks])
    assert d == cnt[1] - cnt[2]
    return cnt, d, p


def write(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- run
OUT.mkdir(parents=True, exist_ok=True)
checks = []


def check(cid, what, expected, observed, case=""):
    ok = expected == observed
    st = "info" if expected == "info" else "pass" if ok else "FAIL"
    checks.append([cid, what, expected, observed, st, case])
    print(cid, what, "| expected", expected, "| got", observed, "|", st, case, flush=True)


zl = retained_lines(FILES["ZL"])
it = retained_lines(FILES["IT"])
rows = pair_stated(zl, it)
n, plus, minus = by_page(rows)
(cnt, d, p) = summarize(rows, lambda k: True)
rate = (cnt[1] and 1) and (sum(1 for r in rows if r[4] != r[5]) / cnt[0])
disc = sum(1 for r in rows if r[4] != r[5])

# C1-C3
check("C1", "comparable positions", 3866, cnt[0])
check("C2", "discordant pairs", 71, disc)
check("C2", "unsigned rate rounded", ".018", f"{disc / cnt[0]:.3f}".lstrip("0"))
check("C3", "ZL longer", 52, cnt[1])
check("C3", "IT2a longer", 19, cnt[2])
check("C3", "D", 33, d)
check("C4", "pooled exact p (6 d.p.)", "0.000707", f"{float(p):.6f}")
for sec, exp in (("A", (1182, 13, 7, "0.148438")), ("B", (2684, 39, 12, "0.003598"))):
    c, dd, pp = summarize(rows, lambda k, s=sec: k[0] == s)
    check("C5", f"section {sec} row", exp, (*c, f"{float(pp):.6f}"))

# C6 page tables vs results/t860
ref_pages = {(r["section"], r["page"]): (int(r["comparable"]), int(r["ZL_longer"]), int(r["IT_longer"]))
             for r in read_csv(REF / "pages.csv") if r["sample"] == "T412b"}
mine = {k: (n[k], plus[k], minus[k]) for k in n}
bad = sorted(k for k in set(ref_pages) | set(mine) if ref_pages.get(k) != mine.get(k))
check("C6", "page table rows (T412b sample) equal", 0, len(bad),
      "; ".join(f"{k}: ref {ref_pages.get(k)} mine {mine.get(k)}" for k in bad[:10]))
ref_diff = {(r["section"], r["page"], int(r["line"]), int(r["word"]), int(r["ZL_length"]), int(r["IT_length"]))
            for r in read_csv(REF / "differences.csv") if r["sample"] == "T412b"}
my_diff = {(r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows if r[4] != r[5]}
check("C6", "differences.csv rows (T412b sample) symmetric difference", 0, len(ref_diff ^ my_diff),
      "; ".join(map(str, sorted(ref_diff ^ my_diff)[:10])))
pg_dir = Counter()
for k in n:
    dd = plus[k] - minus[k]
    if plus[k] or minus[k]:
        pg_dir["ZL" if dd > 0 else "IT" if dd < 0 else "eq"] += 1
check("C6", "pages ZL/IT2a/equal among pages with disagreements", (28, 8, 7), (pg_dir["ZL"], pg_dir["IT"], pg_dir["eq"]))
ref_un = {(r["page"], r["section"]): (int(r["comparable"]), int(r["disagreements"])) for r in read_csv(REF / "unsigned.csv")}
my_un = {(k[1], k[0]): (n[k], plus[k] + minus[k]) for k in n}
check("C6", "unsigned.csv rows equal", 0, len({k for k in set(ref_un) | set(my_un) if ref_un.get(k) != my_un.get(k)}))

# C7 numeric sample
nrows = pair_numeric(FILES["ZL"], FILES["IT"])
nc, nd, npv = summarize(nrows, lambda k: True)
check("C7", "numeric pooled", (4182, 55, 23, "0.002461"), (*nc, f"{float(npv):.6f}"))
for sec, exp in (("A", (1286, 13, 7)), ("B", (2896, 42, 16))):
    c, dd, pp = summarize(nrows, lambda k, s=sec: k[0] == s)
    check("C7", f"numeric {sec}", exp, c)
ref_nd = {(r["section"], r["page"], int(r["line"]), int(r["word"]), int(r["ZL_length"]), int(r["IT_length"]))
          for r in read_csv(REF / "differences.csv") if r["sample"] == "numeric"}
my_nd = {(r[0], r[1], r[2], r[3], r[4], r[5]) for r in nrows if r[4] != r[5]}
check("C7", "numeric differences.csv symmetric difference", 0, len(ref_nd ^ my_nd), "; ".join(map(str, sorted(ref_nd ^ my_nd)[:10])))

# C8 p arithmetic
pw = sorted(abs(plus[k] - minus[k]) for k in n if plus[k] != minus[k])
rng = random.Random(869)
ok_all = True
for _ in range(40):
    sub = rng.sample(pw, 14)
    dd = sum(rng.choice((-1, 1)) * w for w in sub)
    ok_all &= tail_dp(sorted(sub), dd) == tail_brute(sub, dd)
for sub in ([1, 1], [1, 1, 2, 3], [2, 2, 2, 2]):
    for dd in range(0, sum(sub) + 1):
        ok_all &= tail_dp(sub, dd) == tail_brute(sub, dd)
check("C8", "integer DP equals brute force (40 random 14-page subsets, small tie cases)", True, ok_all)
ref_score = {(r["sample"], r["section"]): r for r in read_csv(REF / "score.csv")}
check("C8", "exact fraction string vs score.csv pooled", ref_score["T412b", "pooled"]["exact_p"], str(p))
# Monte Carlo of the swap null
w = [plus[k] - minus[k] for k in n if plus[k] != minus[k]]
mc_n, hit = 400000, 0
for _ in range(mc_n):
    s = sum(x if rng.getrandbits(1) else -x for x in w)
    hit += abs(s) >= abs(d)
pm = hit / mc_n
se = (float(p) * (1 - float(p)) / mc_n) ** .5
check("C8", "Monte Carlo p within 4 s.e. of exact", True, abs(pm - float(p)) <= 4 * se, f"mc {pm:.6f} exact {float(p):.6f} se {se:.6f}")

# C9 self-copy
for nm, src in (("ZL", zl), ("IT", it)):
    selfrows = pair_stated(src, src)
    check("C9", f"self-copy {nm}: discordances", 0, sum(r[4] != r[5] for r in selfrows), f"comparable {len(selfrows)}")

# C10 cap
hand = [compare("aiiiin", "aiiiiin"), compare("ain", "aiin"), compare("aiin", "iin"), compare("iai", "iai"),
        compare("aiiiiiin", "aiiiin"), compare("ain", "aiiiiin")]
check("C10", "hand cases for cap and frame", [(4, 4), (1, 2), None, None, (4, 4), (1, 4)], hand)
uncapped = pair_stated(zl, it, cap=99)
extra = [r for r in uncapped if r[4] != r[5]]
capped_d = {(r[1], r[2], r[3]) for r in rows if r[4] != r[5]}
unc_d = {(r[1], r[2], r[3]) for r in extra}
check("C10", "discordances hidden by the cap (uncapped minus capped); informational", "info", f"{len(unc_d - capped_d)} extra without cap; capped set subset of uncapped: {capped_d <= unc_d}")
check("C10", "raw run lengths in comparable pairs (ZL, IT2a); informational", "info", f"max {max(max(r[-2], r[-1]) for r in rows)}; runs >= 5: {sum(r[-2] >= 5 or r[-1] >= 5 for r in rows)}")

# C11 gap marks: joined words
fail_rows = []
for nm in ("ZL", "IT"):
    for n_, pg, num, text, meta in locus_lines(FILES[nm]):
        t = ALT.sub(r"\1", text)
        for m in re.finditer(r"([^<>.,\s]?)(<~>|<->)([^<>.,\s]?)", t):
            mark = m[2]
            joined = mark == "<~>" and m[1] and m[3]
            if joined:
                fail_rows.append([nm, FILES[nm].name, n_, pg, num, mark, m[0], "joins words in the stated parse"])
check("C11", "words joined across <~> or <-> in stated parse", 0, len(fail_rows),
      "; ".join(f"{r[1]}:{r[2]} ({r[3]}.{r[4]})" for r in fail_rows))
write(OUT / "failing_cases.csv", "file reader_file line page locus mark context why".split(), fail_rows)
pairing_pages = {r[3] for r in fail_rows}
affected = []
for nm, row_ in ((r[0], r) for r in fail_rows):
    pass
for r in fail_rows:
    pg, line_no, num = r[3], r[2], r[4]
    zl_cnt = len(zl[0].get(pg, []))
    it_cnt = len(it[0].get(pg, []))
    affected.append((r[0], pg, num, line_no, zl_cnt, it_cnt))

# exploratory variant: <~> read as a word space in the stated parse
zl2 = retained_lines(FILES["ZL"], tilde="space")
it2 = retained_lines(FILES["IT"], tilde="space")
rows2 = pair_stated(zl2, it2)
c2, d2, p2 = summarize(rows2, lambda k: True)
ca, da, pa = summarize(rows2, lambda k: k[0] == "A")
cb, db, pb = summarize(rows2, lambda k: k[0] == "B")
variant = [["stated (<~> joins)", *cnt, d, float(p)],
           ["<~> as space (pooled)", *c2, d2, float(p2)],
           ["<~> as space A", *ca, da, float(pa)],
           ["<~> as space B", *cb, db, float(pb)]]
write(OUT / "variant.csv", "parse comparable ZL_longer IT_longer D exact_p".split(), variant)
before = {(r[1], r[2], r[3]) for r in rows}
after = {(r[1], r[2], r[3]) for r in rows2}
lost = sorted(before - after)
gained = sorted(after - before)
print("variant:", variant, "lost", len(lost), "gained", len(gained))
write(OUT / "variant_changes.csv", "change page line word".split(),
      [["lost", *x] for x in lost] + [["gained", *x] for x in gained])

# output tables
write(OUT / "pages_t869.csv", "section page comparable ZL_longer IT_longer D".split(),
      [[k[0], k[1], n[k], plus[k], minus[k], plus[k] - minus[k]] for k in sorted(n)])
write(OUT / "differences_t869.csv", "sample section page line word ZL_length IT_length zl_file_line it_file_line".split(),
      [["T412b", r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]] for r in rows if r[4] != r[5]] +
      [["numeric", r[0], r[1], r[2], r[3], r[4], r[5], "", ""] for r in nrows if r[4] != r[5]])
write(OUT / "checks.csv", "id check expected observed status case".split(), checks)
write(OUT / "affected_pages.csv", "reader page locus file_line zl_retained_lines it_retained_lines".split(), affected)
print("fails:", [c[0] + ":" + c[1] for c in checks if c[4] == "FAIL"])
