"""T137 under the reviewed code's conventions, written out again, plus one-step changes.
Usage: t1529_reviewed.py IVTFF_FILE OUT_JSON"""
import json, math, random, re, sys

# braces: the reader as it ran when T137 was logged deleted {..}; the committed one keeps the letters
BASE = dict(braces="delete", composite=True, filter_words=True, min_lines=4, skip_initial=False,
            by_paragraph=False, tilde_break=False, alt="first", comma_break=True, para_only=True,
            all_pages=False, seed="own")


def load(path, c):
    lang, out = {}, []
    header = r"<(f\w+)>\s.*\$L=([AB])" if c["all_pages"] else r"<(f\d+[rv]\d?)>\s.*\$L=([AB])"
    name = r"f\w+" if c["all_pages"] else r"f\d+[rv]\d?"
    kind = r"P\w?" if c["para_only"] else r"\w\w?"
    for raw in open(path, encoding="utf-8"):
        h = re.match(header, raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(rf"<({name})\.(\d+),[@+*=~&]?{kind}>\s*(.*)", raw)
        if not m:
            continue
        t = m[3]
        start = "<%>" in t
        pick = 1 if c["alt"] == "first" else 2
        t = re.sub(r"\[([^:\]]*)(?::([^:\]]*))?[^\]]*\]", lambda x: x[pick] or x[1], t)
        t = t.replace("<->", ".")
        if c["tilde_break"]:
            t = t.replace("<~>", ".")
        t = re.sub(r"<[^>]*>", "", t)
        if c["braces"] == "delete":
            t = re.sub(r"\{[^}]*\}", "", t)
        else:
            t = re.sub(r"\{([^}]*)\}", r"\1", t)
        t = t.replace(",", "." if c["comma_break"] else "")
        words = t.split(".")
        if c["filter_words"]:
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        else:
            words = [w.strip() for w in words if w.strip()]
        if words:
            out.append((m[1], lang.get(m[1]), start, words))
    return out


def first(word, composite):
    pattern = r"cth|ckh|cph|cfh|ch|sh|[a-z]" if composite else r"[a-z]"
    m = re.match(pattern, word)
    return m[0] if m else word[0]


def blocks(rows, which, c):
    pages, last = [], None
    for page, lang, start, words in rows:
        if lang != which:
            continue
        if page != last or (c["by_paragraph"] and start):
            pages.append([])
            last = page
        pages[-1].append((start, [first(w, c["composite"]) for w in words]))
    return [p for p in pages if len(p) >= c["min_lines"]]


def rate(pages, k, skip_initial):
    pairs = same = 0
    for lines in pages:
        for a, b in zip(lines, lines[1:]):
            if skip_initial and (a[0] or b[0]):
                continue
            if len(a[1]) > k and len(b[1]) > k:
                pairs += 1
                same += a[1][k] == b[1][k]
    return pairs, same


def run(path, **change):
    c = dict(BASE, **change)
    rows = load(path, c)
    out = []
    for which in "AB":
        pages = blocks(rows, which, c)
        for k in range(4):
            pairs, same = rate(pages, k, c["skip_initial"])
            real = same / pairs
            rng = random.Random(k if c["seed"] == "t137" else 1529 * 10 + k)
            draws = []
            for _ in range(200):
                n, s = rate([rng.sample(p, len(p)) for p in pages], k, c["skip_initial"])
                draws.append(s / n)
            mean = sum(draws) / 200
            sd = math.sqrt(sum((x - mean) ** 2 for x in draws) / 199)
            hits = sum(x <= real for x in draws)
            out.append(dict(lang=which, pos=k + 1, pages=len(pages), lines=sum(map(len, pages)),
                            pairs=pairs, same=same, real=real, shuffled=mean,
                            se=sd / math.sqrt(200), ratio=real / mean, hits=hits,
                            p=(1 + hits) / 201))
    return out


CHANGES = {
    "logged_loader": {},
    "committed_loader": dict(braces="keep"),
    "t137_seed_exploratory": dict(seed="t137"),
    "no_word_filter": dict(filter_words=False),
    "first_character": dict(composite=False),
    "all_pages_any_length": dict(min_lines=1),
    "no_paragraph_first_lines": dict(skip_initial=True),
    "pairs_within_paragraph": dict(by_paragraph=True, min_lines=1),
    "tilde_breaks_word": dict(tilde_break=True),
    "second_alternative": dict(alt="second"),
    "comma_joins": dict(comma_break=False),
    "all_text_loci": dict(para_only=False),
    "rosettes_included": dict(all_pages=True),
}


def main():
    result = {name: run(sys.argv[1], **change) for name, change in CHANGES.items()}
    with open(sys.argv[2], "w") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for name, rows in result.items():
        print(name)
        for r in rows:
            print(f"  {r['lang']} {r['pos']} pages={r['pages']} pairs={r['pairs']} "
                  f"real={100 * r['real']:.1f} shuf={100 * r['shuffled']:.1f} "
                  f"ratio={r['ratio']:.2f} p={r['p']:.3f}")


main()
