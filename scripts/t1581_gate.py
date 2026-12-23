"""Pooled pass against T652's candidate table: python3 t1581_gate.py REPO DATA [name=value ...]"""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1581_clean as clean
import t1581_parse as parse

FIELDS = ("physical", "first", "later", "marked", "guessed", "empty")


def published(repo):
    out = {}
    with open(os.path.join(repo, "results", "t652", "candidates.md"), encoding="utf-8") as f:
        for row in f:
            m = re.match(r"\| (\w+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| [\d.]+% \| "
                         r"(\d+) \|$", row.strip())
            if m:
                out[m[1]] = dict(zip(FIELDS, map(int, m.groups()[1:])))
    return out


def options(args):
    opt = clean.DEFAULT
    for a in args:
        name, value = a.split("=")
        opt = opt._replace(**{name: {"True": True, "False": False}.get(value, value)})
    return opt


def run(repo, data, opt):
    blocks = parse.load(repo, data, opt.split)
    want, rows = published(repo), []
    for wid in parse.SCREEN:
        voc = None
        if wid[0] not in clean.EXPLICIT_ONLY:
            voc = clean.vocabulary(blocks, clean.pool_ids(wid, opt, parse.ADMITTED), opt)
        got = clean.screen(wid, blocks[wid], voc, opt)
        rows.append((wid, {k: got[k] for k in FIELDS}, want[wid]))
    return blocks, rows


if __name__ == "__main__":
    repo, data = sys.argv[1], sys.argv[2]
    _, rows = run(repo, data, options(sys.argv[3:]))
    misses = 0
    for wid, got, want in rows:
        diff = {k: (got[k], want[k]) for k in FIELDS if got[k] != want[k]}
        misses += len(diff)
        if diff:
            print(wid, diff)
    print("misses", misses, "of", len(rows) * len(FIELDS))
    print("selected later", sum(g["later"] for w, g, _ in rows if w in parse.ADMITTED))
