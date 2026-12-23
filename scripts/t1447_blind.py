"""First pass on two EVA alphabets and all within-word positions."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

GLYPH = re.compile("c[tkpf]h|[cs]h|[a-z]")


def parse(rows):
    group = None
    for row in rows:
        header = re.match(r"<(f\d+[rv]\d?)>", row)
        if header:
            tag = re.search(r"\$L=([AB])\b", row)
            group = (tag[1], header[1]) if tag else None
        loc = re.match(r"<((f\d+[rv]\d?)\.\d+),[@+*=~&]?P\w?>\s*(.*)", row)
        if not group or not loc or loc[2] != group[1]:
            continue
        text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", loc[3])
        text = re.sub(r"<[^>]*>|\{[^}]*\}", "", text.replace("<->", "."))
        words = [tuple(GLYPH.findall(w)) for w in re.split("[.,]", text)
                 if re.fullmatch("[a-z]+", w)]
        if words:
            yield group[0], loc[1], words


def write(path, rows):
    path.parent.mkdir(exist_ok=True, parents=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        output = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        output.writeheader()
        output.writerows(rows)


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def role(first, last, total):
    if first*1000 >= total:
        return "no"
    return "inner" if last*1000 < total else "possible_final"


def profile(words):
    counts = Counter(g for w in words for g in w)
    starts = Counter(w[0] for w in words)
    ends = Counter(w[-1] for w in words)
    singles = Counter(w[0] for w in words if len(w) == 1)
    inner = Counter(g for w in words for g in w[1:-1])
    total = counts.total()
    for g, n in counts.most_common():
        require(starts[g]+ends[g]+inner[g]-singles[g] == n, "positions")
        yield dict(glyph=g, count=n, share=n/total, first=starts[g], inner=inner[g],
                   last=ends[g], single=singles[g], first_share=starts[g]/n,
                   inner_share=inner[g]/n, last_share=ends[g]/n, role=role(starts[g],ends[g],n))


def tally(parsed):
    positions, totals = [], []
    for alphabet in ("letters","benches"):
        groups = {"A":[], "B":[]}
        for lang, _, tokens in parsed:
            for token in tokens:
                groups[lang].append(tuple("".join(token)) if alphabet=="letters" else token)
        groups["pooled"] = groups["A"]+groups["B"]
        for lang, words in groups.items():
            rows = list(profile(words))
            positions.extend(dict(alphabet=alphabet, language=lang, **row) for row in rows)
            totals.append(dict(alphabet=alphabet, language=lang, words=len(words),
                               glyphs=sum(map(len, words)), types=len(rows),
                               above=sum(row["share"]>.001 for row in rows),
                               top5=sum(row["share"] for row in rows[:5])))
    return positions, totals


def run(data, out):
    rows, totals = tally(list(parse((data/"ZL3b-n.txt").read_text().splitlines())))
    write(out/"positions.csv", rows)
    write(out/"totals.csv", totals)


def test(mutate):
    raw = ["<f1r> $L=A", "<f1r.1,@P0> <%>a.ch.a{ckh}b<->da,?", "<f2v> $L=B",
           "<f2v.1,+P0> [ch:d]a.ackha", "<f2v.2,+L0> aa"]
    parsed = list(parse(raw))
    require(parsed[0][2] == [("a",), ("ch",), ("a","b"), ("d","a")], "parse")
    rows, totals = tally(parsed)
    require(totals[-1]["words"] == 6 and totals[-1]["glyphs"]==11, "units")
    pooled = {r["glyph"]:r for r in rows if r["alphabet"]=="benches" and r["language"]=="pooled"}
    a = pooled["a"]
    require((a["count"], a["single"], a["first"], a["inner"], a["last"]) ==
            (6,1,3,0,4), "positions")
    require(pooled["ckh"]["inner"] == 1-int(mutate), "compound")
    require(role(1,0,1000) == "no" and role(0,1,1000) == "possible_final"
            and role(1,1,1001) == "inner", "strict cutoff")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
