"""T1515: recount of T214. Usage: t1515_recount.py DATA_DIR"""
import re
import sys
from collections import Counter
from itertools import combinations
from math import comb, exp, factorial
from pathlib import Path

LOCUS = re.compile(r"^<(f[^.>]+)\.([^,>]+),[^>]*>\s*(.*)$")
PAGE = re.compile(r"^<(f[^.>]+)>\s*<!(.*)>")


def load(path):
    lang, loci = {}, []
    for raw in Path(path).read_text(encoding="latin-1").splitlines():
        m = PAGE.match(raw)
        if m:
            found = re.search(r"\$L=(\w)", m[2])
            lang[m[1]] = found[1] if found else ""
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        t = re.sub(r"<!.*?>|<%>|<\$>", "", m[3])
        t = re.sub(r"<.*?>", " ", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"@\d+;", "?", t).replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", t) if w]
        if words:
            loci.append((m[1], m[2], words))
    return lang, loci


def runs(loci, word, least=1):
    out = []
    for page, n, w in loci:
        i = 0
        while i < len(w):
            j = i
            while j < len(w) and w[j] == w[i]:
                j += 1
            if (word is None or w[i] == word) and j - i >= least:
                out.append((page, n, w[i], w[i - 1] if i else None, w[j] if j < len(w) else None, j - i))
            i = j
    return out


def shares(a, b):
    any_ = bool({a[3], a[4]} & {b[3], b[4]} - {None})
    opposite = (a[3] is not None and a[3] == b[4]) or (a[4] is not None and a[4] == b[3])
    return any_, opposite


def leaf(page):
    m = re.match(r"f(\d+)", page)
    return int(m[1]) if m else None


def report(name, lang, loci):
    def out(key, value):
        print(f"{name}\t{key}\t{value}")

    chol = runs(loci, "chol")
    pairs = [(a, b) for a, b in combinations(chol, 2) if a[:2] != b[:2]]
    any_ = sum(shares(a, b)[0] for a, b in pairs)
    opp = sum(shares(a, b)[1] for a, b in pairs)
    out("runs", len(chol))
    out("pairs", len(pairs))
    out("share_any", f"{any_}\t{100 * any_ / len(pairs):.4f}")
    out("share_opposite", f"{opp}\t{100 * opp / len(pairs):.4f}")
    slots = [w for r in chol for w in r[3:5] if w is not None]
    out("run_slots", len(slots))
    for w, c in sorted(Counter(slots).items(), key=lambda x: (-x[1], x[0]))[:10]:
        out("neighbor", f"{w}\t{c}\t{100 * c / len(slots):.4f}")
    words = [w for _, _, ws in loci for w in ws]
    total = words.count("cthaiin")
    out("words", len(words))
    out("cthaiin_tokens", f"{total}\t{100 * total / len(words):.4f}")
    out("cthaiin_run_slots", f"{slots.count('cthaiin')}\t{100 * slots.count('cthaiin') / len(slots):.4f}")
    for label, keep in (("A", [x for x in loci if lang.get(x[0]) == "A"]), ("all", loci)):
        n = k = s = beside = 0
        for _, _, w in keep:
            for i, x in enumerate(w):
                n += 1
                near = [w[j] for j in (i - 1, i + 1) if 0 <= j < len(w)]
                if x == "chol":
                    s += len(near)
                if x == "cthaiin":
                    k += 1
                    beside += "chol" in near
        e = k * s / n
        p = 1 - sum(exp(-e) * e**i / factorial(i) for i in range(beside))
        out(f"{label}_words", n)
        out(f"{label}_cthaiin", k)
        out(f"{label}_beside", beside)
        out(f"{label}_slots", s)
        out(f"{label}_expected", f"{e:.4f}")
        out(f"{label}_p", f"{p:.5f}")
    abab = [(pg, n, w[i], w[i + 1]) for pg, n, w in loci for i in range(len(w) - 3)
            if w[i] == w[i + 2] and w[i + 1] == w[i + 3] and w[i] != w[i + 1]]
    out("abab_sites", len(abab))
    for a in abab:
        out("abab", f"{a[0]}.{a[1]}\t{a[2]} {a[3]}")
    triples = runs(loci, None, 3)
    by_word = Counter(t[2] for t in triples)
    out("triple_sites", len(triples))
    out("triple_words", len(by_word))
    out("triple_repeated", ", ".join(f"{w} {c}" for w, c in sorted(by_word.items()) if c > 1))
    same = [(a, b) for a, b in combinations(triples, 2) if a[2] == b[2]]
    out("triple_pairs", len(same))
    out("triple_pairs_sharing", sum(shares(a, b)[0] for a, b in same))
    for t in triples:
        out("triple", f"{t[0]}.{t[1]}\t{t[2]} x{t[5]}\t{t[3]}\t{t[4]}")
    a = sorted({leaf(x[0]) for x in abab} - {None})
    b = sorted({leaf(t[0]) for t in triples} - {None})
    n = len({leaf(x[0]) for x in loci} - {None})
    out("leaves_abab", a)
    out("leaves_triple", b)
    out("leaves_both", sorted(set(a) & set(b)))
    out("leaves_text", n)
    out("chance_both", f"{100 * (1 - comb(n - len(a), len(b)) / comb(n, len(b))):.4f}")


if __name__ == "__main__":
    for name, file in (("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")):
        report(name, *load(Path(sys.argv[1]) / "ivtff" / file))
