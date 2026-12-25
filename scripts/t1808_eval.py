"""T1808: cross-entropy checks of the domain and Bible letter models. Plan: results/t1808/plan.md.

Usage: t1808_eval.py DL BIBLES control|check|corpus
control: the positive and negative controls. check: check 1 on herbal held-out text. corpus: per-source counts and overlaps."""
import hashlib, json, math, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1808_lm as M  # noqa: E402

BAR, OVERLAP_BAR, LEAK_BAR, MIN_HELD, WINDOW = .05, .05, .01, 20000, 40
SPELLINGS = (("folded", True), ("literal", False))


def cross_entropy(lm, order, text):
    """Bits per letter from position order-1 on."""
    ix = {c: i for i, c in enumerate(lm.al)}
    A, h, total = len(lm.al), 0, 0.0
    mod = A ** (order - 1)
    for i, c in enumerate(text):
        k = h * A + ix[c]
        if i >= order - 1: total += lm.lp[k]
        h = k % mod
    return -total / math.log(2) / (len(text) - order + 1)


def windows(s):
    return [s[i:i + WINDOW] for i in range(len(s) - WINDOW + 1)]


def share(of, within):
    found = set(windows(within))
    w = windows(of)
    return sum(x in found for x in w) / len(w)


def control(dl, bib):
    rows = []
    for spelling, fold in SPELLINGS:
        train, bible_train = M.domain_letters(dl, fold), M.bible(bib, "tail", fold)
        shuffled = list(train)
        random.Random("1808-shuffle").shuffle(shuffled)
        bible_held = M.bible(bib, "head", fold)
        herbal = "".join(M.held_letters(dl, fold))
        for order in M.ORDERS:
            d, b = M.model(train, order), M.model(bible_train, order)
            cd, cb = cross_entropy(d, order, bible_held), cross_entropy(b, order, bible_held)
            rows.append(dict(control="positive", spelling=spelling, order=order, domain=cd, bible=cb, margin=cd - cb, passed=cd - cb >= BAR))
            s = M.model("".join(shuffled), order)
            cs, cb = cross_entropy(s, order, herbal), cross_entropy(b, order, herbal)
            rows.append(dict(control="negative", spelling=spelling, order=order, domain=cs, bible=cb, margin=cb - cs, passed=cb - cs < BAR))
    return rows


def check(dl, bib):
    rows = []
    for spelling, fold in SPELLINGS:
        train, bible_train = M.domain_letters(dl, fold), M.bible(bib, "tail", fold)
        tenth, macer = M.held_letters(dl, fold)
        texts = dict(herbal=tenth + macer, tenth=tenth, macer=macer, bible=M.bible(bib, "head", fold))
        for order in M.ORDERS:
            d, b = M.model(train, order), M.model(bible_train, order)
            for name, text in texts.items():
                cd, cb = cross_entropy(d, order, text), cross_entropy(b, order, text)
                row = dict(spelling=spelling, order=order, text=name, letters=len(text), domain=cd, bible=cb, margin=cb - cd)
                if name == "herbal": row["passed"] = cb - cd >= BAR
                rows.append(row)
    return rows


def corpus(dl, bib):
    rows = []
    for s in M.SOURCES:
        train, held = M.split(dl, s)
        rows.append(dict(source=s, chapters=len(train) + len(held), held_chapters=len(held), train_letters=len(M.letters(train, False)),
                         held_letters=len(M.letters(held, False)), v_share=M.letters(train + held, False).count("v") /
                         sum(M.letters(train + held, False).count(c) for c in "uv")))
    mac = M.letters(M.chapters(dl, "macer"), False)
    rows.append(dict(source="macer", chapters=len(M.chapters(dl, "macer")), held_letters=len(mac)))
    x = M.tei(M.files(dl, "pliny28-32")[0])
    at = lambda n: x.index(f'<div type="textpart" subtype="book" n="{n}">') if n <= 37 else len(x)
    excluded = "|".join(M.letters([M.words(M.untag(x[at(a):at(b + 1)]))], True) for a, b in ((8, 19), (20, 27), (33, 37)))
    train = M.domain_letters(dl, True)
    held = "".join(M.held_letters(dl, True))
    overlap, leak = share(held, train), share(train + held, excluded)
    rows.append(dict(train_letters=len(train), herbal_held_letters=len(held), held_windows_in_training=overlap,
                     overlap_passed=overlap <= OVERLAP_BAR and len(held) >= MIN_HELD,
                     domain_windows_in_excluded_pliny=leak, leak_passed=leak < LEAK_BAR))
    rows += [dict(file=str(f.relative_to(dl)), sha256=hashlib.sha256(f.read_bytes()).hexdigest(), bytes=f.stat().st_size)
             for s in M.SOURCES + ("macer",) for f in M.files(dl, s)]
    return rows


if __name__ == "__main__":
    dl, bib = (str(Path(a).resolve()) for a in sys.argv[1:3])
    for row in dict(control=control, check=check, corpus=corpus)[sys.argv[3]](dl, bib):
        print(json.dumps(row), flush=True)
