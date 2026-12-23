"""Lull's table and figure headings, built from the source page, and the five word streams."""
import html.parser
import itertools
import os
import random
import re

PAGE = os.path.expanduser("~/Source/voynich-log/dl/t450_src/lullianarts_ars_magna_part5.html")
LETTERS = "bcdefghik"
COLUMNS = list(itertools.combinations(LETTERS, 3))
BCD = ("bcdt bctb bctc bctd bdtb bdtc bdtd btbc btbd btcd "
       "cdtb cdtc cdtd ctbc ctbd ctcd dtbc dtbd dtcd tbcd").split()
WORDS = 150000


class Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def page_cameras():
    parser = Text()
    parser.feed(open(PAGE, encoding="utf-8", errors="replace").read())
    text = re.sub(r"\s+", " ", "".join(parser.parts))
    return re.findall(r"Column bcd, camera (\w+)", text)


def relabel(cell, column):
    return tuple(cell.translate(str.maketrans("bcd", "".join(column))))


TABLE = [[relabel(cell, column) for cell in BCD] for column in COLUMNS]
HEADS = [tuple(column) for column in COLUMNS]


def platzek(column):
    elements = [(0, x) for x in column] + [(1, x) for x in column]
    cells = []
    for chosen in itertools.combinations(elements, 3):
        before = [x for side, x in chosen if side == 0]
        after = [x for side, x in chosen if side == 1]
        cells.append(tuple(before) + ("t",) + tuple(after))
    return cells


def table_facts():
    cameras = page_cameras()
    cells = [cell for column in TABLE for cell in column]
    bctb = ["".join(c) for c, col in zip(COLUMNS, TABLE) if tuple("bctb") in col]
    return [("cameras_on_page", len(cameras)), ("cameras", " ".join(cameras)),
            ("page_vs_bcd", " ".join(sorted(set(cameras) ^ set(BCD)))),
            ("builds_agree", sum(set(a) == set(platzek(c)) for a, c in zip(TABLE, COLUMNS))),
            ("columns", len(COLUMNS)), ("positions", len(cells)), ("distinct", len(set(cells))),
            ("bctb_columns", " ".join(bctb)),
            ("bcdt_columns", sum(tuple("bcdt") in col for col in TABLE))]


def streams(seed=450):
    cells = [cell for column in TABLE for cell in column]
    rng = random.Random(seed)
    by_column = []
    while len(by_column) < WORDS:
        by_column.extend(rng.choice(TABLE))
    rand_cell = random.Random(seed)
    rand_head = random.Random(seed)
    return {"TableSeq": [cells[i % len(cells)] for i in range(WORDS)],
            "TableCol": by_column[:WORDS],
            "TableRand": [rand_cell.choice(cells) for _ in range(WORDS)],
            "FigRot": [HEADS[i % len(HEADS)] for i in range(WORDS)],
            "FigRand": [rand_head.choice(HEADS) for _ in range(WORDS)]}
