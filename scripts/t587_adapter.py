"""T587: turn a text plus unit records into the (tpages, truth) form that t420_naibbe_oracle.parse returns. Plan: results/t587/plan.md.
A record file holds one JSON list per text line; a line is a list of written words; a word is a list of units [role, glyph string, letters].
Roles: U a whole one-letter entry, P the prefix and S the suffix of a two-letter entry, B a two-letter entry whose halves meet inside a glyph.
Usage: python3 -P -s -B t587_adapter.py REPO BIBLES WORK DL OUTDIR check"""
import collections, csv, json, re, sys
from pathlib import Path

NWORDS, PER = 23000, 250
G = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def read(path):
    """The written words of a record file, in text order."""
    return [w for line in Path(path).read_text().splitlines() for w in json.loads(line)]


def convert(words, nwords=NWORDS, per=PER):
    """Pages of words as unit tuples (role, glyph string), and one true letter string per unit."""
    words = words[:nwords]
    tw = [tuple((u[0], u[1]) for u in w) for w in words]
    return [tw[k:k + per] for k in range(0, len(tw), per)], [u[2] for w in words for u in w]


def naibbe_words(repo):
    """Greshko's Naibbe text as written words of unit records, each first-fitting analysis chosen against the plaintext."""
    base = Path(repo) / "voynich_20261028/controls"
    table = {"U": {}, "P": {}, "S": {}}
    with open(base / "references/naibbe_tables.csv", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            kind, _, letter = row["code"].split("_")
            table[kind[0].upper()].setdefault(row["glyphs"], set()).add(letter)
    plain = "".join((base / "generated/normalized_plaintext.txt").read_text().split())
    cipher = [w for line in open(base / "generated/naibbe_ciphertext.txt") if not line.startswith("#") for w in line.split() if w.isalpha()]
    out, at = [], 0
    for w in cipher[:NWORDS]:
        options = [[("U", w)]] if w in table["U"] else []
        options += [[("P", w[:k]), ("S", w[k:])] for k in range(1, len(w)) if w[:k] in table["P"] and w[k:] in table["S"]]
        fits = [o for o in options if at + len(o) <= len(plain) and all(plain[at + j] in table[r][g] for j, (r, g) in enumerate(o))]
        if not fits: raise SystemExit(f"no analysis of {w!r} at letter {at} matches the plaintext")
        out.append([[r, g, plain[at + j]] for j, (r, g) in enumerate(fits[0])]); at += len(fits[0])
    return out


def check(repo, out):
    import t420_naibbe_oracle as O
    mine = convert(naibbe_words(repo)); theirs = O.parse(repo)[:2]
    same = [mine[0] == theirs[0], mine[1] == theirs[1]]
    res = dict(naibbe_pages=len(mine[0]), naibbe_words=sum(map(len, mine[0])), naibbe_units=len(mine[1]), pages_equal=same[0], truth_equal=same[1])
    here, results = Path(out), Path(__file__).resolve().parent.parent / "results"
    for text, stored in (("t580", "t580/B_seed900"), ("t535", "t535/B_seed610")):
        lines = [json.loads(x) for x in (here / f"{text}_B_units.jsonl").read_text().splitlines()]
        old = [json.loads(x) for x in (results / f"{stored}.lines.jsonl").read_text().splitlines()]
        words = [w for ln in lines for w in ln]
        res[text] = dict(lines=len(lines), words=len(words), units=sum(map(len, words)), roles=dict(collections.Counter(u[0] for w in words for u in w)),
                         line_shape_equal=[len(a) for a in lines] == [len(a) for a in old],
                         glyphs_equal=all(G.findall("".join(u[1] for u in w)) == g for a, b in zip(lines, old) for w, g in zip(a, b)))
    (here / "adapter_check.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res), flush=True)
    return all(same) and all(res[t][k] for t in ("t580", "t535") for k in ("line_shape_equal", "glyphs_equal"))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(0 if check(sys.argv[1], sys.argv[5]) else 4)
