"""T706: T595's A scribe tests the room before a join. Plan: results/t706/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t706_run.py REPO BIBLES WORK DL OUTDIR SLOTDL Q P SEED
OUTDIR takes the texts; the record goes to results/t706/runs."""
import json, os, sys, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t703_run as H3  # noqa: E402

H9, S, T448, RES = H3.H9, H3.S, H3.T448, H3.RES
ROOT = RES / "t706"
Q_SWAPS = (
    ("if count == n and not fuse: break\n", "if count >= n and not fuse: break\n"),
    ("if fuse:\n", "if fuse: fuse = HAND.join(cl + len(x) <= w * scale, count >= n)\n                if fuse:\n"))


class Hand(H3.Hand):
    """T703's hand; with q he does not run a unit onto a word when that would pass the margin."""

    def __init__(self, q, p, seed):
        super().__init__(p, seed)
        self.q, self.apart = q, False

    def join(self, fits, full):
        self.log["tried"] += 1
        if fits or not self.q:
            self.log["joined"] += 1
            return True
        self.log["refused"] += 1; self.log["extra words"] += full
        self.narrow, self.apart = False, True
        return False

    def wrote(self, page, para, line, word, fuse):
        super().wrote(page, para, line, word, fuse)
        if self.apart and word: self.log["refused, same line"] += 1
        self.apart = False


def main():
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve()
    q, p, seed = int(sys.argv[7]), int(sys.argv[8]), int(sys.argv[9])
    assert q in (0, 1) and p in (0, 1)
    name = f"q{q}_p{p * 100}_seed{seed}"
    out.mkdir(parents=True, exist_ok=True); (ROOT / "runs").mkdir(parents=True, exist_ok=True)
    if q: assert json.loads((ROOT / "controls.json").read_text())["pass"], "control-failed"
    record = ROOT / "runs" / f"{name}.json"
    t0 = time.time()
    hand = Hand(q, p, seed)
    H3.A_SWAPS = (*H3.A_SWAPS, *Q_SWAPS)
    make, V, dump, layout = H3.desk_a(out, hand)
    try: T, recovered, extra = make("A", seed)
    except (RuntimeError, ValueError) as e:
        record.write_text(json.dumps({"undecodable": str(e)}, indent=1) + "\n"); sys.exit(f"{name} {e}")
    stem = out / name
    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    x = {"q": q, "p": p, "seed": seed,
         "sha256": {e: H9.sha(Path(f"{stem}{e}")) for e in (".lines.jsonl", ".layout.json")},
         "recovered": recovered, **extra, "log": dict(hand.log), "finals": H9.finals(T, hand.marked),
         "words": sum(len(ln) for pg in T for para in pg for ln in para), "lines": sum(len(para) for pg in T for para in pg),
         "joined_over": len({k[:3] for k in hand.joined if hand.room[k[:3]] < 0}),
         **V.measure(T, "A")}
    x["sound"] = bool(S.sound(x))
    x["misses"] = T448.misses(x["t448"], json.loads((RES / "t595/runs_A.json").read_text())["voynich"]["t448"])
    import t695_run as D
    paragraphs, x["miscounted"] = D.stored(lambda path: Path(path).read_bytes(), str(stem))
    x["D"] = D.measure(paragraphs)
    x["split_ends"] = H3.split(D, paragraphs, T, hand)
    if not q and not p:
        x["identical"] = [Path(f"{stem}{e}").read_bytes() == (RES / f"t595/A_seed{seed}{e}").read_bytes()
                          for e in (".lines.jsonl", ".layout.json")]
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x, indent=1) + "\n")
    print(name, x.get("identical"), round(x["D"]["d"], 4), round(recovered, 4), x["sound"], x["misses"], x["log"],
          x["joined_over"], f"{x['seconds']}s", flush=True)
    assert not (q and x["joined_over"]), "a run-together word passed the margin"


if __name__ == "__main__":
    main()
