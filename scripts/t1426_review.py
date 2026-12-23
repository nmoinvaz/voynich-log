"""Gap-level reconstruction and cumulative changes from the blind rule."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1426_blind import measures, parse, require, write


def load(rows, keep):
    languages = {}
    for row in rows:
        name, mark, body = row.partition(">")
        if not mark or not name.startswith("<f"):
            continue
        if re.fullmatch(r"<f\d+[rv]\d?", name):
            tag = re.search(r"\$L=([AB])", body)
            if tag:
                languages[name[1:]] = tag[1]
            continue
        loc = re.fullmatch(r"<((f\d+[rv]\d?)\.\d+),[@+*=~&]?P\w?", name)
        if not loc or loc[2] not in languages:
            continue
        raw = re.sub(r"\[([^\]]*)\]", lambda m: m[1].partition(":")[0], body.lstrip())
        raw = re.sub("<[^>]*>", "", raw.replace("<->", "."))
        raw = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", raw)
        words = [tuple(re.findall("c[ftpk]h|ch|sh|.", w)) for w in re.split("[.,]", raw)
                 if re.fullmatch("[a-z]+", w)]
        if words:
            yield languages[loc[2]], loc[1], words


class Gap(NamedTuple):
    line: int
    offset: int
    context: tuple
    nearest: tuple
    space: bool
    edge: bool


def gaps(lines):
    for j, words in enumerate(lines):
        positions = [(g, k == 0) for word in words for k, g in enumerate(word)]
        signs = tuple(g for g, _ in positions)
        for i in range(1, len(signs)):
            context = (signs[max(0, i-2):i], signs[i:i+2])
            yield Gap(j, i, context, signs[i-1:i+1], positions[i][1], i in (1, len(signs)-1))


def decide(wide, pair, backoff, ties):
    votes, source = wide, "wide"
    if backoff and sum(wide) < 3:
        votes, source = pair, "pair"
    if sum(votes) == 0:
        return False, "unseen", False
    tied = votes[1] == votes[0]
    return votes[1] > votes[0] or (ties and tied), source, tied


def evaluate(items, cut, backoff, ties):
    wide = defaultdict(lambda: [0, 0])
    pair = defaultdict(lambda: [0, 0])
    for gap in items[:cut]:
        wide[gap.context][gap.space] += 1
        pair[gap.nearest][gap.space] += 1
    counts = Counter()
    strata = defaultdict(Counter)
    for gap in items[cut:]:
        votes = wide.get(gap.context, (0, 0))
        prediction, source, tied = decide(votes, pair.get(gap.nearest, (0, 0)), backoff, ties)
        label = (("tn", "fp"), ("fn", "tp"))[gap.space][prediction]
        counts[label] += 1
        counts["edge"] += gap.edge
        counts["tie"] += tied
        counts[source] += 1
        strata[source][label] += 1
    require(sum(counts[k] for k in ("tp", "fp", "fn", "tn")) == len(items)-cut, "test size")
    return dict(train=cut, test=len(items)-cut, edge=counts["edge"], contexts=len(wide),
                wide=counts["wide"], pair=counts["pair"], unseen=counts["unseen"],
                ties=counts["tie"], **measures(counts)), strata


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_text().splitlines()
    stages, summaries, subsets = [], [], []
    for mode in ("keep", "delete"):
        parsed = list(load(raw, mode == "keep"))
        if mode == "keep":
            require(parsed == list(parse(raw)), "retained loader mismatch")
        for language in "AB":
            names, lines = zip(*[(name, w) for lg, name, w in parsed if lg == language])
            stream = list(gaps(lines))
            size = sum(len(word) for words in lines for word in words)
            words = sum(map(len, lines))
            require(len(stream) == size-len(lines), "gap count")
            require(sum(g.space for g in stream) == words-len(lines), "space count")
            mid = len(stream)//2
            if mode == "keep":
                interior = [g for g in stream if not g.edge]
                for stage, items, by_gap, fallback, ties in [
                    ("blind", interior, False, False, False),
                    ("edges", stream, False, False, False),
                    ("gap_split", stream, True, False, False),
                    ("pair_fallback", stream, True, True, False),
                ]:
                    cut = mid if by_gap else sum(g.line < len(lines)//2 for g in items)
                    result, _ = evaluate(items, cut, fallback, ties)
                    stages.append(dict(language=language, stage=stage, **result))
            result, groups = evaluate(stream, mid, True, True)
            stages.append(dict(language=language, stage=mode, **result))
            first = stream[mid]
            summaries.append(dict(braces=mode, language=language, lines=len(lines), words=words,
                                  glyphs=size, gaps=len(stream), spaces=words-len(lines),
                                  last_train=names[stream[mid-1].line], first_test=names[first.line],
                                  offset=first.offset, **result))
            for source in ("wide", "pair", "unseen"):
                subsets.append(dict(braces=mode, language=language, source=source,
                                    test=groups[source].total(), **measures(groups[source])))
    write(out/"summary.csv", summaries)
    write(out/"stages.csv", stages)
    write(out/"sources.csv", subsets)


def test(mutate):
    toy = ["<f1v> $L=B", "<f1v.2,+P0> ab.{c}h<->d,[e:y].?"]
    keep = list(load(toy, True))[0][2]
    require(keep == [("a", "b"), ("ch",), ("d",), ("e",)], "tokenization")
    require(list(load(toy, False))[0][2][1] == ("h",), "brace deletion")
    items = list(gaps([keep, [("c",), ("d",)]]))
    require([g.space for g in items] == [False, True, True, True, True], "spaces")
    require(items[-1].context == (("c",), ("d",)) and items[-1].edge, "short line")
    require(decide((2, 0), (1, 1), True, True) == (not mutate, "pair", True), "fallback tie")
    require(decide((2, 1), (2, 5), True, True) == (False, "wide", False), "support three")
    require(decide((0, 0), (0, 0), True, True) == (False, "unseen", False), "missing pair")
    require(decide((2, 2), (4, 1), True, True) == (True, "wide", True), "wide tie")
    same = list(gaps([[("c",), ("d",)]]*5))
    stats, _ = evaluate(same, len(same)//2, True, True)
    require(stats["train"] == 2 and stats["tp"] == stats["pair"] == 3, "odd split")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
