"""T1750: revert one reviewed convention at a time to the blind reading and report the effect."""
import csv
import t1750_recount as B
import t1750_reviewed as V

def run(load=V.voynich, latin=V.pliny, cipher="reviewed", screen=V.screen, plant=V.plant):
    paras, words, flags, types, pos = load(), latin(), [], [], []
    for lg, off in (("A", 80000), ("B", 100000)):
        for seed in (1, 2):
            if cipher == "reviewed":
                text = B.pour(paras[lg], V.cipher(V.groups(paras[lg]), words, seed), off)
            else:
                text = B.verbose(B.pour(paras[lg], words, off), B.merges(paras[lg]), seed)
            n, f, _ = screen(text)
            types.append(n); flags.append(len(f))
        hit = 0
        for seed in (21, 22, 23):
            text, nulls = plant(paras[lg], seed)
            hit += sum(t in nulls for t in screen(text)[1])
        pos.append(hit)
    tokens = [sum(len(l) for p in paras[lg] for l in p) for lg in "AB"]
    return ["/".join(map(str, x)) for x in (tokens, [len(words)], types, flags, pos)]

ROWS = [
    ("none (reviewed convention)", {}, ""),
    ("loader: drop any word with a non-letter; @ and page change start a paragraph; <$> ignored", {"load": B.voynich}, ""),
    ("Latin: bibl and head dropped; j->i and v->u", {"latin": B.pliny}, ""),
    ("cipher: merge ties take the larger pair; units and letters ranked in first-seen order; letters counted over all Latin", {"cipher": "blind"}, ""),
    ("screen: smoothing cells are the values seen in the table; unseen condition takes the marginal", {"screen": B.screen}, ""),
    ("planting: gaps filled from the last backwards", {"plant": B.plant}, ""),
]
with open(V.OUT / "unstated.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["step taken from the reviewed code (row reverts it to the blind reading)", "tokens A/B", "Latin words",
                "types A1/A2/B1/B2", "verbose flags A1/A2/B1/B2", "planted flagged A/B"])
    for name, kw, _ in ROWS:
        row = [name] + run(**kw)
        print(row, flush=True)
        w.writerow(row)
    w.writerow(["Latin shorter than the offsets: positions wrap (same in the blind pass)", "", "", "", "", ""])
