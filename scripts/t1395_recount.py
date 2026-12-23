"""T1395: recount of T157 under the reviewed code's conventions, found after the blind pass.
Writes checks.csv, unstated.csv and counts.csv into results/t1395/."""
import csv
import math
import random
import re
import statistics
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
OUT = Path(__file__).resolve().parent.parent / "results/t1395"
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]|@\d+;")
DRAWS = 200

# the reviewed code's convention
BASE = {
    "braces": "kept",         # the committed loader
    "rare": False,            # words holding @ddd; are dropped
    "pages": r"f\d+[rv]\d?",  # leaves out the fRos pages
    "at_start": True,         # an @ locator also starts a paragraph
    "page_start": True,
    "min_title": 4,
    "pool": "non-first",
    "vocab": "all",
    "seed": 5,
}


def paragraphs(cfg):
    langs, lang_of = {"A": [], "B": []}, {}
    last = {}
    for raw in DATA.read_text(encoding="utf-8").splitlines():
        head = re.match(rf"<({cfg['pages']})>\s.*\$L=([AB])", raw)
        if head:
            lang_of[head[1]] = head[2]
            continue
        line = re.match(rf"<({cfg['pages']})\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not line or line[1] not in lang_of:
            continue
        page, mark, text = line.groups()
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text).replace("<->", ".")
        start = "<%>" in text or (cfg["at_start"] and mark == "@")
        text = re.sub(r"<[^>]*>", "", text)
        brace = r"\1" if cfg["braces"] == "kept" else ""
        text = re.sub(r"\{([^}]*)\}", brace, text).replace(",", ".")
        word = r"(?:[a-z]|@\d+;)+" if cfg["rare"] else r"[a-z]+"
        words = [tuple(UNIT.findall(w)) for w in text.split(".") if re.fullmatch(word, w)]
        if not words:
            continue
        lang = lang_of[page]
        paras = langs[lang]
        if start or not paras or (cfg["page_start"] and last.get(lang) != page):
            paras.append([])
        paras[-1].append(words)
        last[lang] = page
    return langs


def splits(word, vocab):
    return any(word[:i] in vocab and word[i:] in vocab for i in range(2, len(word) - 1))


def count(paras, cfg):
    every = [w for p in paras for line in p for w in line]
    titles = [p[0][0] for p in paras]
    if cfg["pool"] == "non-first":
        pool = [w for p in paras for i, line in enumerate(p) for j, w in enumerate(line) if (i, j) != (0, 0)]
    else:
        pool = [w for p in paras for line in p for w in line[1:-1]]
    if cfg["vocab"] == "all":
        vocab = set(every)
    else:
        vocab = {w for p in paras for i, line in enumerate(p) for j, w in enumerate(line) if (i, j) != (0, 0)}
    by_length = {}
    for w in pool:
        by_length.setdefault(len(w), []).append(w)
    kept = [t for t in titles if len(t) in by_length and len(t) >= cfg["min_title"]]
    hits = sum(splits(t, vocab) for t in kept)
    share = hits / len(kept)
    found = {w: splits(w, vocab) for w in set(pool)}
    rng = random.Random(cfg["seed"])
    draws = [sum(found[rng.choice(by_length[len(t)])] for t in kept) / len(kept) for _ in range(DRAWS)]
    return {
        "paragraphs": len(titles),
        "short": sum(len(t) < 4 for t in titles),
        "words": len(kept),
        "hits": hits,
        "share": share,
        "matched": statistics.fmean(draws),
        "sd": statistics.stdev(draws),
        "beaten": sum(share > d for d in draws) / DRAWS,
    }


def run(**changes):
    cfg = BASE | changes
    return {L: count(p, cfg) for L, p in paragraphs(cfg).items()}


def beaten_tol(target, own):
    if target in (0, 1) or own in (0, 1):
        pbar = (round(target * DRAWS) + round(own * DRAWS) + 1) / (2 * DRAWS + 2)
        se = math.sqrt(pbar * (1 - pbar) / DRAWS)
        return 4 * math.sqrt(2) * se + 0.0005
    return 4 * math.sqrt(2 * own * (1 - own) / DRAWS) + 0.0005


