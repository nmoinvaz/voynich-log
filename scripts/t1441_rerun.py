"""T1441: T063 with 1,000-shuffle means. Usage: t1441_rerun.py ZL3b-n.txt RESEARCH_REPO OUTDIR"""

import csv
import ctypes
import math
import random
import re
import sys
from collections import Counter
from ctypes import wintypes
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
_argv, sys.argv = sys.argv, sys.argv[:1] * 5  # vx's imports read sys.argv[1:5]
import vx  # noqa: E402

sys.argv = _argv

DRAWS = 2000
# (first shuffle seed, shuffles, permutation seed)
SETS = {"1": (0, 1000, 0), "2": (1000, 1000, 1000)}
CONTROL = (0, 5, 0)
CONTROL_TARGET = {
    "logged": {"A": (11, "-0.48", "0.135"), "B": (52, "-0.26", "0.060")},
    "current": {"A": (10, "-0.13", "0.726"), "B": (52, "-0.20", "0.157")},
}
TARGET_AT = {"A": "results/t063.md:3", "B": "results/t063.md:4"}
CURRENT_AT = {"A": "results/t1424/README.md:31", "B": "results/t1424/README.md:34"}
ZL_AT = "voynich_20261028/data/ZL3b-n.txt"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def lower_priority():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
        raise ctypes.WinError(ctypes.get_last_error())


