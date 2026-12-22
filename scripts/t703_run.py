"""T703: T699's margin habit on fresh B seeds and on T595's A scribe. Plan: results/t703/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t703_run.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B P SEED
OUTDIR takes the texts; the record goes to results/t703/runs."""
import json, os, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t699_run as H9  # noqa: E402

S, T448, RES = H9.S, H9.T448, H9.S.RES
ROOT = RES / "t703"
A_SWAPS = (
    ("x = N.glyphs(sc.word(u, last))\n", "x = HAND.unit(sc, u, last, fuse)\n"),
    ("if cur and cl + len(x) > w * scale:\n",
     "if cur and cl + len(x) > w * scale: x = HAND.squeeze(sc, u, last, x, w * scale - cl)\n"
     "                    if cur and cl + len(x) > w * scale:\n"),
    ("lines.append(cur); cur, cl = [], 0\n",
     "HAND.end(len(T), len(pg), len(lines), w * scale - cl); lines.append(cur); cur, cl = [], 0\n"),
    ("sc.hist.append(x)\n", "sc.hist.append(x); HAND.wrote(len(T), len(pg), len(lines), len(cur) - 1, fuse)\n"),
    ("lines.append(cur); pg.append(lines)\n",
     "HAND.end(len(T), len(pg), len(lines), w * scale - cl); lines.append(cur); pg.append(lines)\n"))


class Hand(H9.Hand):
    """T699's hand, also noting each line's room left and which words were run together."""

    def __init__(self, p, seed):
        super().__init__(p, seed)
        self.room, self.joined = {}, set()

    def end(self, page, para, line, room): self.room[page, para, line] = room

    def wrote(self, page, para, line, word, fuse):
        self.mark(page, para, line, word)
        if fuse: self.joined.add((page, para, line, word))


def desk_a(out, hand):
    make, V, dump, layout = S.desk_a(out)
    import t521_nearest_spelling as near
    import t525_table_nearest as table
    import t585_predict_mi as P
    assert P.F.place is near.place
    H9.N, H9.H = table.N, table
    H9.hook()
    P.F.place = H9.patched(near.place, A_SWAPS, {**vars(near), "HAND": hand})
    V.voynich("A")
    return make, V, dump, layout


def room_bin(room): return "below 0" if room < 0 else "0 to 2" if room < 2 else "2 to 4" if room < 4 else "4 or more"


def split(D, paragraphs, T, hand):
    """D terms of T667's lines by how each line ended; groups are [lines, sum of terms]."""
    ids = [(p, q, r, len(line) - 1) for p, page in enumerate(T) for q, para in enumerate(page) for r, line in enumerate(para)]
    kept, at = [], 0
    for page, block, vocab in D.blocks(paragraphs):
        flags = [D.lines.boundary(block, i, vocab) for i in range(len(block))]
        for i, (_, words) in enumerate(block):
            key = ids[at]; at += 1
            if flags[i][1]: words = words[1:]
            ends = i + 1 == len(block)
            if not words or not words[-1] or (not ends and flags[i + 1][1]): continue
            sizes = tuple(len(D.glyphs(w)) for w in words if w)
            if len(sizes) >= 4: kept.append((key, sizes, ends))
    assert at == len(ids)
    rows, terminal, _ = D.lines.collect(D.blocks(paragraphs), False)
    assert [x[1] for x in rows] == [s for _, s, e in kept if not e]
    assert [x[1] for x in terminal] == [s for _, s, e in kept if e]
    scale = D.pstdev(x for r in rows for x in r[1])
    groups = {}
    for key, sizes, ends in kept:
        name = "paragraph end" if ends else f"{room_bin(hand.room[key[:3]])}|{'joined' if key in hand.joined else 'one unit'}"
        g = groups.setdefault(name, [0, 0.0])
        g[0] += 1; g[1] += D.old.d(sizes, scale)
    return groups


def main():
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, p, seed = Path(sys.argv[5]).resolve(), sys.argv[7], float(sys.argv[8]), int(sys.argv[9])
    name = f"{L}_p{round(p * 100)}_seed{seed}"
    out.mkdir(parents=True, exist_ok=True); (ROOT / "runs").mkdir(parents=True, exist_ok=True)
    if p and not (L == "B" and seed == 980):  # seed 980 of B is itself a control
        assert json.loads((ROOT / "controls.json").read_text())["pass"], "control-failed"
    record = ROOT / "runs" / f"{name}.json"
    t0 = time.time()
    hand = Hand(p, seed)
    make, V, dump, layout = (desk_a if L == "A" else H9.desk)(out, hand)
    try: T, recovered, extra = make(L, seed)
    except (RuntimeError, ValueError) as e:
        record.write_text(json.dumps({"undecodable": str(e)}, indent=1) + "\n"); sys.exit(f"{name} {e}")
    stem = out / name
    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    x = {"section": L, "p": p, "seed": seed, "sha256": {e: H9.sha(Path(f"{stem}{e}")) for e in (".lines.jsonl", ".layout.json")},
         "recovered": recovered, **extra, "log": dict(hand.log), "finals": H9.finals(T, hand.marked),
         "words": sum(len(ln) for pg in T for para in pg for ln in para), "lines": sum(len(para) for pg in T for para in pg),
         **V.measure(T, L)}
    x["sound"] = bool(S.sound(x))
    x["misses"] = T448.misses(x["t448"], json.loads((RES / f"t595/runs_{L}.json").read_text())["voynich"]["t448"])
    import t695_run as D
    paragraphs, x["miscounted"] = D.stored(lambda path: Path(path).read_bytes(), str(stem))
    x["D"] = D.measure(paragraphs)
    if L == "A": x["split_ends"] = split(D, paragraphs, T, hand)
    if not p and seed in S.SEEDS:
        x["identical"] = [Path(f"{stem}{e}").read_bytes() == (RES / f"t595/{L}_seed{seed}{e}").read_bytes()
                          for e in (".lines.jsonl", ".layout.json")]
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x, indent=1) + "\n")
    print(name, x.get("identical"), round(x["D"]["d"], 4), round(recovered, 4), x["sound"], x["misses"], x["log"],
          x["finals"], f"{x['seconds']}s", flush=True)


if __name__ == "__main__":
    main()