def checks(judged, rare, mid):
    rows = []

    def add(name, target, own, tol, deciding, ok):
        rows.append([name, target, own, tol, "yes" if deciding else "no", "pass" if ok else "fail"])

    def printed(name, target, own, deciding):
        text = f"{100 * own:.1f}%"
        add(name, target, text, "printed digit", deciding, text == target)

    def near(name, target, own, tol, deciding):
        add(name, target, own, tol, deciding, abs(own - target) <= tol)

    table = {"A": (203, "50.7%", "63.0%", 0.5073891625615764, 0.6304679802955665),
             "B": (443, "51.2%", "77.2%", 0.5124153498871332, 0.7722686230248307)}
    for L, (words, share, matched, full_share, full_matched) in table.items():
        r = judged[L]
        mtol = 4 * math.sqrt(2) * r["sd"] / math.sqrt(DRAWS) + 0.0005
        add(f"report table {L}: title words", words, r["words"], "exact", True, r["words"] == words)
        printed(f"report table {L}: splittable", share, r["share"], True)
        near(f"report table {L}: matched mean", float(matched[:-1]) / 100, r["matched"], mtol, True)
        near(f"report table {L}: draws beaten", 0.0, r["beaten"], beaten_tol(0, r["beaten"]), True)
        add(f"report dict {L}: splittable", full_share, r["share"], "exact", False, r["share"] == full_share)
        near(f"report dict {L}: matched mean", full_matched, r["matched"], mtol, False)
        near(f"report dict {L}: draws beaten", 0.0, r["beaten"], beaten_tol(0, r["beaten"]), False)
        printed(f"F159 {L}: splittable", share, r["share"], False)
        near(f"F159 {L}: matched mean", float(matched[:-1]) / 100, r["matched"], mtol, False)
        near(f"F159 {L}: draws beaten", 0.0, r["beaten"], beaten_tol(0, r["beaten"]), False)
    for L, share, matched in (("A", "46.7%", "61.8%"), ("B", "50.6%", "77.1%")):
        r = rare[L]
        printed(f"F159 later {L}: splittable (rare-glyph words kept)", share, r["share"], False)
        near(f"F159 later {L}: matched mean (rare-glyph words kept)", float(matched[:-1]) / 100, r["matched"],
             4 * math.sqrt(2) * r["sd"] / math.sqrt(DRAWS) + 0.0005, False)
    # added after the results were seen: the task row's "mid-line words" read literally
    for L in "AB":
        r = mid[L]
        near(f"task row wording {L}: matched mean (mid-line words only)", table[L][4], r["matched"],
             4 * math.sqrt(2) * r["sd"] / math.sqrt(DRAWS) + 0.0005, False)
    for L in "AB":
        r = judged[L]
        call = "refuted" if r["beaten"] < 0.99 else "fused-like"
        add(f"call {L}: title share beats 99% of draws", "refuted", call, "exact", True, call == "refuted")
    return rows


STEPS = [
    ("letters inside {...} are kept", {"braces": "deleted"}),
    ("words with @ddd; are dropped (kept in the later F159 values)", {"rare": True}),
    ("page pattern leaves out the fRos pages", {"pages": r"f\w+"}),
    ("an @ locator starts a paragraph, not only <%>", {"at_start": False}),
    ("a change of page starts a paragraph", {"page_start": False}),
    ("paragraph-first words under 4 glyphs are left out of the denominator", {"min_title": 0}),
    ("matched words are all words but the paragraph-first one, not only mid-line words", {"pool": "mid"}),
    ("vocabulary includes the paragraph-first words", {"vocab": "non-first"}),
    ("draw seed is 5", {"seed": 1}),
]


def summary(result):
    return "; ".join(f"{L} {r['words']} words {100 * r['share']:.1f}% vs {100 * r['matched']:.1f}%, "
                     f"beaten {100 * r['beaten']:.1f}%" for L, r in result.items())


def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


committed, deleted, rare = run(), run(braces="deleted"), run(rare=True)
rows = checks(committed, rare, run(pool="mid"))
write("checks.csv", ["name", "T157", "recount", "tolerance", "deciding", "pass"], rows)
write("unstated.csv", ["step", "reviewed convention", "other reading"],
      [[step, summary(committed), summary(run(**change))] for step, change in STEPS])
runs = {"committed loader": committed, "braces deleted": deleted, "committed loader, rare kept": rare}
write("counts.csv", ["loader", "language", *committed["A"]],
      [[name, L, *r.values()] for name, result in runs.items() for L, r in result.items()])
for name, result in runs.items():
    print(f"{name}: {summary(result)}")
print(f"checks: {sum(r[5] == 'pass' for r in rows)}/{len(rows)} pass, "
      f"deciding {sum(r[5] == 'pass' for r in rows if r[4] == 'yes')}/{sum(r[4] == 'yes' for r in rows)}")
