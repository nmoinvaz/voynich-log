"""T1767: does the junction between words rise with how often a stem takes different beginnings? Plan: results/t1767/plan.md.
Usage: t1767.py gate|control|score OUTDIR"""
import collections, html, json, math, operator, random, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAIN = Path.home() / "Source/voynich-log"
BIB, DL = MAIN / "dl/bible", MAIN / "dl"
ARGV, sys.argv = sys.argv, [sys.argv[0], str(HERE.parent), str(BIB), str(HERE.parent / "unused"), str(DL)]
sys.path.insert(0, str(HERE))
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t392_cv_language import SKIP, alphabetic, norm  # noqa: E402

SEED, MINW, PAIRS, TOKENS, SHUF, PERMS, SIMS = 1767, 40000, 110000, 120000, 20, 10000, 1000
SEEN = ("Coptic-NT", "Latin")
VOY = {"ZL3b": "ZL3b-n", "IT2a": "IT2a-n"}
SEG = r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>"""
RUN = re.compile(r"[^\W\d_]+")


def selection():
    out = []
    for p in sorted(BIB.glob("*.xml")):
        if p.stem in SKIP: continue
        ws = [x for x in (norm(w) for w in bible_u(BIB, p.stem)) if x]
        if len(ws) >= MINW and alphabetic(ws): out.append((p.stem, len(ws)))
    return out


def counted(sel):
    return [s for s, _ in sel if s not in SEEN and not s.endswith("-tok")]


def verses(name):
    return [html.unescape(v) for v in re.findall(SEG, (BIB / f"{name}.xml").read_text(encoding="utf-8"), flags=re.S)]


def is_stop(c):
    return c == "." or "FULL STOP" in unicodedata.name(c, "")


def clean(text):
    return "".join(c for c in unicodedata.normalize("NFD", text.lower())
                   if not (unicodedata.category(c)[0] == "M" or unicodedata.category(c) == "Cf"))


def sentences(name, reading="marks"):
    """Sentences as lists of words, each a tuple of letters. reading "t402" tokenizes as bible_u does (marks split words)."""
    vs = verses(name)
    stops = {c for c in set("".join(vs)) if is_stop(c)}
    parts = vs if not stops else re.split("[" + re.escape("".join(sorted(stops))) + "]", " ".join(vs))
    out = []
    for s in parts:
        s = clean(s) if reading == "marks" else s.lower()
        ws = [w for w in (norm(x) for x in RUN.findall(s)) if w]
        if ws: out.append(ws)
    return out


def voynich(key, lang=None):
    L = lines(DL / f"ivtff/{VOY[key]}.txt")
    return [[tuple(w) for w in l[2]] for l in L if lang in (None, l[0])]


def first_pairs(sents):
    out = []
    for s in sents:
        out += zip(s, s[1:])
        if len(out) >= PAIRS: break
    return out[:PAIRS]


def tokens(sents):
    return [w for s in sents for w in s][:TOKENS]


def mi(a, b):
    n = len(a); ca, cb, cab = collections.Counter(a), collections.Counter(b), collections.Counter(zip(a, b))
    return sum(c / n * math.log2(c * n / (ca[x] * cb[y])) for (x, y), c in cab.items())


def junction(pairs):
    a = [x[-1] for x, _ in pairs]; b = [y[0] for _, y in pairs]; real = mi(a, b); rnd = random.Random(SEED); total = 0.
    for _ in range(SHUF):
        rnd.shuffle(b); total += mi(a, b)
    return real - total / SHUF


def share(toks, cut):
    """Share of types (2+ tokens, 4+ letters) that are still a type with 1 or 2 letters cut off (3+ left)."""
    c = collections.Counter(toks); el = [w for w, n in c.items() if n >= 2 and len(w) >= 4]
    return sum(any(len(w) - k >= 3 and cut(w, k) in c for k in (1, 2)) for w in el) / len(el), len(el)


def start_share(toks):
    return share(toks, lambda w, k: w[k:])


def end_share(toks):
    return share(toks, lambda w, k: w[:-k])


def measure(sents):
    pairs, toks = first_pairs(sents), tokens(sents)
    top = {w for w, _ in collections.Counter(toks).most_common(30)}
    rare = [(x, y) for x, y in pairs if x not in top and y not in top]
    f, el = start_share(toks)
    return dict(J=junction(pairs), J30=junction(rare), F=f, E=end_share(toks)[0], pairs=len(pairs), pairs30=len(rare),
                tokens=len(toks), eligible=el)


def ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__); out = [0.] * len(v); i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]: j += 1
        for k in order[i:j + 1]: out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def centred(v):
    r = ranks(v); m = sum(r) / len(r); d = [x - m for x in r]; s = math.sqrt(sum(x * x for x in d))
    return [x / s for x in d]


def dot(a, b):
    return sum(map(operator.mul, a, b))


def perm_test(x, y):
    a, b = centred(x), centred(y); obs = dot(a, b); rnd = random.Random(SEED); hit = 0
    for _ in range(PERMS):
        rnd.shuffle(b); hit += dot(a, b) >= obs - 1e-12
    return obs, (1 + hit) / (PERMS + 1)


def null_dist(n):
    a = centred(list(range(n))); b = list(a); rnd = random.Random(SEED); out = []
    for _ in range(PERMS):
        rnd.shuffle(b); out.append(dot(a, b))
    return sorted(out)


def sim_pass(n, spearman, null):
    """Number of simulated sets with p < .01 at the planted rank correlation."""
    import bisect
    r = 2 * math.sin(math.pi * spearman / 6); rnd = random.Random(SEED); hit = 0
    for _ in range(SIMS):
        x = [rnd.gauss(0, 1) for _ in range(n)]
        y = [r * v + math.sqrt(1 - r * r) * rnd.gauss(0, 1) for v in x]
        obs = dot(centred(x), centred(y))
        hit += (1 + len(null) - bisect.bisect_left(null, obs - 1e-12)) / (PERMS + 1) < .01
    return hit


def gate(out):
    sel = selection(); names = counted(sel); n = len(names); null = null_dist(n)
    power, false = sim_pass(n, .5, null), sim_pass(n, 0., null)
    md = ["## T1767 gate: counted languages and power forecast\n", f"Selected: {len(sel)}. Counted: {n}.\n",
          "| Check | Value | Bar | Result |", "|---|---:|---:|---|",
          f"| Simulated sets with p < .01 at rank correlation .5 | {power} of {SIMS} | at least 970 | {'pass' if power >= 970 else 'FAIL'} |",
          f"| Simulated sets with p < .01 at rank correlation 0 | {false} of {SIMS} | at most 20 | {'pass' if false <= 20 else 'FAIL'} |"]
    if power < 970:
        c = next(k / 100 for k in range(51, 100) if sim_pass(n, k / 100, null) >= 970)
        md.append(f"\nRank correlation reaching 970 of 1,000: {c:.2f}.")
    ok = power >= 970 and false <= 20
    md += [f"\nGate: {'pass' if ok else 'control-failed'}.\n", "| Language | T402 words | Counted |", "|---|---:|---|"]
    md += [f"| {s} | {w} | {'yes' if s in names else 'no'} |" for s, w in sel]
    write(out / "gate.md", md)
    return ok


def control(out):
    lat = sentences("Latin"); rnd = random.Random(SEED)
    flat = [w for s in lat for w in s]; rnd.shuffle(flat); it = iter(flat)
    shuf = [[next(it) for _ in s] for s in lat]
    n1 = junction(first_pairs(shuf))
    planted = []
    for s in shuf:
        s = list(s)
        for i in range(1, len(s)):
            if rnd.random() < .1: s[i] = (s[i - 1][-1],) + s[i][1:]
        planted.append(s)
    p1 = junction(first_pairs(planted))
    plain = tokens(lat)
    pre = [(rnd.choice("kwy"),) + w if rnd.random() < .3 else w for w in plain]
    f0, f1 = start_share(plain)[0], start_share(pre)[0]
    rows = [("N1: J of word-shuffled Latin", f"{n1:+.4f}", "within .005 of 0", abs(n1) <= .005),
            ("P1: J with a planted junction in 10% of pairs", f"{p1:+.4f}", "at least .03", p1 >= .03),
            ("P2: rise in F with a prefix on 30% of tokens", f"{f1 - f0:+.4f} ({f0:.4f} to {f1:.4f})", "at least .05", f1 - f0 >= .05)]
    ok = all(r[3] for r in rows)
    md = ["## T1767 instrument controls (Latin, not counted)\n", "| Control | Value | Bar | Result |", "|---|---:|---|---|"]
    md += [f"| {a} | {b} | {c} | {'pass' if d else 'FAIL'} |" for a, b, c, d in rows]
    md.append(f"\nControls: {'pass' if ok else 'control-failed'}.")
    write(out / "control.md", md)
    return ok


def score(out):
    sel = selection(); names = counted(sel)
    res = {}
    for s, _ in sel:
        res[s] = measure(sentences(s))
        old = sentences(s, "t402")
        res[s]["J_t402"], res[s]["F_t402"] = junction(first_pairs(old)), start_share(tokens(old))[0]
        print(s, file=sys.stderr, flush=True)
    voy = {f"{k}{' ' + lg if lg else ''}": measure(voynich(k, lg)) for k in VOY for lg in (None, "A", "B")}
    col = lambda key, ns: [res[s][key] for s in ns]
    tests = {}
    for label, x, y, ns in (("main", "F", "J", names), ("without the 30 commonest words", "F", "J30", names),
                            ("end share", "E", "J", names), ("T402 tokenizer", "F_t402", "J_t402", names),
                            ("Vietnamese-tok added", "F", "J", [s for s, _ in sel if s not in SEEN])):
        rho, p = perm_test(col(x, ns), col(y, ns)); tests[label] = dict(n=len(ns), rho=rho, p=p)
    p = tests["main"]["p"]
    verdict = "supported" if p < .01 else "refuted" if p > .05 else "mixed"
    md = ["## T1767 score\n", "| Test | Deciding | Languages | Spearman rho | p (one-sided) |", "|---|---|---:|---:|---:|"]
    md += [f"| {k} | {'yes' if k == 'main' else 'no'} | {t['n']} | {t['rho']:+.3f} | {t['p']:.4f} |" for k, t in tests.items()]
    md += [f"\nVerdict under the plan's rule: **{verdict}**.\n", "### Voynich among the counted languages\n",
           "| Text | J | J without top 30 | F | End share | Counted languages with higher J | with higher F |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {k} | {v['J']:+.4f} | {v['J30']:+.4f} | {v['F']:.4f} | {v['E']:.4f} | {sum(res[s]['J'] > v['J'] for s in names)} "
           f"| {sum(res[s]['F'] > v['F'] for s in names)} |" for k, v in voy.items()]
    for k in VOY:
        higher = sorted((s for s in res if res[s]["J"] > voy[k]["J"]), key=lambda s: -res[s]["J"])
        md.append(f"\nLanguages with J above {k}'s ({voy[k]['J']:+.4f}): " +
                  (", ".join(f"{s} {res[s]['J']:+.4f}{'' if s in names else ' (not counted)'}" for s in higher) or "none") + ".")
    md += ["\n### Every language, by J\n", "| Language | Counted | J | J without top 30 | F | End share | Pairs | Tokens | J (T402 tokenizer) |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {s} | {'yes' if s in names else 'no'} | {v['J']:+.4f} | {v['J30']:+.4f} | {v['F']:.4f} | {v['E']:.4f} | {v['pairs']} "
           f"| {v['tokens']} | {v['J_t402']:+.4f} |" for s, v in sorted(res.items(), key=lambda x: -x[1]["J"])]
    write(out / "score.md", md)
    (out / "score.json").write_text(json.dumps(dict(counted=names, languages=res, voynich=voy, tests=tests, verdict=verdict),
                                              indent=1, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def write(path, md):
    path.parent.mkdir(parents=True, exist_ok=True); path.write_text("\n".join(md) + "\n", encoding="utf-8"); print("\n".join(md))


if __name__ == "__main__":
    sys.exit(0 if {"gate": gate, "control": control, "score": score}[ARGV[1]](Path(ARGV[2])) else 3)
