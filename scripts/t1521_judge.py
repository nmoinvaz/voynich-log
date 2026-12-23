import argparse
import csv
import html
import math
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1521_recount as blind  # noqa: E402

DRAWS = 200
RULES = {
    "page_names": True,     # pages are f<n>r/v[n] only, so fRos is left out
    "plain_words": True,    # words that are not letters only are dropped
    "para_start": True,     # a paragraph starts at <%>, an @ locus or a new page
    "long_paras": True,     # short paragraphs are dropped before first/last is taken
    "three_pairs": True,    # a turn needs three valid null pairs
    "latin_cap": True,      # Latin stops after the book that reaches 400 pages
}


def voynich(path, rules, drop_braces):
    name = r"f\d+[rv]\d?" if rules["page_names"] else r"f\w+"
    pages, by_name, current, last = [], {}, None, None
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            head = re.match(rf"<({name})>\s*<!(.*)>", line)
            if head:
                page = {"meta": dict(re.findall(r"\$(\w)=(\w+)", head.group(2))), "paras": []}
                by_name[head.group(1)] = page
                pages.append(page)
                continue
            locus = re.match(rf"<({name})\.\w+,([@+*=~&]?)P\w?>\s*(.*)", line)
            if not locus:
                continue
            key, mark, text = locus.groups()
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
            start = "<%>" in text or mark == "@"
            end = "<$>" in text
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\{([^}]*)\}", "" if drop_braces else r"\1", text).replace(",", ".")
            words = [w for w in text.split(".")
                     if (re.fullmatch(r"[a-z]+", w) if rules["plain_words"] else w and "?" not in w)]
            if not words:
                continue
            if current is None or key != last or (rules["para_start"] and start):
                current = []
                by_name[key]["paras"].append(current)
            current.extend(words)
            last = key
            if end and not rules["para_start"]:
                current = None
    return pages


def latin(path, rules):
    if not rules["latin_cap"]:
        return blind.latin(path)
    books = {}
    raw = Path(path).read_text(encoding="utf-8")
    pattern = r"""<seg id=['"]b\.(\w+)\.\d+\.\d+['"][^>]*>(.*?)</seg>"""
    for book, seg in re.findall(pattern, raw, flags=re.S):
        books.setdefault(book, []).extend(re.findall(r"[a-z]+", html.unescape(seg).lower()))
    pages = []
    for book, words in books.items():
        pages += blind.chunk_pages(words, book)
        if len(pages) >= 400:
            break
    return pages


def timm(path):
    words = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            if not line.startswith("#"):
                words += ["".join(re.findall(r"[a-z]", w)) for w in line.split()]
    return blind.chunk_pages(words, "one")


def measure(pages, keep, rules, seed):
    paras = {}
    for i, page in enumerate(pages):
        if not keep(page):
            continue
        kept = [p for p in page["paras"] if len(p) >= 20] if rules["long_paras"] else page["paras"]
        if kept:
            paras[i] = kept
    last = {i: p[-1] for i, p in paras.items() if len(p[-1]) >= 20}
    first = {i: p[0] for i, p in paras.items() if len(p[0]) >= 20}
    pool_x, pool_y = {}, {}
    for i in last:
        pool_x.setdefault(pages[i]["stratum"], []).append(i)
    for i in first:
        pool_y.setdefault(pages[i]["stratum"], []).append(i)
    need = 3 if rules["three_pairs"] else 1
    turns = []
    for i in last:
        if i + 1 not in first:
            continue
        xs, ys = pool_x[pages[i]["stratum"]], pool_y[pages[i + 1]["stratum"]]
        if sum(abs(x - y) > 1 for x in xs for y in ys) >= need:
            turns.append((i, xs, ys))
    observed = statistics.fmean(blind.jsd(last[i], first[i + 1]) for i, _, _ in turns)
    rng = random.Random(seed)
    cache = {}
    means = []
    for _ in range(DRAWS):
        values = []
        for _, xs, ys in turns:
            while True:
                x, y = rng.choice(xs), rng.choice(ys)
                if abs(x - y) > 1:
                    break
            if (x, y) not in cache:
                cache[x, y] = blind.jsd(last[x], first[y])
            values.append(cache[x, y])
        means.append(statistics.fmean(values))
    hits = sum(m <= observed for m in means)
    return (len(turns), observed, statistics.fmean(means), statistics.stdev(means),
            (1 + hits) / (DRAWS + 1))


