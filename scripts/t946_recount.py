"""T946: independent recount of T936's in-word glyph repeats (R, exact null mean, D)."""
import csv, math, random, re, sys
from collections import Counter
from pathlib import Path

CELLS = [("IT2a", "A", 11081), ("IT2a", "B", 22797), ("ZL3b", "A", 11194), ("ZL3b", "B", 23002)]
README = {  # T936 README.md result table: types4+, R, null mean, D
    "IT2a-B": (4470, .392, .526, -.134), "ZL3b-B": (4402, .397, .534, -.137),
    "IT2a-A": (2926, .444, .507, -.063), "ZL3b-A": (2887, .437, .505, -.068)}
GLYPH = re.compile(r"ch|sh|[a-z]")
LOCUS = re.compile(r"<(f\w+)\.(\d+)([a-z]?),([@+*=~&-]?)(\w+)>\s*(.*)")
HEAD = re.compile(r"<(f\w+)>\s*<!(.*)>")


def lines_of(path):
    page_lang = {}
    for no, raw in enumerate(Path(path).read_text(encoding="utf-8", errors="replace").split("\n"), 1):
        h = HEAD.match(raw)
        if h:
            page_lang[h[1]] = dict(re.findall(r"\$(\w)=(\S+)", h[2])).get("L"); continue
        m = LOCUS.match(raw)
        if m: yield no, m[1], m[5], m[6], page_lang.get(m[1])


def words_plan_only(txt):
    """Reading from the plan alone: gap marks, commas and dots split words; first branch of [a:b]; braces kept;
    other <..> tags removed; any word with a ? is dropped."""
    t = re.sub(r"<[-~]>", ".", txt)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"[{}]", "", t).replace(",", ".")
    return [w for w in t.split(".") if w and "?" not in w]


def words_adopted(txt):
    """Convention taken from the reviewed code: as above, then keep only words that are wholly a-z."""
    t = re.sub(r"<[-~]>", ".", txt)
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
    t = re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
    return [w for w in t.split(".") if w and re.fullmatch(r"[a-z]+", w)]


PAGE_OK = re.compile(r"f\d+[rv]\d?")


def cell_words(path, lang, fn, fros=True):
    out = []
    for no, page, loc, txt, L in lines_of(path):
        if L != lang or not loc.startswith("P"): continue
        if not fros and not PAGE_OK.fullmatch(page): continue
        out.extend(fn(txt))
    return out


def glyphs(w): return GLYPH.findall(w)


def has_repeat(g):
    return any(g[i] == g[j] for i in range(len(g)) for j in range(i + 2, len(g)))


def stat(words, minlen=4):
    c = Counter(words); byl = {}
    for w in sorted(c):
        g = glyphs(w)
        if len(g) >= minlen: byl.setdefault(len(g), []).append(g)
    nt = sum(len(v) for v in byl.values())
    rep = sum(has_repeat(g) for v in byl.values() for g in v)
    return byl, nt, rep


def p_clean(L, cnt, N):
    """P(a random ordered draw of L glyphs from a pool with counts cnt has every glyph once or twice side by side)."""
    poly = {(0, 0): 1.0}
    for c in cnt:
        a, b = c * (c - 1), c; new = dict(poly)
        for (k, s), v in poly.items():
            if a: new[(k + 1, s)] = new.get((k + 1, s), 0.0) + v * a
            new[(k, s + 1)] = new.get((k, s + 1), 0.0) + v * b
        poly = new
    tot = sum(math.factorial(L - k) * v for (k, s), v in poly.items() if s == L - 2 * k and s >= 0 and k >= 0)
    return tot / math.perm(N, L)


def null_exact(byl, nt, pooled_all=False):
    if pooled_all:
        cnt_all = Counter(x for v in byl.values() for g in v for x in g)
    exp_clean = 0.0
    for L, v in byl.items():
        cnt = cnt_all if pooled_all else Counter(x for g in v for x in g)
        N = sum(cnt.values())
        exp_clean += len(v) * p_clean(L, list(cnt.values()), N)
    return 1 - exp_clean / nt


