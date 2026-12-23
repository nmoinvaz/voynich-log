"""T1386 under the reviewed code's conventions, written without importing it.
Usage: t1386_reviewed.py IVTFF OUT"""
import csv, math, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1386_recount import BENCH, DIST, call, shares, statistics, targets

PAGE = r"<(f\d+[rv]\d?)"


def load(path, braces, loci=r"P\w?", page=PAGE, apostrophe=False, tilde=False):
    lang, pages = {}, {}
    for raw in open(path, encoding="utf-8"):
        head = re.match(page + r">\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(page + r"\.\d+,[@+*=~&]?" + loci + r">\s*(.*)", raw)  # paragraph text only by default
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        if apostrophe:
            t = t.replace("'", "")
        if tilde:
            t = t.replace("<~>", ".")
        if braces == "delete":
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        words = [tuple(BENCH.findall(w)) for w in t.replace(",", ".").split(".") if re.fullmatch("[a-z]+", w)]
        if words:
            pages.setdefault((lang.get(m[1]), m[1]), []).extend(words)
    return {l: [w for (k, _), w in pages.items() if k == l] for l in "AB"}


def measure(pages, draws, rng):
    cache = {}
    observed = shares(pages, cache)
    sh = []
    for _ in range(draws):
        permuted = []
        for p in pages:
            q = list(p)
            rng.shuffle(q)
            permuted.append(q)
        sh.append(shares(permuted, cache))
    full = statistics(observed, sh)
    jack = [statistics(observed, sh[:i] + sh[i + 1:]) for i in range(draws)]
    se = {}
    for k in full:
        v = [j[k] for j in jack]
        if all(map(math.isfinite, v)):
            mean = sum(v) / draws
            se[k] = math.sqrt((draws - 1) / draws * sum((x - mean) ** 2 for x in v))
        else:
            se[k] = math.nan
    return full, se, observed, len(pages), sum(map(len, pages))


def write_values(path, got):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["language", "statistic", "value", "se", "observed_share"])
        for l, (full, se, observed, npages, words) in got.items():
            w.writerow([l, "pages", npages, "", ""])
            w.writerow([l, "words", words, "", ""])
            for k, v in full.items():
                w.writerow([l, k, repr(v), repr(se[k]), repr(observed[k]) if k in DIST else ""])


def write_checks(path, got, target_draws, own_draws):
    scale = math.sqrt(1 + own_draws / target_draws)  # sqrt(SE_target^2 + SE_own^2) / SE_own
    failed = []
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T173", "recount", "tolerance", "deciding", "pass"])
        for name, l, k, target, half in targets():
            full, se = got[l][0], got[l][1]
            if math.isinf(target):
                value, tol = full["m1020"], 4 * math.sqrt(2) * se["m1020"]
                ok = value <= tol
                shown = f"{'inf' if math.isinf(full[k]) else repr(full[k])} (mean 10-20 {value!r})"
            else:
                value, tol = full[k], 4 * scale * se[k] + half
                ok = abs(value - target) <= tol
                shown = repr(value)
            w.writerow([name, target, shown, repr(tol), "yes", "yes" if ok else "no"])
            if not ok:
                failed.append(name)
        for l in "AB":
            ok = call(got[l][0])
            w.writerow([f"call: copy-like decay in {l}", True, ok, "", "yes" if l == "A" else "no",
                        "yes" if ok else "no"])
            if not ok:
                failed.append(f"call {l}")
    return failed


def matches(got):
    n = 0
    for _, l, k, target, half in targets():
        value = got[l][0][k]
        n += value == target if math.isinf(target) else abs(value - target) <= half + 1e-15
    return n


def unstated(path, out):
    """One change at a time away from the reviewed convention, all under its 5 draws of Random(2)."""
    def run(**kw):
        braces = kw.pop("braces", "keep")
        texts = load(path, braces, **kw)
        return {l: measure(texts[l], 5, random.Random(2)) for l in "AB"}
    base = run()
    rows = [
        ("loci", "paragraph text only", "all loci", {"loci": r"\w+"}),
        ("page names", "f<number><r or v> only", "every page name", {"page": r"<(f\w+)"}),
        ("apostrophe", "a word holding one is dropped", "apostrophe removed", {"apostrophe": True}),
        ("<~> mark", "removed without a word break", "breaks the word", {"tilde": True}),
        ("brace letters", "kept", "deleted", {"braces": "delete"}),
    ]
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed convention", "other reading", "words A", "words B",
                    "largest excess change A", "largest excess change B", "printed values matched of 69"])
        n = lambda g: matches(g)
        w.writerow(["reviewed convention", "", "", base["A"][4], base["B"][4], 0, 0, n(base)])
        for step, ours, other, kw in rows:
            got = run(**kw)
            change = [max(abs(got[l][0][d] - base[l][0][d]) for d in DIST) for l in "AB"]
            w.writerow([step, ours, other, got["A"][4], got["B"][4], f"{change[0]:.4f}", f"{change[1]:.4f}", n(got)])
        texts = load(path, "keep")
        for draws in (20,):
            got = {l: measure(texts[l], draws, random.Random(2)) for l in "AB"}
            change = [max(abs(got[l][0][d] - base[l][0][d]) for d in DIST) for l in "AB"]
            w.writerow(["shuffle draws (task row says 20)", "5 draws, Random(2) restarted for each text", "20 draws",
                        got["A"][4], got["B"][4], f"{change[0]:.4f}", f"{change[1]:.4f}", n(got)])


def main():
    path, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for braces, tag, suffix in (("keep", "braces_kept", ""), ("delete", "braces_deleted", "_braces_deleted")):
        texts = load(path, braces)
        rng = random.Random(1386)
        got = {l: measure(texts[l], 20, rng) for l in "AB"}
        write_values(os.path.join(out, f"values_{tag}.csv"), got)
        print(tag, "planned tolerance, failed:", write_checks(os.path.join(out, f"checks{suffix}.csv"), got, 20, 20))
        print(tag, "5-draw target tolerance, failed:",
              write_checks(os.path.join(out, f"checks{suffix}_target5.csv"), got, 5, 20))
        # the reviewed code's own draws: 5 shuffles, Random(2) restarted for each text
        repro = {l: measure(texts[l], 5, random.Random(2)) for l in "AB"}
        write_values(os.path.join(out, f"reproduction_{tag}.csv"), repro)
        print(tag, f"5-draw reproduction: {matches(repro)}/{len(list(targets()))} match to the printed digit")
    unstated(path, os.path.join(out, "unstated.csv"))


if __name__ == "__main__":
    main()
