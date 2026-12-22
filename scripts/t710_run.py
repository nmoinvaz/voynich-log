"""T710: T595's pair closing its paragraphs at verse ends. Plan: results/t710/plan.md.
Usage: PYTHONHASHSEED=0 python -P -s -B t710_run.py REPO BIBLES WORK DL OUTDIR SLOTDL a|b0|b|r A|B SEED
OUTDIR takes the texts; the record goes to results/t710/runs."""
import importlib.util, json, os, sys, time
from pathlib import Path
from statistics import fmean
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t699_run as H9  # noqa: E402
import t710_cut as C  # noqa: E402

S, T448, RES = H9.S, H9.T448, H9.S.RES
ROOT = RES / "t710"
A_CUT = (
    ("lines, cur, cl, count = [], [], 0, 0\n", "lines, cur, cl, count = [], [], 0, 0; CUT.start(i, units)\n"),
    ("if count == n and not fuse: break\n", "if CUT.stop(i, count == n and not fuse): break\n"))
B_CUT = (
    ("lines, cur, size, half, cl, count, down = [], [], [], [], 0, 0, False\n",
     "lines, cur, size, half, cl, count, down = [], [], [], [], 0, 0, False; CUT.start(i, units)\n"),
    ("if count >= n and not down: break\n", "if CUT.stop(i, count >= n and not down): break\n"))


def desk_a(out, cut):
    made = S.desk_a(out)
    if cut:
        import t521_nearest_spelling as near
        import t585_predict_mi as P
        assert P.F.place is near.place
        P.F.place = H9.patched(near.place, A_CUT, {**vars(near), "CUT": cut})
    return made


def desk_b(out, cut):
    made = S.desk_b(out)
    if cut:
        import t580_soft_cap_run_on as R
        spec = importlib.util.spec_from_file_location("t579_unpatched", HERE / "t579_tables_lift_cap.py")
        fresh = importlib.util.module_from_spec(spec); spec.loader.exec_module(fresh)
        plain = R.compiled

        def compiled(fn, swaps, space):
            if fn is not fresh.place: return plain(fn, swaps, space)
            space["CUT"] = cut
            H9.patched(fn, (*swaps, *B_CUT), space)

        R.compiled, R.E.place = compiled, fresh.place
        R.E.place = R.patched()
        R.compiled = plain
    return made


def closing(cut, T):
    """How the paragraphs closed: where, how far from T595's place, and what the last unit held."""
    log, units = cut.log, cut.units
    assert len(log) == sum(len(page) for page in T), "the patched loop did not write this text"
    assert all(end in cut.ends for _, _, end in log)
    return dict(paragraphs=len(log), moved=fmean(abs(end - target) for _, target, end in log),
                later=sum(end > target for _, target, end in log), earlier=sum(end < target for _, target, end in log),
                crossing=sum(cut.ends[end] for _, _, end in log),
                last_letters=fmean(len(units[end - 1]) for _, _, end in log),
                all_letters=fmean(map(len, units[:log[-1][2]])), units=log[-1][2])


def main():
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, arm, L, seed = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8], int(sys.argv[9])
    assert arm in ("a", "b0", "b", "r") and L in "AB"
    name = f"{arm}_{L}_seed{seed}"
    out.mkdir(parents=True, exist_ok=True); (ROOT / "runs").mkdir(parents=True, exist_ok=True)
    if arm in ("b", "r"): assert json.loads((ROOT / "controls.json").read_text())["pass"], "control-failed"
    record = ROOT / "runs" / f"{name}.json"
    t0, cut = time.time(), None
    if arm in ("b", "r"):
        import t461_naibbe_state as N0
        found, shuffle = C.verses(sys.argv[2]), f"places {seed}" if arm == "r" else None
        cut = C.Cut(lambda units: C.unit_ends(found, N0.cipher.clean_line, units, shuffle))
    elif arm == "b0": cut = C.Cut()
    make, V, dump, layout = {"A": desk_a, "B": desk_b}[L](out, cut)
    V.voynich(L)
    home = os.getpid()
    try: T, recovered, extra = make(L, seed)
    except (RuntimeError, ValueError) as e:
        if os.getpid() != home: os._exit(1)
        record.write_text(json.dumps({"undecodable": str(e)}, indent=1) + "\n"); sys.exit(f"{name} {e}")
    finally:
        if os.getpid() != home: os._exit(1)
    stem = out / name
    Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
    x = {"arm": arm, "section": L, "seed": seed,
         "sha256": {e: H9.sha(Path(f"{stem}{e}")) for e in (".lines.jsonl", ".layout.json")},
         "identical": [Path(f"{stem}{e}").read_bytes() == (RES / f"t595/{L}_seed{seed}{e}").read_bytes()
                       for e in (".lines.jsonl", ".layout.json")],
         "recovered": recovered, **extra,
         "words": sum(len(ln) for pg in T for para in pg for ln in para),
         "lines": sum(len(para) for pg in T for para in pg), "paragraphs": sum(len(pg) for pg in T),
         **V.measure(T, L)}
    if cut: x["closing"] = closing(cut, T)
    x["sound"] = bool(S.sound(x))
    import t695_run as D
    paragraphs, x["miscounted"] = D.stored(lambda path: Path(path).read_bytes(), str(stem))
    x["D"] = D.measure(paragraphs)
    x["seconds"] = round(time.time() - t0)
    record.write_text(json.dumps(x, indent=1) + "\n")
    print(name, x["identical"], round(x["D"]["final"][0], 4), round(recovered, 4), x["sound"], x["words"],
          x["paragraphs"], x.get("closing"), f"{x['seconds']}s", flush=True)


if __name__ == "__main__":
    main()