def null_mc(byl, nt, draws, seed):
    rng = random.Random(seed); pools = {L: [x for g in v for x in g] for L, v in byl.items()}; res = []
    for _ in range(draws):
        rep = 0
        for L, v in byl.items():
            p = pools[L][:]; rng.shuffle(p)
            rep += sum(has_repeat(p[i * L:(i + 1) * L]) for i in range(len(v)))
        res.append(rep / nt)
    m = sum(res) / draws
    return m, (sum((x - m) ** 2 for x in res) / (draws - 1)) ** .5


def main(dirp, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True); rows, diffrows, sens = [], [], []
    for rd, lang, target in CELLS:
        path = Path(dirp) / f"{rd}-n.txt"; name = f"{rd}-{lang}"
        wp = cell_words(path, lang, words_plan_only); wf = cell_words(path, lang, words_adopted)
        wa = cell_words(path, lang, words_adopted, fros=False)
        for no, page, loc, txt, L in lines_of(path):
            if L != lang or not loc.startswith("P"): continue
            a = words_plan_only(txt)
            b = words_adopted(txt) if PAGE_OK.fullmatch(page) else []
            if Counter(a) != Counter(b):
                diffrows.append([name, f"{path.name}:{no}", page, "; ".join(sorted((Counter(a) - Counter(b)).elements())),
                                 "; ".join(sorted((Counter(b) - Counter(a)).elements()))])
        for tag, ws in (("plan-only", wp), ("adopted+fRos", wf), ("adopted", wa)):
            byl, nt, rep = stat(ws); R = rep / nt
            nm = null_exact(byl, nt); nm_all = null_exact(byl, nt, True)
            mc20, sd20 = null_mc(byl, nt, 20, f"946:{name}:{tag}:20")
            mc1k, sd1k = null_mc(byl, nt, 1000, f"946:{name}:{tag}:1k")
            rows.append(dict(cell=name, parse=tag, words=len(ws), target_words=target, types4=nt, repeat_types=rep, R=R,
                             null_exact=nm, D=R - nm, null_pooled_all=nm_all, D_pooled_all=R - nm_all,
                             mc20_mean=mc20, mc1000_mean=mc1k, mc1000_sd_of_R=sd1k))
            print(name, tag, len(ws), target, nt, rep, round(R, 4), round(nm, 4), round(R - nm, 4), "mc20", round(mc20, 4),
                  "mc1k", round(mc1k, 4), "sd", round(sd1k, 4), "pooled-all D", round(R - nm_all, 4), flush=True)
    with open(out / "recount.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(out / "parse_diffs.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["cell", "file:line", "page", "only_in_plan_only", "only_in_adopted"]); w.writerows(diffrows)
    checks = []
    for r in rows:
        if r["parse"] != "adopted": continue
        t, R0, nm0, D0 = README[r["cell"]]
        ok_words = r["words"] == r["target_words"]
        ok_types = r["types4"] == t
        ok_R = round(r["R"], 3) == R0
        ok_null = abs(r["null_exact"] - nm0) < .0015 + 2 * r["mc1000_sd_of_R"] / 20 ** .5
        ok_D = round(r["D"], 2) == round(D0, 2) or abs(r["D"] - D0) < .005
        for k, mine, theirs, ok in (("words", r["words"], r["target_words"], ok_words), ("types4", r["types4"], t, ok_types),
                                    ("R", round(r["R"], 4), R0, ok_R), ("null_mean", round(r["null_exact"], 4), nm0, ok_null),
                                    ("D", round(r["D"], 4), D0, ok_D)):
            checks.append([r["cell"], k, mine, theirs, "pass" if ok else "FAIL", "" if ok else f"results/t936/README.md (result table row {r['cell']})"])
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["cell", "check", "recount", "t936_readme", "result", "failing_case"]); w.writerows(checks)
    print(*[c for c in checks if c[4] == "FAIL"], sep="\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
