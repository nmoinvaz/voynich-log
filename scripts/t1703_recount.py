"""T1703: independent recount of T1693. Usage: t1703_recount.py DL TABLES OUT.json"""
import ctypes
import json
import math
import os
import random
import re
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from operator import add

if os.name == "nt":
    k32 = ctypes.windll.kernel32
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)

PAIRS = ("ch", "o", "tk")
TARGET_C = {"IT2a": 0.1418, "GC2a": 0.1299}
DRAWS = 10000
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
HEAD = re.compile(r"^<(f[^.>]+)>\s*(.*)$")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),(.)([A-Za-z0-9]+)>\s*(.*)$")


def read_loci(path):
    lang, loci = {}, []
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            line = raw.rstrip("\r\n")
            if not line.strip() or line.startswith("#"):
                continue
            m = LOCUS.match(line)
            if m:
                page, num, mark, kind, text = m.groups()
                loci.append((page, int(num), mark, kind, text))
                continue
            h = HEAD.match(line)
            if not h:
                raise ValueError("unread line: " + line[:60])
            var = re.search(r"\$L=(\w)", h.group(2))
            lang[h.group(1)] = var.group(1) if var else ""
    return lang, loci


def split_line(text):
    """Return [(word, separator before it)] as written."""
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", "\x01").replace("<~>", "\x02")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}'\s]", "", text)
    out, sep = [], ""
    for part in re.split("([.,\x01\x02])", text):
        if part in (".", ",", "\x01", "\x02"):
            sep += part
        elif part:
            out.append((part, sep))
            sep = ""
    return out


def render(word, table):
    return "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", word))


def load(path, table=None):
    lang, loci = read_loci(path)
    lines = []
    for index, (page, num, mark, kind, text) in enumerate(loci):
        if mark not in "@+" or not kind.startswith("P"):
            continue
        written = split_line(text)
        kept = []
        for pos, (word, _) in enumerate(written):
            if "?" in word or "!" in word:
                continue
            if table is not None:
                word = render(word, table)
                if "?" in word:
                    continue
            kept.append((pos, word))
        if len(kept) < 4:
            continue
        lines.append({"page": page, "num": num, "lang": lang.get(page, ""),
                      "seps": [s for _, s in written], "nwritten": len(written), "kept": kept,
                      "start": "<%>" in text, "end": "<$>" in text})
    return lines


def gap_loci(path):
    _, loci = read_loci(path)
    return {(page, num) for page, num, _, _, text in loci if "<->" in re.sub(r"<![^>]*>", "", text)}


def partners(word, pair):
    """(A form, B form) candidates that hold this word."""
    out = []
    if pair == "ch":
        if word.startswith("ch"):
            out.append((word, "sh" + word[2:]))
        elif word.startswith("sh"):
            out.append(("ch" + word[2:], word))
    elif pair == "o":
        if word.startswith("o"):
            out.append((word, "q" + word))
        elif word.startswith("qo"):
            out.append((word[1:], word))
    else:
        for i, g in enumerate(word):
            if g == "t":
                out.append((word, word[:i] + "k" + word[i + 1:]))
            elif g == "k":
                out.append((word[:i] + "t" + word[i + 1:], word))
    return sorted(set(out))


def twin_lists(lines):
    mid = Counter()
    for ln in lines:
        mid.update(w for _, w in ln["kept"][1:-1])
    twins = {}
    for pair in PAIRS:
        found = set()
        for w in mid:
            for a, b in partners(w, pair):
                if mid[a] >= 30 and mid[b] >= 30:
                    found.add((a, b))
        twins[pair] = sorted(found, key=lambda t: (-(mid[t[0]] + mid[t[1]]), t))
    return twins, mid


