#!/usr/bin/env python3
"""Recount under the reviewed conventions, check every logged value, size each unstated step."""

import collections
import csv
import importlib.util
import json
import math
import pathlib
import random
import re
import sys

spec = importlib.util.spec_from_file_location(
    "blind", pathlib.Path(__file__).with_name("t1411_recount.py"))
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)

DRAWS = 2000
CODE = {
    "braces": "delete",       # keep | delete
    "tilde": "join",          # join | split
    "min_words": 3,
    "skip_first": True,
    "endings": blind.SUFFIXES,
    "min_length": 2,
    "tied_ranks": "by order",  # by order | average
    "permuted": "-in",
    "seed": blind.SEED,
}


def load(path, opt):
    pages, lang = collections.defaultdict(list), {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not locus:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2]).replace("<->", ".")
        if opt["tilde"] == "split":
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", "" if opt["braces"] == "delete" else r"\1", text)
        words = [w for w in re.split(r"[.,]", text) if re.fullmatch(r"[a-z]+", w)]
        if words:
            pages[locus[1]].append(words)
    return [(page, lang.get(page), lines) for page, lines in pages.items()]


def t090(pages, lang, opt):
    lines = [w for _, tongue, page in pages if tongue == lang
             for w in page if len(w) >= opt["min_words"]]
    first = 1 if opt["skip_first"] else 0
    mid = [w for line in lines for w in line[first:-1]]
    vocab = set(mid)
    final = [line[-1] for line in lines
             if line[-1].endswith("m") and len(line[-1]) >= opt["min_length"]]
    base = [w for w in mid if w[-1] in "lr" and len(w) >= opt["min_length"]]
    hits = [w for w in final if blind.forms(w, vocab, opt["endings"])]
    base_hits = sum(bool(blind.forms(w, vocab, opt["endings"])) for w in base)
    share, baseline = 100 * len(hits) / len(final), 100 * base_hits / len(base)
    return {
        "m_tokens": len(final), "share": share, "base_tokens": len(base), "baseline": baseline,
        "difference": share - baseline,
        "call": "short-form-like" if share >= 60 and share - baseline >= 15 else "refuted",
        "examples": [(w, n, "/".join(sorted(blind.forms(w, vocab, opt["endings"]))))
                     for w, n in collections.Counter(hits).most_common(6)],
    }


def order_ranks(values):
    out = [0] * len(values)
    for k, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        out[i] = k
    return out


def t091(pages, opt):
    rank = order_ranks if opt["tied_ranks"] == "by order" else blind.ranks

    def rho(a, b):
        return blind.pearson(rank(a), rank(b))

    def partial(x, y, z):
        xy, xz, yz = rho(x, y), rho(x, z), rho(y, z)
        return (xy - xz * yz) / math.sqrt((1 - xz ** 2) * (1 - yz ** 2))

    kept = []
    for _, tongue, page in pages:
        lines = [w for w in page if len(w) >= opt["min_words"]]
        if tongue == "B" and len(lines) >= 10:
            kept.append(lines)
    m = [sum(w[-1].endswith("m") for w in p) / len(p) for p in kept]
    i = [sum(w[-1].endswith("in") for w in p) / len(p) for p in kept]
    z = [sum(map(len, p)) / len(p) for p in kept]
    observed = partial(m, i, z)
    moved = list(i if opt["permuted"] == "-in" else m)
    rng = random.Random(opt["seed"])
    low = 0
    for _ in range(DRAWS):
        rng.shuffle(moved)
        value = partial(m, moved, z) if opt["permuted"] == "-in" else partial(moved, i, z)
        low += value <= observed
    p = (low + 1) / (DRAWS + 1)
    return {
        "pages": len(kept), "rho_m_in": rho(m, i), "rho_m_words": rho(m, z),
        "rho_in_words": rho(i, z), "partial": observed, "low": low, "p": p,
        "call": "trade-off" if observed <= -0.3 and p < 0.05 else "refuted",
    }


def run(source, **change):
    opt = {**CODE, **change}
    pages = load(source, opt)
    return {"A": t090(pages, "A", opt), "B": t090(pages, "B", opt), "P": t091(pages, opt)}


def p_tolerance(target, own, n=DRAWS):
    if min(target, own) <= 1 / (n + 1) or max(target, own) >= 1:
        pooled = (target * n + own * n + 1) / (2 * n + 2)
        se = math.sqrt(2 * pooled * (1 - pooled) / n)
    else:
        se = math.sqrt(2 * own * (1 - own) / n)
    return 4 * se + 0.0005


