"""T1254: compare the T494 replay in results/t1254/replay with results/t494. Writes compare.md and replay/texts.sha256.
Usage (from the worktree root): t1254_compare.py REPO BIBLES scripts DL SCRATCH   (SCRATCH: an empty folder for the merged report)"""
import collections, hashlib, json, os, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t494_split_tolerance as M  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OLD, NEW = ROOT / "results/t494", ROOT / "results/t1254/replay"
KINDS = ("count", "shift", "mix")
SOURCES = ("own", "poured", "planted", "timm", "voynich")


def key(r): return r["kind"], r["k"], r["level"], r["layout"], r["n"]


def rows(path): return {key(json.loads(l)): l for l in open(path)} if path.exists() else {}


def det(r): return sum(d["det"] for d in r["draws"])


def numbers(od):
    """Every number F793 and t494.md take from the control and part B rows, computed by T494's own functions."""
    M.OD = od
    c = M.control_report(); out = {f"control: {k}": v for k, v in c.items()}
    ms = M.load(od / "measure.jsonl")
    own = next(r for r in ms if r["src"] == "own")
    groups = [("Naibbe, T423's run", [dict(stats=s["stats"]) for s in own["seeds"]])]
    groups += [(f"Naibbe poured {ly}", [r for r in ms if r["src"] == "poured" and r["layout"] == ly]) for ly in "AB"]
    groups += [(f"planted n={n} {ly}", [r for r in ms if r["src"] == "planted" and r["n"] == n and r["layout"] == ly]) for n in M.PLANT_N for ly in "AB"]
    for name, rs in groups:
        e = M.seg_error(rs)
        for k in ("n", "unit", "count", "shift", "word", "m", "sym"): out[f"{name}: {k}"] = e[k]
    pl = [M.seg_error([r for r in ms if r["src"] == "planted" and r["n"] == n and r["layout"] == ly and r["level"] == lv])["unit"]
          for n in M.PLANT_N for ly in "AB" for lv in M.LEVELS]
    out["planted error, lowest cell"], out["planted error, highest cell"] = min(pl), max(pl)
    for r in ms:
        if r["src"] in ("own", "timm", "voynich"):
            name = {"own": "Naibbe", "timm": "Timm", "voynich": f"Voynich {r.get('layout')}"}[r["src"]]
            for k, v in r["pairs"].items(): out[f"disagreement {name}: {k}"] = v
            out[f"disagreement {name}: floor d/2"] = r["pairs"]["d_mean"] / 2
    d = out["disagreement Naibbe: d_mean"] * 100
    out["ratio, count error / disagreement"] = out["Naibbe, T423's run: count"] / d
    out["ratio, unit error / disagreement"] = out["Naibbe, T423's run: unit"] / d
    out["mix count share m, layout A"], out["mix count share m, layout B"] = M.pooled_m("A"), M.pooled_m("B")
    return out


def fmt(v): return f"{v:.4g}" if isinstance(v, float) else str(v)


