"""T696: rerun two of T618's arm cells and the true-splits control, then compare with results/t618/arms.jsonl.
Usage (VOYNICH_ANNEAL, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001 set): run.py REPO BIBLES DL OUTDIR WORKERS"""
import hashlib, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

repo, bib, dl, od, workers = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve(), int(sys.argv[5])
sys.path.insert(0, str(repo / "scripts"))
import mx  # noqa: E402
import t423_halves_solve as H  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t618_solve as X  # noqa: E402

S = C.S
CELLS = [("t580", "L", 1), ("t535", "La", 1)]
TOLD = {"new": "d8fc1fab54e88bfd7429f541286727ac1ae4538044e3634479df275f75956154"}


def compare(rows, stored):
    md = ["# T696: T618 cells rerun on dh170\n", "| Cell | Field | T618 | T696 | Equal | Equal as printed in t618.md |", "|---|---|---:|---:|---|---|"]
    ok = True
    for r in rows:
        s = next(x for x in stored if (x["text"], x["arm"], x["seed"]) == (r["text"], r["arm"], r["seed"]))
        for k, places in (("acc", 3), ("score", 4)):
            same = r[k] == s[k]; ok &= same
            md.append(f"| {r['text']} {r['arm']} seed {r['seed']} | {k} | {s[k]!r} | {r[k]!r} | {'yes' if same else 'NO'} | {'yes' if round(r[k], places) == round(s[k], places) else 'NO'} |")
    md += ["\n## Other fields\n", "| Cell | Field | T618 | T696 | Equal |", "|---|---|---:|---:|---|"]
    for r in rows:
        s = next(x for x in stored if (x["text"], x["arm"], x["seed"]) == (r["text"], r["arm"], r["seed"]))
        for k in s:
            if k in ("acc", "score", "text", "arm", "seed", "seconds"): continue
            md.append(f"| {r['text']} {r['arm']} seed {r['seed']} | {k} | {s[k]!r} | {r[k]!r} | {'yes' if r[k] == s[k] else 'NO'} |")
        md.append(f"| {r['text']} {r['arm']} seed {r['seed']} | seconds | {s['seconds']:.0f} | {r['seconds']:.0f} | |")
    return ok, md


if __name__ == "__main__":
    S.MOVES, S.RESTARTS = 1000000, 128
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    assert S.RUST, "set VOYNICH_ANNEAL"
    assert os.environ.get("VOYNICH_ORDER") == "5" and os.environ.get("VOYNICH_INIT_NOISE") == "0.001"
    sha = hashlib.sha256(Path(S.RUST).read_bytes()).hexdigest()
    with ProcessPoolExecutor(workers, initializer=H.init, initargs=(H.ARGS, S.MOVES, S.RESTARTS)) as ex:
        ctl = ex.submit(X.control_job, ("true", None, str(od)))
        futs = [ex.submit(X.job, c) for c in CELLS]
        rows_ctl = ctl.result()
        (od / "control.json").write_text(json.dumps(dict(binary=sha, told=TOLD["new"], same_binary=sha == TOLD["new"], controls=rows_ctl), indent=1) + "\n")
        print("control", rows_ctl, "binary", sha, flush=True)
        rows = [f.result() for f in futs]
    (od / "arms.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    ok, md = compare(rows, [json.loads(l) for l in (repo / "results/t618/arms.jsonl").read_text().splitlines()])
    md.insert(1, f"Verdict: {'reproduced' if ok else 'not reproduced'}. Control passed: {all(c['passed'] for c in rows_ctl)}. Binary sha256 {sha} against T618's {TOLD['new']}: {'same' if sha == TOLD['new'] else 'different'}.\n")
    (od / "compare.md").write_text("\n".join(md) + "\n"); print("\n".join(md[:4]))