def run(args, rules, drop_braces=False):
    vpages = voynich(args.ivtff, rules, drop_braces)
    for page in vpages:
        page["stratum"] = (page["meta"].get("I"), page["meta"].get("H"))
    texts = [
        ("latin", latin(args.latin, rules), lambda p: True),
        ("timm", timm(args.timm), lambda p: True),
        ("voynich_a", vpages, lambda p: p["meta"].get("L") == "A"),
        ("voynich_b", vpages, lambda p: p["meta"].get("L") == "B"),
    ]
    return {name: measure(pages, keep, rules, args.seed) for name, pages, keep in texts}


TARGET = {  # turns, observed, null mean, p
    "latin": (481, "0.777", "0.859", "0.005"),
    "timm": (53, "0.728", "0.862", "0.005"),
    "voynich_a": (100, "0.824", "0.853", "0.005"),
    "voynich_b": (68, "0.805", "0.820", "0.055"),
}


def p_tolerance(target, own):
    floor = 1 / (DRAWS + 1)
    hits = [round(p * (DRAWS + 1)) - 1 for p in (target, own)]
    if any(h <= 0 or h >= DRAWS for h in hits):
        pbar = (sum(hits) + 1) / (2 * DRAWS + 2)
        se = [math.sqrt(pbar * (1 - pbar) / DRAWS)] * 2
    else:
        se = [math.sqrt(p * (1 - p) / DRAWS) for p in (target, own)]
    return 4 * math.hypot(*se) + 0.0005


def checks(results, out):
    rows = []
    for source in ("report", "F204"):
        for name, (turns, observed, mean, p) in TARGET.items():
            own = results[name]
            if source == "report":
                rows.append((f"{source} {name} turns", turns, own[0], "exact", own[0] == turns))
            rows.append((f"{source} {name} observed", observed, f"{own[1]:.6f}", "3 decimals",
                         f"{own[1]:.3f}" == observed))
            tol = 4 * math.sqrt(2) * own[3] / math.sqrt(DRAWS) + 0.0005
            rows.append((f"{source} {name} null mean", mean, f"{own[2]:.6f}", f"{tol:.6f}",
                         abs(own[2] - float(mean)) <= tol))
            tol = p_tolerance(float(p), own[4])
            rows.append((f"{source} {name} p", p, f"{own[4]:.6f}", f"{tol:.6f}",
                         abs(own[4] - float(p)) <= tol))
    gates = [("latin", True), ("timm", True), ("voynich_a", True), ("voynich_b", False)]
    for name, want in gates:
        got = results[name][4] < 0.01
        rows.append((f"gate {name} p < .01", "pass" if want else "fail",
                     "pass" if got else "fail", "same call", got == want))
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["name", "T202", "recount", "tolerance", "deciding", "pass"])
    for name, target, own, tol, ok in rows:
        writer.writerow([name, target, own, tol, "yes", "yes" if ok else "no"])


def line(label, results):
    cells = []
    for name in TARGET:
        turns, observed, mean, _, p = results[name]
        cells.append([label, name, turns, f"{observed:.6f}", f"{mean:.6f}", f"{p:.6f}"])
    return cells


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ivtff")
    parser.add_argument("latin")
    parser.add_argument("timm")
    parser.add_argument("outdir")
    parser.add_argument("--seed", type=int, default=1521)
    args = parser.parse_args()
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)

    judged = run(args, RULES)
    with open(out / "checks.csv", "w", encoding="utf-8", newline="") as handle:
        checks(judged, handle)

    variants = line("judged", judged)
    for rule in RULES:
        variants += line(f"without {rule}", run(args, {**RULES, rule: False}))
    variants += line("braces deleted", run(args, RULES, drop_braces=True))
    with open(out / "variants.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["variant", "text", "turns", "observed", "null_mean", "p"])
        writer.writerows(variants)

    for name, values in judged.items():
        print(name, values)


if __name__ == "__main__":
    main()