def main():
    scratch = Path(sys.argv[5]).resolve(); md, bad = [], []

    md += ["## Files", "", "| File | Old bytes | Replay bytes | Result |", "|---|---:|---:|---|"]
    for name in ("control.jsonl", "measure.jsonl", "measure_poured.jsonl", "grid_none.jsonl", "grid_mix.jsonl"):
        same = (OLD / name).read_bytes() == (NEW / name).read_bytes()
        md.append(f"| {name} | {(OLD / name).stat().st_size} | {(NEW / name).stat().st_size} | {'byte-identical' if same else 'DIFFERS'} |")
        if not same: bad.append(name)

    md += ["", "## Grid rows", "", "| Kind | Rows fully replayed | byte-identical | Rows at draw 0 | draw 0 equal |", "|---|---:|---:|---:|---:|"]
    new = {}
    for kind in KINDS:
        old = rows(OLD / f"grid_{kind}.jsonl"); full = rows(NEW / f"grid_{kind}.jsonl"); d0 = rows(NEW / f"grid_{kind}_draw0.jsonl")
        assert not set(full) & set(d0) and set(full) | set(d0) == set(old), kind
        nf = sum(full[k] == old[k] for k in full); n0 = 0
        for k, l in d0.items():
            a, b = json.loads(l), json.loads(old[k]); assert len(a["draws"]) == 1
            n0 += a["draws"][0] == b["draws"][0]
        new.update({k: json.loads(l) for k, l in full.items()})
        md.append(f"| {kind} | {len(full)} | {nf} | {len(d0)} | {n0} |")
        if nf != len(full) or n0 != len(d0): bad.append(f"grid_{kind} rows")
    for name, l in rows(NEW / "grid_none.jsonl").items(): new[("none",) + name[1:]] = json.loads(l)

    a, b = numbers(OLD), numbers(NEW)
    md += ["", "## Control and part B numbers", "", "| Number | T494 | Replay | Equal |", "|---|---:|---:|---|"]
    for k in a:
        md.append(f"| {k} | {fmt(a[k])} | {fmt(b[k])} | {'yes' if a[k] == b[k] else 'NO'} |")
        if a[k] != b[k]: bad.append(k)

    old_rows = [json.loads(l) for k in KINDS for l in open(OLD / f"grid_{k}.jsonl")]
    md += ["", "## Tolerance (from replayed rows only)", "", "| Error kind | Restart | T494 k* | Replay k* | T494 first fail | Replay first fail |", "|---|---|---:|---:|---:|---:|"]
    for kind, lv in [("mix", lv) for lv in M.LEVELS] + [("count", "paragraph"), ("count", "page")]:
        o, n = M.tolerance(old_rows, kind, lv), M.tolerance(list(new.values()), kind, lv)
        md.append(f"| {kind} | {lv} | {o[0]} | {n[0]} | {o[1] or '>20'} | {n[1] or '>20'} |")
        if o != n: bad.append(f"k* {kind} {lv}")

    old_all = {key(r): r for r in old_rows}
    old_all.update({("none",) + key(r)[1:]: r for r in (json.loads(l) for l in open(OLD / "grid_none.jsonl"))})
    md += ["", "## Planted cycles found, of 20 (T494 / replay; `d0` = only draw 0 replayed)", "",
           "| Error kind | Restart | Layout | n | k=0 | k=2 | k=5 | k=10 | k=20 |", "|---|---|---|---:|---|---|---|---|---|"]
    for kind in KINDS:
        for lv in M.LEVELS:
            for ly in "AB":
                for n in M.PLANT_N:
                    cells = []
                    for k in (0,) + M.KS:
                        kk = ("none" if k == 0 else kind, k, lv, ly, n)
                        cells.append(f"{det(old_all[kk])} / {det(new[kk]) if kk in new else 'd0'}")
                        if kk in new and det(old_all[kk]) != det(new[kk]): bad.append(f"count {kk}")
                    md.append(f"| {kind} | {lv} | {ly} | {n} | " + " | ".join(cells) + " |")

    md += ["", "## Pooled detection (160 draws; fully replayed rows only)", "", "| Error kind | Restart | k | T494 | Replay |", "|---|---|---:|---:|---:|"]
    for kind in KINDS:
        for lv in M.LEVELS:
            for k in M.KS:
                rs = [r for kk, r in new.items() if kk[:3] == (kind, k, lv)]
                if len(rs) < 8: continue
                o, n = M.rate(r for kk, r in old_all.items() if kk[:3] == (kind, k, lv)), M.rate(rs)
                md.append(f"| {kind} | {lv} | {k} | {o:.4f} | {n:.4f} |")
                if o != n: bad.append(f"pooled {kind} {lv} {k}")

    # T494's report over the replayed rows, old rows filling the cells replayed only at draw 0
    mg = scratch / "t494"; mg.mkdir(parents=True)
    (scratch / "t472").symlink_to(ROOT / "results/t472")
    for name in ("control.jsonl", "measure.jsonl", "measure_poured.jsonl", "grid_none.jsonl"): shutil.copy(NEW / name, mg / name)
    for kind in KINDS:
        full = rows(NEW / f"grid_{kind}.jsonl")
        (mg / f"grid_{kind}.jsonl").write_text("".join(full.get(k, l) for k, l in rows(OLD / f"grid_{kind}.jsonl").items()))
    out = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/t494_split_tolerance.py"), *sys.argv[1:5], str(mg), "1", "report"],
                         capture_output=True, text=True, check=True).stdout
    (NEW / "report.log").write_text(out)
    for name in ("t494.md", "t494_tolerance.svg"): shutil.copy(mg / name, NEW / name)
    md += ["", "## Report on merged rows (secondary)", "", "| File | Result |", "|---|---|"]
    for name in ("t494.md", "t494_tolerance.svg", "report.log"):
        md.append(f"| {name} | {'byte-identical' if (OLD / name).read_bytes() == (NEW / name).read_bytes() else 'DIFFERS'} |")

    big = sorted(p for p in NEW.iterdir() if p.stat().st_size > 100_000)
    (NEW / "texts.sha256").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT)}\n" for p in big))
    md += ["", "## Files over 100 kB (not committed)", "", "| File | sha256 equals the committed T494 copy |", "|---|---|"]
    for p in big:
        q = OLD / p.name
        md.append(f"| {p.name} | {'yes' if q.read_bytes() == p.read_bytes() else 'no'} |")

    md += ["", f"Decisive mismatches: {bad if bad else 'none'}."]
    (NEW.parent / "compare.md").write_text("\n".join(md) + "\n")
    print(f"mismatches: {len(bad)}", *bad[:20], sep="\n")


if __name__ == "__main__":
    main()
