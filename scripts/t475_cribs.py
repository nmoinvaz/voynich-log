"""T475: religious and formula cribs under the word-halves model. T363's rule with T423's mdl units (T538's settings) in place of the
square table; see results/t475/plan.md for every choice.
Phases: prepare (places, consistency, decoy picks, unit-stream hashes; no solves), control (invocation planted at 9 page starts of
Naibbe-coded Latin, true and scrambled), voynich (only if the control passed), rerun (a seeded sample of solves repeated under another
PYTHONHASHSEED, compared byte for byte), replicate (fresh seeds for each group with a hit), report.
Usage: t475_cribs.py REPO BIBLES WORK DL OUTDIR WORKERS [prepare|control|voynich|rerun|replicate|report] [MOVES [RESTARTS]]"""
import collections, hashlib, json, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t475_lib as L  # noqa: E402

NDECOY, MINDECOY, ZBAR, NPLANT, NPAGES, NRERUN, SEED = 30, 8, 3.5, 9, 92, (8, 16), 475
ARGS = None


def keyof(r): return (r["phase"], r["group"], r["variant"], r["at"], r["role"], r.get("rep", ""))


def stream_of(spec):
    if spec["phase"] == "control":
        plants = [(p, L.letters(L.PLANT)) for p in spec["plants"]]
        s = L.naibbe(0, plants); return s["seq"]
    return L.voynich(spec["group"].split("|")[0])["seq"]


def job(spec):
    seq = stream_of(spec); lets = spec["lets"]
    r = L.pinned_solve(seq, spec["at"], lets, spec["lang"], f"{spec['phase']}-{spec['group']}-{spec['variant']}-{spec['at']}{spec.get('rep', '')}")
    if spec["role"] == "decoy": r.pop("text", None)
    return {k: spec[k] for k in ("phase", "group", "variant", "at", "role", "label", "crib", "lang") + (("rep",) if "rep" in spec else ())} | r


def init(args, moves, restarts):
    global ARGS
    ARGS = args; L.init(*args, moves, restarts)


def decoy_picks(seq, cands, at_of, lets, lang, rnd_label):
    """Up to NDECOY places from cands whose pins are consistent (at most one type with two letters), drawn with a seeded sample."""
    lm = L.lm_for(lang); ok = [i for i in cands if L.fix(seq, at_of(i), lets, lm)[1] <= 1]
    return sorted(random.Random(f"{SEED}-decoys-{rnd_label}").sample(ok, min(NDECOY, len(ok)))), len(ok)


def control_specs():
    plants = sorted(random.Random(f"{SEED}-plantpages").sample(range(NPAGES), NPLANT)); lets0 = L.letters(L.PLANT); out, info = [], {}
    nb = L.naibbe(0, [(p, lets0) for p in plants]); seq, starts = nb["seq"], nb["starts"]
    info["plants"] = plants; info["tokens"] = len(seq); info["types"] = nb["types"]; info["sha"] = hashlib.sha256(json.dumps(seq).encode()).hexdigest()[:16]
    for variant, lets in (("true", lets0), ("scrambled", L.scrambled(lets0, 0))):
        cands = [p for p in range(len(starts)) if p not in plants]; picks, nok = decoy_picks(seq, cands, lambda i: starts[i], lets, "Latin", f"control-{variant}")
        info[variant] = dict(lets=lets, consistent_pool=nok, decoys=picks)
        base = dict(phase="control", group="Naibbe", variant=variant, crib=L.PLANT, lang="Latin", lets=lets, plants=plants)
        out += [dict(base, at=starts[p], role="test", label=f"page {p}") for p in plants] + [dict(base, at=starts[p], role="decoy", label=f"page {p}") for p in picks]
    return out, info


