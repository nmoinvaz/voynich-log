"""T616: T595's pair with the first word of a line spelled three other ways. Plan: results/t616/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t616_line_start.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B controls|write"""
import collections, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t595_two_scribes as S  # noqa: E402
import t461_naibbe_state as N  # noqa: E402
import t448_abbreviated_latin as T448  # noqa: E402

VARIANTS, SEEDS = ("v0", "v1", "v2", "v1c"), range(1040, 1045)
ENDING = "y"
MODE = {"v": "v0"}
CALLS = collections.Counter()


def install():
    plain = N.Scribe.word

    def word(self, unit, last):
        # only the placement scribe keeps a page memory, and only a line start gives it no glyph
        if last is not None or not hasattr(self, "hist"): return plain(self, unit, last)
        CALLS["line start"] += 1
        if MODE["v"] == "v2": return plain(self, unit, ENDING)
        if MODE["v"] == "v1c":
            hist, self.hist = self.hist, None
            try: return plain(self, unit, None)
            finally: self.hist = hist
        return plain(self, unit, None)

    N.Scribe.word = word


def lines(T): return sum(len(para) for pg in T for para in pg)


def generate(make, variant, L, seed):
    MODE["v"] = variant; CALLS.clear()
    T, recovered, extra = make(L, seed)
    return T, recovered, {**extra, "line_start_calls": CALLS["line start"], "lines": lines(T)}


def sound(x): return S.sound(x) and x["line_start_calls"] == x["lines"]


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, L, stage = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8]
    (out / "arms").mkdir(parents=True, exist_ok=True)
    make, V, dump, layout = {"A": S.desk_a, "B": S.desk_b}[L](out)
    install()

    if stage == "controls":
        T, recovered, extra = generate(make, "v0", L, 980)
        ref = f"t595/{L}_seed980"
        x = {"reference": ref, "identical": [dump(T) == (S.RES / f"{ref}.lines.jsonl").read_text(),
                                             layout(T) == (S.RES / f"{ref}.layout.json").read_text()], "recovered": recovered, **extra}
        x["pass"] = all(x["identical"]) and sound(x)
        (out / f"control_{L}.json").write_text(json.dumps(x, indent=1) + "\n")
        print(L, x["identical"], recovered, x["line_start_calls"], x["lines"], x["pass"])
        if not x["pass"]: sys.exit("control-failed")

    elif stage == "write":
        assert all(json.loads((out / f"control_{s}.json").read_text())["pass"] for s in "AB")
        runs = {"voynich": V.voynich(L)}
        for seed in SEEDS:
            for variant in VARIANTS:
                key = f"{variant}_seed{seed}"
                try: T, recovered, extra = generate(make, variant, L, seed)
                except (RuntimeError, ValueError) as e: runs[key] = {"undecodable": str(e)}
                else:
                    (out / variant).mkdir(exist_ok=True)
                    stem = out / variant / f"{L}_seed{seed}"
                    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
                    x = V.measure(T, L)
                    x["misses"] = T448.misses(x["t448"], runs["voynich"]["t448"])
                    runs[key] = {**x, "recovered": recovered, **extra}
                    runs[key]["sound"] = sound(runs[key])
                (out / f"runs_{L}.json").write_text(json.dumps(runs, indent=1) + "\n")
                x = runs[key]
                print(key, x.get("undecodable") or (round(x["recovered"], 4), x["sound"], round(x["gates"]["edge"], 3),
                      round(x["t448"]["types"]), round(x["gates"]["single"], 3), x["misses"]), flush=True)
