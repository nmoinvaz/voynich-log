"""T710: the plain Latin Bible poured into the Voynich's lines, and the length of verse-final words.
Plan: results/t710/plan.md.
Usage: t710_pour.py REPO BIBLES WORK DL"""
import json, sys
from bisect import bisect_left
from itertools import accumulate
from pathlib import Path
from statistics import fmean, pstdev
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t695_run as D  # noqa: E402
import t461_naibbe_state as N  # noqa: E402
import t710_cut as C  # noqa: E402

ROOT = HERE.parent / "results/t710"


def wrap(words, width):
    lines, cur, n = [], [], 0
    for w in words:
        if cur and n + len(w) > width: lines.append(cur); cur, n = [], 0
        cur.append(w); n += len(w)
    return [*lines, cur]


def pour(words, ends, skel, scale, limit):
    """(page, lines) paragraphs, each closed at the end nearest its Voynich word count. With no limit the
    paragraphs of skel are gone round until the words run out."""
    paragraphs = [(page, n, w) for page, sk in enumerate(skel) for n, w in sk]
    out, i, k = [], 0, 0
    while i < ends[-1] and (limit is None or i < limit and k < len(paragraphs)):
        page, n, width = paragraphs[k % len(paragraphs)]
        j = bisect_left(ends, i + n)
        end = min((e for e in ends[max(j - 1, 0):j + 1] if e > i), key=lambda e: (abs(e - i - n), e))
        out.append((page + k // len(paragraphs) * len(skel), [tuple(x) for x in wrap(words[i:end], width * scale)]))
        i, k = end, k + 1
    return out


def measure(paragraphs):
    rows, terminal, c = D.lines.collect(D.blocks(paragraphs), True)
    words = sum(len(line) for _, p in paragraphs for line in p)
    sizes = [([len(w) for w in line], i + 1 == len(p)) for _, p in paragraphs for i, line in enumerate(p) if len(line) >= 4]
    spread = pstdev(x for s, ends in sizes if not ends for x in s)
    return dict(D.score(rows, terminal), paragraphs=len(paragraphs), words=words, dropped=c["split"], cut=c["guessed"],
                raw_final=fmean(D.old.d(s, spread) for s, ends in sizes if ends))


def lengths(verses):
    """Mean letters of verse-final and chapter-final words against all the others."""
    last = lambda i: i + 1 == len(verses) or verses[i + 1][0] != verses[i][0]
    out = {}
    for name, chosen in (("verse", [True] * len(verses)), ("chapter", [last(i) for i in range(len(verses))])):
        final, other = [], []
        for (_, words), closes in zip(verses, chosen):
            final += [len(words[-1])] if closes else []
            other += map(len, words[:-1] if closes else words)
        out[name] = dict(final=fmean(final), final_words=len(final), other=fmean(other), other_words=len(other))
    return out


def main():
    repo, bibles = Path(sys.argv[1]).resolve(), sys.argv[2]
    vx.REPO = repo
    verses = [v for v in C.verses(bibles) if v[1]]
    words = [w for _, ws in verses for w in ws]
    head = vx.bible("Latin")
    assert words[:len(head)] == head, "verses and vx.bible differ"
    ends = list(accumulate(len(ws) for _, ws in verses))
    chapter_ends = [e for i, e in enumerate(ends) if i + 1 == len(verses) or verses[i + 1][0] != verses[i][0]]
    N.cipher, N.decoder = N.load_archive(repo)
    letters = list(accumulate(len(N.cipher.clean_line("".join(ws))) for _, ws in verses))
    read = verses[:bisect_left(letters, N.LETTERS + 1)]
    out = {"words": len(words), "verses": len(verses), "chapters": len(chapter_ends),
           "lengths": {"whole Bible": lengths(verses), "the cipher's letters": lengths(read)}, "pour": {}}
    for L in "AB":
        T = SC.structure(L)
        skel, mean, size = SC.skeleton(T), SC.mean_len(SC.words(T)), len(SC.words(T))
        scale = fmean(map(len, words[:20000])) / mean
        for at, stops in (("verse", ends), ("chapter", chapter_ends)):
            closes = set(stops)
            for amount, limit in (("section", size), ("whole Bible", None)):
                paragraphs = pour(words, stops, skel, scale, limit)
                used = accumulate(sum(map(len, p)) for _, p in paragraphs)
                assert all(u in closes for u in used), "a paragraph closed elsewhere"
                out["pour"][f"{L}|{at}|{amount}"] = measure(paragraphs)
    (ROOT / "pour.json").write_text(json.dumps(out, indent=1) + "\n")
    for k, v in out["pour"].items():
        print(k, round(v["final"][0], 3), v["final_lines"], round(v["d"], 3), v["paragraphs"], v["words"])
    print(out["lengths"])


if __name__ == "__main__":
    main()