def voynich_specs():
    out, info = [], {}
    for layout in "AB":
        v = L.voynich(layout); op, cl = L.places(v["paras"]); seq = v["seq"]; info[layout] = dict(tokens=len(seq), types=v["types"], paragraphs=len(v["paras"]), sha=hashlib.sha256(json.dumps(seq).encode()).hexdigest()[:16])
        for crib, (lang, kind) in L.CRIBS.items():
            lets = L.letters(crib); n = len(lets); lm = L.lm_for(lang); tp = op if kind == "open" else cl
            at = lambda i: v["starts"][i] if kind == "open" else v["ends"][i] - n
            group = f"{layout}|{crib}"; base = dict(phase="voynich", group=group, variant="true", crib=crib, lang=lang, lets=lets)
            tests = [dict(base, at=at(i), role="test", label=f"{v['paras'][i]['page']} {v['paras'][i]['sec']}", paralen=v["ends"][i] - v["starts"][i]) for i in tp]
            good = [t for t in tests if L.fix(seq, t["at"], lets, lm)[1] <= 1]
            cands = [i for i in range(len(v["paras"])) if i not in tp and v["ends"][i] - v["starts"][i] >= max(10, n)]
            picks, nok = decoy_picks(seq, cands, at, lets, lang, f"{layout}-{crib}") if good else ([], 0)
            info[f"{layout}|{crib}"] = dict(kind=kind, tests=len(tests), consistent_tests=len(good), pins=[len(L.fix(seq, t["at"], lets, lm)[0]) for t in tests],
                                           consistent_pool=nok, decoys=len(picks))
            out += tests + [dict(base, at=at(i), role="decoy", label=f"{v['paras'][i]['page']} {v['paras'][i]['sec']}") for i in picks]
    return out, info