# name, logged value, key, format, deciding
ROWS = [
    ("T090 A line-final -m tokens", "167", ("A", "m_tokens"), "d", "yes"),
    ("T090 A share %", "68", ("A", "share"), ".0f", "yes"),
    ("T090 A baseline tokens", "2944", ("A", "base_tokens"), "d", "yes"),
    ("T090 A baseline %", "65", ("A", "baseline"), ".0f", "yes"),
    ("T090 A difference pts", "+3", ("A", "difference"), "+.0f", "yes"),
    ("T090 A call", "refuted", ("A", "call"), "s", "yes"),
    ("T090 B line-final -m tokens", "438", ("B", "m_tokens"), "d", "yes"),
    ("T090 B share %", "74", ("B", "share"), ".0f", "yes"),
    ("T090 B baseline tokens", "5013", ("B", "base_tokens"), "d", "yes"),
    ("T090 B baseline %", "80", ("B", "baseline"), ".0f", "yes"),
    ("T090 B difference pts", "-5", ("B", "difference"), "+.0f", "yes"),
    ("T090 B call", "refuted", ("B", "call"), "s", "yes"),
    ("T091 pages", "73", ("P", "pages"), "d", "yes"),
    ("T091 Spearman m, in", "+0.15", ("P", "rho_m_in"), "+.2f", "yes"),
    ("T091 Spearman m, words", "+0.42", ("P", "rho_m_words"), "+.2f", "yes"),
    ("T091 Spearman in, words", "+0.07", ("P", "rho_in_words"), "+.2f", "yes"),
    ("T091 partial rho", "+0.13", ("P", "partial"), "+.2f", "yes"),
    ("T091 one-sided p", "0.854", ("P", "p"), ".3f", "yes"),
    ("T091 call", "refuted", ("P", "call"), "s", "yes"),
]
EXAMPLES = {
    "A": [("dam", 24, "daiiin/daiin/dain"), ("am", 12, "aiiin/aiin/ain"), ("chom", 6, "choiin"),
          ("dom", 6, "doaiin/doiin"), ("cham", 4, "chaiin/chain/chiin"),
          ("sam", 4, "saiiin/saiin/sain/siin")],
    "B": [("am", 44, "aiiin/aiin/ain/iin"), ("dam", 26, "daiiin/daiin/dain"),
          ("otam", 24, "otaiiin/otaiin/otain"), ("qokam", 19, "qokaiiin/qokaiin/qokain"),
          ("okam", 18, "okaiiin/okaiin/okain/okiin"), ("om", 10, "oaiin/oain/oiin/oin")],
}


def main():
    source, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    logged, committed = run(source), run(source, braces="keep")

    rows = []
    for name, target, (part, key), form, deciding in ROWS:
        own, other = (format(r[part][key], form) for r in (logged, committed))
        if key == "p":
            tol = p_tolerance(float(target), logged[part][key])
            ok = abs(float(target) - logged[part][key]) <= tol
            tol = f"{tol:.4f}"
        else:
            tol, ok = "exact", own == target
        rows.append([name, target, own, other, tol, deciding, "yes" if ok else "no"])
    for lang, items in EXAMPLES.items():
        for word, count, forms in items:
            cells = []
            for r in (logged, committed):
                found = [e for e in r[lang]["examples"] if e[0] == word]
                cells.append(f"{found[0][1]} {found[0][2]}" if found else "absent")
            target = f"{count} {forms}"
            rows.append([f"T090 {lang} example {word}", target, *cells, "exact", "no",
                         "yes" if cells[0] == target else "no"])
    with (out / "checks.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "logged", "recount", "recount_braces_kept", "tolerance",
                         "deciding", "pass"])
        writer.writerows(rows)

    changes = {
        "as the code": {},
        "braces kept": {"braces": "keep"},
        "<~> separates words": {"tilde": "split"},
        "all lines, not only 3+ words": {"min_words": 1},
        "first word counts as mid-line": {"skip_first": False},
        "four endings, no aiiin": {"endings": blind.SUFFIXES[1:]},
        "one-letter words count": {"min_length": 1},
        "tied ranks averaged": {"tied_ranks": "average"},
        "-m shares permuted": {"permuted": "-m"},
        "seed 0 as the code": {"seed": 0},
    }
    sizes = {name: run(source, **change) for name, change in changes.items()}
    for result in sizes.values():
        for part in result.values():
            part.pop("examples", None)
    (out / "variants.json").write_text(json.dumps(sizes, indent=1) + "\n")

    failed = [r[0] for r in rows if r[5] == "yes" and r[6] == "no"]
    print(f"deciding {sum(r[5] == 'yes' for r in rows)}, failed {len(failed)}: {failed}")
    print(f"diagnostic failed: {[r[0] for r in rows if r[5] == 'no' and r[6] == 'no']}")


if __name__ == "__main__":
    main()