class Tokens:
    """Twin tokens, laid out so that each stratum is a contiguous run of ids."""

    def __init__(self, lines, twins):
        rank = {pair: {t: i for i, t in enumerate(twins[pair])} for pair in PAIRS}
        cache, self.double = {}, Counter()
        found = defaultdict(list)
        for li, ln in enumerate(lines):
            n = len(ln["kept"])
            for i, (_, word) in enumerate(ln["kept"]):
                third = min(2, 3 * i // (n - 1))
                for pair in PAIRS:
                    key = (pair, word)
                    if key not in cache:
                        hits = sorted(rank[pair][t] for t in partners(word, pair) if t in rank[pair])
                        cache[key] = (hits[0], len(hits)) if hits else None
                    if cache[key] is None:
                        continue
                    twin, nhit = cache[key]
                    if nhit > 1:
                        self.double[pair] += 1
                    form = 1 if word == twins[pair][twin][0] else 0
                    found[(pair, twin, ln["page"], third)].append((li, i, form))
        self.at, self.form, self.stratum, self.ranges = {}, [], [], []
        for s, key in enumerate(sorted(found)):
            lo = len(self.form)
            for li, i, form in found[key]:
                self.at[(key[0], li, i)] = (len(self.form), key[1])
                self.form.append(form)
                self.stratum.append(s)
            self.ranges.append((lo, len(self.form)))


def neighbors(lines, gaps, dist):
    """Word pairs ((line, kept index), (line, kept index)) at a written distance on one line."""
    out = []
    for li, ln in enumerate(lines):
        if (ln["page"], ln["num"]) in gaps:
            continue
        where = {pos: i for i, (pos, _) in enumerate(ln["kept"])}
        for i, (pos, _) in enumerate(ln["kept"]):
            j = where.get(pos + dist)
            if j is None:
                continue
            if all(ln["seps"][k] and set(ln["seps"][k]) <= {".", ","}
                   for k in range(pos + 1, pos + dist + 1)):
                out.append(((li, i), (li, j)))
    return out


def breaks(lines, gaps):
    out = []
    at = {(ln["page"], ln["num"]): li for li, ln in enumerate(lines)}
    for li, ln in enumerate(lines):
        nxt = at.get((ln["page"], ln["num"] + 1))
        if nxt is None:
            continue
        other = lines[nxt]
        if ln["end"] or other["start"]:
            continue
        if (ln["page"], ln["num"]) in gaps or (other["page"], other["num"]) in gaps:
            continue
        if ln["kept"][-1][0] != ln["nwritten"] - 1 or other["kept"][0][0] != 0:
            continue
        out.append(((li, len(ln["kept"]) - 1), (nxt, 0)))
    return out


def units_of(tokens, pairs_of_words, lines, pair_names=PAIRS, lang=None, midline=False):
    out = []
    for a, b in pairs_of_words:
        if lang and lines[a[0]]["lang"] != lang:
            continue
        if midline and not all(0 < i < len(lines[li]["kept"]) - 1 for li, i in (a, b)):
            continue
        for pair in pair_names:
            x = tokens.at.get((pair, a[0], a[1]))
            y = tokens.at.get((pair, b[0], b[1]))
            if x and y and x[1] != y[1]:
                out.append((pair, x[0], y[0]))
    return out


def laws(tokens, units, form):
    """Per second-word stratum: (N, K, m_a, m_b), and the observed agreements."""
    ma, mb, obs = Counter(), Counter(), 0
    for _, first, second in units:
        s = tokens.stratum[second]
        (ma if form[first] else mb)[s] += 1
        obs += form[first] == form[second]
    out = []
    for s in sorted(set(ma) | set(mb)):
        lo, hi = tokens.ranges[s]
        out.append((hi - lo, sum(form[lo:hi]), ma[s], mb[s]))
    return out, obs


def law_values(N, K, ma, mb):
    weight = Counter()
    for x in range(max(0, ma - (N - K)), min(ma, K) + 1):
        wx = math.comb(K, x) * math.comb(N - K, ma - x)
        rest_a, rest_b = K - x, N - K - (ma - x)
        for z in range(max(0, mb - rest_b), min(mb, rest_a) + 1):
            weight[x + mb - z] += wx * math.comb(rest_a, z) * math.comb(rest_b, mb - z)
    assert sum(weight.values()) == math.comb(N, ma) * math.comb(N - ma, mb)
    return sorted(weight.items())


def moments(strata, exact=False):
    mean = var = Fraction(0) if exact else 0.0
    for N, K, ma, mb in strata:
        p = Fraction(K, N) if exact else K / N
        mean += mb + p * (ma - mb)
        if N > 1:
            spread = (ma + mb) * N - (ma - mb) ** 2
            var += p * (1 - p) * (Fraction(spread, N - 1) if exact else spread / (N - 1))
    return mean, var


def exact_tail(strata, obs):
    base, dp, total = 0, [1], 1
    for s in strata:
        values = law_values(*s)
        low = values[0][0]
        base += low
        if len(values) == 1:
            continue
        new = [0] * (len(dp) + values[-1][0] - low)
        for v, w in values:
            off = v - low
            new[off:off + len(dp)] = [n + x * w for n, x in zip(new[off:off + len(dp)], dp)]
        g = math.gcd(*(w for _, w in values))
        if g > 1:
            new = [n // g for n in new]
        total *= sum(w for _, w in values) // g
        dp = new
    assert sum(dp) == total
    return Fraction(sum(dp[max(0, obs - base):]), total)


def drawn(strata, obs, seed, draws=DRAWS):
    rng = random.Random(seed)
    base, totals = 0, [0] * draws
    for s in strata:
        values = law_values(*s)
        if len(values) == 1:
            base += values[0][0]
            continue
        cum = list(accumulate(w for _, w in values))
        shift = cum[-1].bit_length() - 53
        if shift > 0:
            cum = [c >> shift for c in cum]
        totals = list(map(add, totals, rng.choices([v for v, _ in values], cum_weights=cum, k=draws)))
    totals = [t + base for t in totals]
    mean = sum(totals) / draws
    sd = math.sqrt(sum((t - mean) ** 2 for t in totals) / draws)
    hits = sum(t >= obs for t in totals)
    return {"hits": hits, "p": (1 + hits) / (draws + 1), "mean": mean, "sd": sd}


def cell(tokens, units, exact=True, draws=True):
    strata, obs = laws(tokens, units, tokens.form)
    n = len(units)
    mean, var = moments(strata, exact=True)
    out = {"units": n, "observed": obs, "expected_exact": float(mean), "sd_exact": math.sqrt(var),
           "excess_points_exact": 100 * float(obs - mean) / n if n else 0.0}
    if exact:
        p = exact_tail(strata, obs)
        out["p_exact"] = float(p)
    if draws:
        d = drawn(strata, obs, 1693)
        out.update({"expected_drawn": d["mean"], "sd_drawn": d["sd"], "p_drawn": d["p"],
                    "hits": d["hits"],
                    "excess_points_drawn": 100 * (obs - d["mean"]) / n if n else 0.0})
    return out


def redeal(tokens, rng):
    form = [0] * len(tokens.form)
    for lo, hi in tokens.ranges:
        k = sum(tokens.form[lo:hi])
        for i in rng.sample(range(lo, hi), k):
            form[i] = 1
    return form


def make_copy(tokens, units, seed):
    rng = random.Random(seed)
    form = redeal(tokens, rng)
    return form, [rng.random() for _ in units]


def plant(units, form, draws, c):
    form = form[:]
    for (_, first, second), u in zip(units, draws):
        if u < c:
            form[second] = form[first]
    return form


def share(tokens, units, form):
    strata, obs = laws(tokens, units, form)
    mean, _ = moments(strata)
    return (obs - mean) / len(units)


def z_copies(tokens, units, tag, c, n=1000):
    p01 = p05 = 0
    for k in range(n):
        form, draws = make_copy(tokens, units, "%s:%d" % (tag, k))
        strata, obs = laws(tokens, units, plant(units, form, draws, c))
        mean, var = moments(strata)
        z = (obs - 0.5 - mean) / math.sqrt(var)
        p01 += z > 2.3263
        p05 += z > 1.6449
    return [p01, p05]


def control(tokens, units, tag, c, n=20):
    rows = []
    for k in range(n):
        form, draws = make_copy(tokens, units, "%s:%d" % (tag, k))
        strata, obs = laws(tokens, units, plant(units, form, draws, c))
        rows.append(drawn(strata, obs, "%s:perm:%d" % (tag, k))["p"])
    return {"p": rows, "below_01": sum(Fraction(round(p * 10001), 10001) < Fraction(1, 100) for p in rows),
            "below_05": sum(Fraction(round(p * 10001), 10001) < Fraction(1, 20) for p in rows)}


def forecast(tokens, units, name):
    cal = [make_copy(tokens, units, "1703:%s:cal:%d" % (name, k)) for k in range(200)]
    lo, hi = 0.0, 1.0
    for _ in range(20):
        c = (lo + hi) / 2
        mean = sum(share(tokens, units, plant(units, f, d, c)) for f, d in cal) / len(cal)
        lo, hi = (lo, c) if mean >= 0.03 else (c, hi)
    c = (lo + hi) / 2
    shares = [share(tokens, units, plant(units, f, d, c)) for f, d in cal]
    mean = sum(shares) / len(shares)
    sd = math.sqrt(sum((s - mean) ** 2 for s in shares) / len(shares))
    return {"c": c, "share_sd": sd, "c_se": sd / math.sqrt(len(cal)) / (0.03 / c),
            "planted_p01_p05": z_copies(tokens, units, "1703:%s:fc" % name, c),
            "planted_at_logged_c": z_copies(tokens, units, "1703:%s:fc" % name, TARGET_C[name]),
            "null_p01_p05": z_copies(tokens, units, "1703:%s:null" % name, 0.0)}


def seed_chance(p, bar=0.05, n=DRAWS):
    top = int(bar * (n + 1) - 1)
    logs = [math.lgamma(n + 1) - math.lgamma(x + 1) - math.lgamma(n - x + 1)
            + x * math.log(p) + (n - x) * math.log1p(-p) for x in range(top + 1)]
    return math.fsum(math.exp(v) for v in logs)


def run_file(name, lines, gaps):
    twins, mid = twin_lists(lines)
    tokens = Tokens(lines, twins)
    adjacent = neighbors(lines, gaps, 1)
    units = units_of(tokens, adjacent, lines)
    seconds = {b for _, _, b in units}
    firsts = {a for _, a, _ in units}
    out = {"lines": len(lines), "words": sum(len(ln["kept"]) for ln in lines),
           "twins": {p: len(twins[p]) for p in PAIRS},
           "twin_list": {p: [list(t) for t in twins[p]] for p in PAIRS},
           "double_twin_tokens": dict(tokens.double), "tokens": len(tokens.form),
           "strata": len(tokens.ranges), "tokens_both_first_and_second": len(firsts & seconds)}
    main = cell(tokens, units)
    main["seed_chance_p_le_05"] = seed_chance(main["p_exact"])
    main["p_drawn_se"] = math.sqrt(main["p_drawn"] * (1 - main["p_drawn"]) / 10001)
    main["band95_points"] = 100 * 1.96 * main["sd_drawn"] / len(units)
    out["main"] = main
    out["midline"] = cell(tokens, units_of(tokens, adjacent, lines, midline=True))
    spans = {"1": adjacent, "2": neighbors(lines, gaps, 2), "3": neighbors(lines, gaps, 3),
             "break": breaks(lines, gaps)}
    cells = {}
    for dist, found in spans.items():
        for lang in (None, "A", "B"):
            for label, names in (("pooled", PAIRS), ("ch", ("ch",)), ("o", ("o",)), ("tk", ("tk",))):
                got = units_of(tokens, found, lines, names, lang)
                cells["%s/%s/%s" % (dist, lang or "all", label)] = cell(tokens, got)
    out["cells"] = cells
    fc = forecast(tokens, units, name)
    out["forecast"] = fc
    out["control_planted"] = control(tokens, units, "1703:%s:planted" % name, fc["c"])
    out["control_unplanted"] = control(tokens, units, "1703:%s:unplanted" % name, 0.0)
    return out


def main():
    dl, tables, out_path = sys.argv[1:4]
    with open(tables, encoding="utf-8") as fh:
        table = json.load(fh)["GC"]
    ivtff = os.path.join(dl, "ivtff")
    it = load(os.path.join(ivtff, "IT2a-n.txt"))
    gc = load(os.path.join(ivtff, "GC2a-n.txt"), table)
    gaps = gap_loci(os.path.join(ivtff, "ZL3b-n.txt")) | gap_loci(os.path.join(ivtff, "IT2a-n.txt"))
    result = {"IT2a": run_file("IT2a", it, set()), "GC2a": run_file("GC2a", gc, gaps)}
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for name, r in result.items():
        m = r["main"]
        print(name, r["twins"], m["units"], m["observed"], round(m["expected_drawn"], 2),
              round(m["excess_points_drawn"], 3), m["p_drawn"], round(m["p_exact"], 5),
              r["forecast"]["planted_p01_p05"], round(r["forecast"]["c"], 4),
              r["control_planted"]["below_01"], r["control_unplanted"]["below_01"])


if __name__ == "__main__":
    main()