def load(path, keep_braces):
    """Pages in file order: name -> (language, words, header line number)."""
    heads, pages = {}, {}
    with open(path, encoding="utf-8") as fh:
        for number, raw in enumerate(fh, 1):
            head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
            if head:
                heads[head[1]] = head[2], number
                continue
            locus = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
            if not locus:
                continue
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2]).replace("<->", ".")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", text)
            words = [w for w in text.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
            if words:
                lang, number = heads.get(locus[1], (None, 0))
                pages.setdefault(locus[1], (lang, [], number))[1].extend(words)
    return pages


def committed_pages():
    pages = {}
    for row in vx.lines():
        pages.setdefault(row["page"], (row["lang"], []))[1].extend(row["words"])
    return pages


def near(a, b):
    """Edit distance exactly 1."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


class Page:
    def __init__(self, name, words):
        self.name = name
        self.words = words
        types = set(words)
        self.near = {w: {v for v in types if near(w, v)} for w in types}
        self.ends = {w: (GLYPH.findall(w)[0], GLYPH.findall(w)[-1]) for w in types}

    def hits(self, words):
        return sum(not self.near[w].isdisjoint(words[max(0, i - 10):i]) for i, w in enumerate(words))

    def mi(self, words):
        pairs = [(self.ends[a][1], self.ends[b][0]) for a, b in zip(words, words[1:])]
        n = len(pairs)
        left = Counter(a for a, _ in pairs)
        right = Counter(b for _, b in pairs)
        return sum(c / n * math.log2(c * n / (left[a] * right[b]))
                   for (a, b), c in Counter(pairs).items())

    def measure(self, first_seed, shuffles):
        n = len(self.words)
        real, real_mi = self.hits(self.words), self.mi(self.words)
        counts, shuffled_mi = [], []
        for seed in range(first_seed, first_seed + shuffles):
            words = random.Random(seed).sample(self.words, n)
            counts.append(self.hits(words))
            shuffled_mi.append(self.mi(words))
        return {
            "page": self.name,
            "words": n,
            "hits": real,
            "shuffled_hits": sum(counts),
            "rel": Fraction(shuffles * real - sum(counts), shuffles * n),
            "rel_float": real / n - sum(c / n for c in counts) / shuffles,
            "mi": real_mi,
            "edge": real_mi - math.fsum(shuffled_mi) / shuffles,
        }


def centered_ranks(values):
    """Twice the ordinal rank less n - 1, ties in page order."""
    out = [0] * len(values)
    for k, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        out[i] = 2 * k - (len(values) - 1)
    return out


def spearman_test(rel, edge, seed):
    rx, ry = centered_ranks(rel), centered_ranks(edge)
    observed = sum(a * b for a, b in zip(rx, ry))
    rho = observed / sum(a * a for a in rx)
    rnd, hits = random.Random(seed), 0
    for _ in range(DRAWS):
        rnd.shuffle(ry)
        hits += abs(sum(a * b for a, b in zip(rx, ry))) >= abs(observed)
    return rho, (hits + 1) / (DRAWS + 1)


def call(result):
    if all(result[g]["rho"] > 0.3 and result[g]["p"] < 0.01 for g in "AB"):
        return "one process"
    if all(abs(result[g]["rho"]) < 0.1 for g in "AB"):
        return "independent"
    return "undecided"


def run(pages, setting):
    first_seed, shuffles, perm_seed = setting
    out = {}
    for group in "AB":
        chosen = [Page(name, v[1]) for name, v in pages.items()
                  if v[0] == group and len(v[1]) >= 150]
        rows = [p.measure(first_seed, shuffles) for p in chosen]
        rho, p = spearman_test([r["rel"] for r in rows], [r["edge"] for r in rows], perm_seed)
        out[group] = {"rows": rows, "pages": len(rows), "rho": rho, "p": p}
    return out


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    lower_priority()
    data, repo, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    vx.setup(repo, data.parent.parent)
    checks = []

    def check(name, at, target, value, ok, deciding=False):
        checks.append((name, at, target, value, "yes" if ok else "no", "yes" if deciding else "no"))

    same = data.read_bytes() == (repo / ZL_AT).read_bytes()
    check("reader: ZL3b-n.txt in dl and research copy", f"{ZL_AT}:1", "identical",
          "identical" if same else "different", same)
    pages = {"current": committed_pages(), "logged": load(data, False)}
    mine = load(data, True)
    differing = [n for n in sorted(set(mine) | set(pages["current"]))
                 if mine.get(n, (None, None))[:2] != pages["current"].get(n)]
    for name in differing:
        check(f"reader: T1424 loader vs vx.py, {name}", f"{ZL_AT}:{mine.get(name, (0, 0, 0))[2]}",
              "same words", "different", False)
    check("reader: pages where T1424 loader and vx.py differ", f"{ZL_AT}:1", "0",
          str(len(differing)), not differing)

    for reader in ("logged", "current"):
        got = run(pages[reader], CONTROL)
        for group, (count, rho, p) in CONTROL_TARGET[reader].items():
            at = TARGET_AT[group] if reader == "logged" else CURRENT_AT[group]
            g = got[group]
            for label, target, value in (("pages", str(count), str(g["pages"])),
                                         ("rho", rho, f"{g['rho']:.2f}"),
                                         ("p", p, f"{g['p']:.3f}")):
                check(f"control, 5 shuffles, {reader}: {group} {label}", at, target, value,
                      target == value)

    results = {(reader, s): run(pages[reader], setting)
               for reader in ("current", "logged") for s, setting in SETS.items()}

    passed = {}
    for reader in ("current", "logged"):
        judged = reader == "current"
        ok = []
        for group in "AB":
            one, two = results[reader, "1"][group]["rho"], results[reader, "2"][group]["rho"]
            ok.append(abs(one - two) <= 0.02)
            check(f"pass, {reader}: {group} rho of the seed sets within .02", TARGET_AT[group],
                  "<= 0.02", f"{abs(one - two):.4f} ({one:.4f}, {two:.4f})", ok[-1], judged)
        calls = [call(results[reader, s]) for s in SETS]
        passed[reader] = all(ok) and calls[0] == calls[1]
        check(f"pass, {reader}: seed sets give one call", "results/t063.md:1", "same",
              " / ".join(calls), calls[0] == calls[1], judged)

    lines = [f"run: {'passes' if passed['current'] else 'fails'}",
             f"call: {call(results['current', '1']) if passed['current'] else 'no call'}"]
    for (reader, s), got in results.items():
        for group in "AB":
            g = got[group]
            lines.append(f"{reader} set {s} {group}: pages {g['pages']}, rho {g['rho']:.4f}, "
                         f"p {g['p']:.4f}")
        lines.append(f"{reader} set {s} call by T063's rule: {call(got)}")
    for (reader, s), got in results.items():
        for group in "AB":
            rows = got[group]["rows"]
            moved = sum(a != b for a, b in zip(centered_ranks([r["rel"] for r in rows]),
                                               centered_ranks([r["rel_float"] for r in rows])))
            tied = len(rows) - len({r["rel"] for r in rows})
            lines.append(f"{reader} set {s} {group}: {tied} tied relative excesses, "
                         f"{moved} pages rank differently in floating point")

    write_csv(out / "checks.csv", ("check", "at", "target", "value", "pass", "deciding"), checks)
    write_csv(out / "pages.csv",
              ("reader", "set", "group", "page", "words", "hits", "shuffled_hits_of_1000",
               "rel_excess", "edge_mi", "edge_excess"),
              [(reader, s, group, r["page"], r["words"], r["hits"], r["shuffled_hits"],
                f"{float(r['rel']):.6f}", f"{r['mi']:.6f}", f"{r['edge']:.6f}")
               for (reader, s), got in results.items() for group in "AB"
               for r in got[group]["rows"]])
    text = "\n".join(lines) + "\n"
    (out / "run.txt").write_bytes(text.encode())
    print(text, end="")
    for c in checks:
        print(*c, sep=" | ")


if __name__ == "__main__":
    main()
