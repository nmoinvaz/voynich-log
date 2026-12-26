"""T1820: score a report written from a control's truth, which the window's reader should return in full.

Usage (python3.14 -B -s, after the dry run): t1820_roundtrip.py DL, writes results/t1820/roundtrip.json"""
import collections, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1820_window as W  # noqa: E402


def true_report(body, truth):
    """A report giving each word type the split and letters its words most often have, and why words miss."""
    rows = body.split("\n")
    units = [int(r.split()[1]) for r in W.section(rows, "U")]
    types = []
    for row in W.section(rows, "Y"):
        v, at, splits = [int(x) for x in row.split()], 1, []
        for _ in range(v[0]):
            splits.append(tuple(units[u] for u in v[at + 1:at + 1 + v[at]]))
            at += 1 + v[at]
        types.append(splits)
    words = [int(x) for x in rows[rows.index("W") + 2].split()]
    true = [w for ln in truth for w in ln]
    assert len(words) == len(true)
    lengths = lambda w: tuple(len(W.X.D.GLYPH.findall(glyphs)) for glyphs, _ in w)
    seen = collections.defaultdict(collections.Counter)
    for t, w in zip(words, true):
        seen[t][lengths(w)] += 1
    choice = {t: max((i for i, s in enumerate(types[t])), key=lambda i: (seen[t][types[t][i]], -i)) for t in seen}
    letters, fits, absent, second = [], [], 0, 0
    for t, w in zip(words, true):
        split = types[t][choice[t]]
        fits.append(split == lengths(w))
        if fits[-1]:
            letters += [letter for _, letter in w]
        else:
            letters += ["e"] * len(split)
            absent += lengths(w) not in types[t]
            second += lengths(w) in types[t]
    said = " ".join(str(choice.get(t, 0)) for t in range(len(types)))
    spans = [len(types[t][choice[t]]) for t in words]
    most = max(len(s) for t in types for s in t)
    return f"joint 0\nchoice {said}\nletters {''.join(letters)}\n", spans, fits, dict(
        most_letters_a_word_can_read=most, true_split_absent=absent, second_parse_of_a_type=second)


if __name__ == "__main__":
    dl = Path(sys.argv[1]).resolve()
    probs, name = dl / "t1820_window/dry/problems", "latin-control-B"
    body = (probs / f"{name}.txt").read_text(encoding="utf-8")
    lines = json.loads((probs / f"{name}.lines.json").read_text())
    truth = [json.loads(x) for x in (probs / f"{name}.truth.jsonl").read_text(encoding="utf-8").splitlines()]
    report, sizes, fits, missed = true_report(body, truth)
    _, spans, _ = W.reading(body, lines, report)
    flat, exact = iter(u for ln in spans for u in ln), 0
    for n, fit, w in zip(sizes, fits, (w for ln in truth for w in ln)):
        read = [next(flat) for _ in range(n)]
        exact += fit and read == w
    got = W.scored(W.S.scorer_for("latin", str(dl / "bible"), dl), probs, name, report)
    out = dict(problem=name, **missed, expressible_words=sum(fits), expressible_words_read_exactly=exact,
               **{k: got[k] for k in ("words", "units", "accuracy", "share", "hits", "tokens")})
    (W.HERE.parent / "results/t1820/roundtrip.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    sys.exit(0 if exact == sum(fits) else 3)