def write_specs(od):
    cs, ci = control_specs(); vs, vi = voynich_specs()
    (od / "specs.json").write_text(json.dumps(dict(control=cs, voynich=vs, control_info=ci, voynich_info=vi), indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def load_specs(od, phase): return json.loads((od / "specs.json").read_text())[phase]


def load(path): return [json.loads(l) for l in open(path)] if path.exists() else []


def run(specs, workers, path, moves, restarts):
    done = {keyof(r) for r in load(path)}; todo = [s for s in specs if keyof(s) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, moves, restarts)) as ex, open(path, "a") as f:
        fs = [ex.submit(job, s) for s in todo]
        for fu in as_completed(fs):
            r = fu.result(); f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n"); f.flush()
            print(f"{r['phase']} {r['group']} {r['variant']} {r['role']} @{r['label']}: {r['score']}", file=sys.stderr, flush=True)


def zscores(rows):
    g = collections.defaultdict(lambda: dict(test=[], decoy=[]))
    for r in rows: g[(r["phase"], r["group"], r["variant"], r.get("rep", ""))][r["role"]].append(r)
    out = []
    for k, d in g.items():
        ds = [r["score"] for r in d["decoy"] if r["score"] is not None]
        m, s = (statistics.mean(ds), statistics.stdev(ds)) if len(ds) >= MINDECOY else (None, None)
        for r in d["test"]:
            z = (r["score"] - m) / s if r["score"] is not None and s else None
            out.append(dict(r, z=z, ndecoy=len(ds), decoy_mean=m, decoy_sd=s))
    return out


def control_result(od):
    z = zscores(load(od / "control.jsonl")); hit = lambda v: sum(1 for r in z if r["variant"] == v and r["z"] is not None and r["z"] >= ZBAR)
    n = {v: sum(r["variant"] == v for r in z) for v in ("true", "scrambled")}
    ok = n["true"] == NPLANT and n["scrambled"] == NPLANT and hit("true") >= 7 and hit("scrambled") <= 1
    return z, hit("true"), hit("scrambled"), ok


def pick_rerun(od):
    rnd = random.Random(f"{SEED}-rerun"); out = []
    for name, k in zip(("control", "voynich"), NRERUN):
        rows = load(od / f"{name}.jsonl")
        if rows: out += rnd.sample(sorted(rows, key=lambda r: keyof(r)), min(k, len(rows)))
    return out


def report(od):
    md = ["## T475 values\n"]
    z, ht, hs, ok = control_result(od) if (od / "control.jsonl").exists() else ([], 0, 0, False)
    if z:
        md += ["### Control: In nomine Domini amen planted at 9 page starts of Naibbe-coded Latin\n", "| Variant | Page | Pins | z | Decoys | Decoy mean | Decoy sd |", "|---|---:|---:|---:|---:|---:|---:|"]
        for r in sorted(z, key=lambda r: (r["variant"], r["at"])):
            zz = "inconsistent" if r["score"] is None else "n/a" if r["z"] is None else f"{r['z']:.2f}"
            md.append(f"| {r['variant']} | {r['label']} | {r['nfixed']} | {zz} | {r['ndecoy']} | {r['decoy_mean'] if r['decoy_mean'] is None else round(r['decoy_mean'], 4)} | {r['decoy_sd'] if r['decoy_sd'] is None else round(r['decoy_sd'], 4)} |")
        md.append(f"\n- Control: true found {ht}/9 (bar >= 7), scrambled found {hs}/9 (bar <= 1) at z >= {ZBAR} -> {'pass' if ok else 'FAIL'}\n")
    vz = zscores(load(od / "voynich.jsonl"))
    if vz:
        md += ["### Voynich\n", "| Layout | Crib | Place | Pins | z | Decoys | Decoded from the place |", "|---|---|---|---:|---:|---:|---|"]
        for r in sorted(vz, key=lambda r: -(r["z"] if r["z"] is not None else -99)):
            zz = "inconsistent" if r["score"] is None else "n/a" if r["z"] is None else f"{r['z']:.2f}"
            md.append(f"| {r['group'].split('|')[0]} | {r['crib']} | {r['label']} | {r['nfixed']} | {zz} | {r['ndecoy']} | `{r.get('text', '')[:60] if r['z'] is not None and r['z'] >= ZBAR else r.get('text', '')[:40]}` |")
        hits = [r for r in vz if r["z"] is not None and r["z"] >= ZBAR]
        md.append(f"\n- Places at z >= {ZBAR}: {len(hits)} of {sum(r['score'] is not None for r in vz)} scored\n")
    rr = load(od / "rerun.jsonl")
    if rr:
        base = {keyof(r): r for name in ("control", "voynich") for r in load(od / f"{name}.jsonl")}
        same = sum(json.dumps(r, sort_keys=True, ensure_ascii=False) == json.dumps(base[keyof(r)], sort_keys=True, ensure_ascii=False) for r in rr)
        md.append(f"- Rerun under another PYTHONHASHSEED: {same} of {len(rr)} rows byte-identical\n")
    (od / "values.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    moves, restarts = (int(sys.argv[8]) if len(sys.argv) > 8 else 1_000_000), (int(sys.argv[9]) if len(sys.argv) > 9 else 128)
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); L.init(*ARGS, moves, restarts)
    if phase == "prepare": write_specs(od)
    elif phase == "control": run(load_specs(od, "control"), workers, od / "control.jsonl", moves, restarts); report(od)
    elif phase == "voynich":
        if control_result(od)[3]: run(load_specs(od, "voynich"), workers, od / "voynich.jsonl", moves, restarts)
        else: print("control-failed: the Voynich is not scored", file=sys.stderr); sys.exit(4)
        report(od)
    elif phase == "rerun":
        picks = pick_rerun(od); specs = {k: s for name in ("control", "voynich") for s in load_specs(od, name) for k in [keyof(s)]}
        run([specs[keyof(r)] for r in picks], workers, od / "rerun.jsonl", moves, restarts); report(od)
    elif phase == "replicate":
        vz = zscores(load(od / "voynich.jsonl")); groups = sorted({r["group"] for r in vz if r["z"] is not None and r["z"] >= ZBAR})
        specs = [dict(s, rep="-rep") for s in load_specs(od, "voynich") if s["group"] in groups]
        run(specs, workers, od / "replicate.jsonl", moves, restarts)
    else: report(od)
