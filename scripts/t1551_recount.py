"""T1551: independent recount of T287 (near-the-pen scribe, other habits retuned).
Usage: PYTHONHASHSEED=0 python3 -B t1551_recount.py REPO DL OUT MODE [MODE ...] [--set key=value ...]
REPO = research checkout, DL = data folder, OUT = output folder.
MODES: ref stream time search test sens (all = ref stream search test sens)
"""
import contextlib, functools, io, json, math, os, random, statistics, sys, time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

L_MEAN, V_PREV = 60, 0.8
CONV = dict(edge="redraw", prev="uniform", nmel_search=8, nmel_test=30, stream=20261220, nsearch=40, greedy=0, rank="note")


def lower_priority():
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


def setup(repo, dl):
    global mx, row, SEPS, F1, F2, B, INT, FAB
    import mx  # noqa: E402
    mx.setup(str(Path(repo).resolve()), str(Path(dl).resolve()))
    FAB = Path(repo).resolve() / "research/2026-12-19-fabrication"
    sys.path.insert(0, str(FAB))
    from t280_s79_pages import row  # noqa: E402
    from t275_scalefree import SEPS  # noqa: E402
    argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1, fabriquer2 as F2, batterie as B  # noqa: E402,E401
    sys.argv = argv
    assert F1.retoucher.__module__ == "fabriquer"
    INT = json.loads((FAB / "INTERVALLES2.json").read_text())


@functools.lru_cache(maxsize=None)
def section(n_reserve):
    return F2.section("B", n_reserve)


def pick_near(ecrits, r, L, edge):
    n = len(ecrits)
    if L is None:
        return r.randrange(n)
    if edge == "expo":
        return max(0, n - 1 - int(r.expovariate(1 / L)))
    lg = math.log(1 - 1.0 / L)
    while True:
        d = 1 + int(math.log(1 - r.random()) / lg)
        if d <= n:
            return n - d
        if edge == "clip":
            return 0


def fab(mep, reserve, R, graine, L=L_MEAN, v=V_PREV, edge="redraw"):
    r = random.Random(graine); mots_r = [w for w, _ in reserve]; poids = [n for _, n in reserve]; pages = []; before = None
    for lignes in mep:
        page = []; ecrits = []; fil = None
        for n in lignes:
            ligne = []
            while len(ligne) < n:
                j = len(ligne)
                u = r.random(); src = None; variante = False
                if fil is not None and fil + 1 < len(ecrits) - 1 and r.random() < R.get("suite", 0.0):
                    fil += 1; src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; k = min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1)))); src = h[k]
                elif ligne and u < R["haut"] + R["gauche"]:
                    src = ligne[-r.choice((1, 1, 2, 3)) if len(ligne) >= 3 else -1]; variante = True
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"]:
                    fil = pick_near(ecrits, r, L, edge); src = ecrits[fil]
                if src is None:
                    if before and r.random() < v:
                        src = r.choice(before)
                    else:
                        src = r.choices(mots_r, poids)[0]
                w = src
                if variante or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r)
                    if r.random() < R["deux_retouches"]:
                        w = F1.retoucher(w, r)
                if ligne and r.random() < R.get("accord", 0.0):
                    p = ligne[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R.get("coupure", 0.0):
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            ligne.append(w[:k]); ecrits.append(w[:k]); w = g; break
                ligne.append(w); ecrits.append(w)
            page.append(ligne)
        pages.append(page); before = [w for l in page for w in l]
    return pages


def measure(R, seed, **kw):
    mep, res, V = section(R["reserve"]); p = fab(mep, res, R, seed, **kw); m = B.mesurer(p)
    fw = [w for pg in p for l in pg for w in l]
    m["mots_existants"] = round(sum(w in V for w in fw) / len(fw), 4)
    m["formes_existantes"] = round(sum(w in V for w in set(fw)) / len(set(fw)), 4)
    return p, m


def make_row(name, pages):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = row(name, pages)
    return r, buf.getvalue().strip()


def drift_misses(rw, ref):
    out = []
    if abs(rw["style"] - ref["style"]) > .25 * ref["style"]: out.append("page style")
    if abs(rw["rise"] - ref["rise"]) > .10: out.append("rise")
    if any(abs(rw["cv"][s] - ref["cv"][s]) > .10 for s in (24, 384, 6144)): out.append("curve")
    return out


def drift_dist(rw, ref):
    return abs(rw["style"] - ref["style"]) / ref["style"] + abs(rw["rise"] - ref["rise"]) + sum(abs(rw["cv"][s] - ref["cv"][s]) for s in (24, 384, 6144))


def jr(rw):
    return dict(style=rw["style"], share=rw["share"], rise=rw["rise"], gm=rw["gm"], cv={str(k): v for k, v in rw["cv"].items()})


def reference(out):
    import random as rnd
    V = B.voynich("ZL", "B")
    rv, line_v = make_row("Voynich B (ZL, S79 loader)", V)
    sh = list(V); rnd.Random(3).shuffle(sh); rs, line_s = make_row("Voynich B, page order shuffled", sh)
    ok = rv["rise"] >= .15 and abs(rs["rise"]) < .07
    txt = "\n".join([line_v, line_s, f"control: Voynich rise {rv['rise']:+.2f} >= 0.15, shuffled {rs['rise']:+.2f} |.| < 0.07: {'PASS' if ok else 'FAIL'}"])
    (out / "ref.md").write_text(txt + "\n", newline="\n")
    (out / "ref.json").write_text(json.dumps(dict(voynich=jr(rv), shuffled=jr(rs), control=ok), indent=1), newline="\n")
    print(txt, flush=True)
    return rv


def stream_check(out):
    pub = json.loads(next(l for l in (HERE.parent / "results/t287.md").read_text(encoding="utf-8").splitlines() if l.startswith("Best settings:"))[len("Best settings:"):])
    base = json.loads((FAB / "REGLAGES.json").read_text()); res = {}
    for sd in (20261220, 20261222, 1):
        r = random.Random(sd); hits = []
        for t in range(CONV["nsearch"]):
            R = dict(base) if t == 0 else F2.varier(base, r)
            if R == pub: hits.append(t)
        res[str(sd)] = hits
    (out / "stream.json").write_text(json.dumps(dict(published=pub, hits=res), indent=1), newline="\n")
    print("stream check: trial indices equal to the published best settings per stream seed:", res, flush=True)
    return pub, res


def search(out, ref, kw):
    B.N_MEL = CONV["nmel_search"]
    base = json.loads((FAB / "REGLAGES.json").read_text()); r = random.Random(CONV["stream"]); trials = []; lines = []
    for t in range(CONV["nsearch"]):
        if t == 0: R = dict(base)
        else: R = F2.varier(min(trials, key=lambda e: (e["total"], e["dist"]))["settings"] if CONV["greedy"] and trials else base, r)
        t0 = time.time(); p, m = measure(R, 1, **kw)
        rw, line = make_row(f"trial {t}", p)
        hors, d = F2.note(m, INT["B"]); dm = drift_misses(rw, ref)
        if CONV["rank"] == "full": d += drift_dist(rw, ref)
        trials.append(dict(t=t, settings=R, s79=hors, drift=dm, dist=round(d, 3), measures=m, row=jr(rw), total=len(hors) + len(dm)))
        lines += [line, f"<!-- trial {t}: S79 misses {len(hors)} {hors}, drift misses {dm} -->"]
        print(line, f"[{len(hors)} + {len(dm)}]", file=sys.stderr, flush=True)
        print(f"trial {t}: total {len(hors) + len(dm)} (S79 {len(hors)}, drift {dm}) {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
    ranked = sorted(trials, key=lambda e: (e["total"], e["dist"]))
    best = ranked[0]
    (out / "search.md").write_text("\n".join(lines) + f"\n\nBest trial {best['t']}: {json.dumps(best['settings'])}\n", newline="\n")
    (out / "search.json").write_text(json.dumps(dict(trials=trials, best=best["t"]), indent=1), newline="\n")
    print(f"search best: trial {best['t']} S79 misses {len(best['s79'])} drift {best['drift']} settings {json.dumps(best['settings'])}", flush=True)
    return trials, best


def test(out, ref, R, tag, kw, nmel):
    B.N_MEL = nmel; recs = []; lines = []
    for sd in (21, 22, 23):
        p, m = measure(R, sd, **kw)
        rw, line = make_row(f"test seed {sd}", p)
        hors, d = F2.note(m, INT["B"]); dm = drift_misses(rw, ref)
        recs.append(dict(seed=sd, s79=hors, drift=dm, row=jr(rw), measures=m)); lines.append(line)
        print(f"{tag} {line} | S79 misses {len(hors)} {hors} | drift misses {dm}", flush=True)
    (out / f"test_{tag}.md").write_text("\n".join(lines) + "\n", newline="\n")
    (out / f"test_{tag}.json").write_text(json.dumps(dict(settings=R, nmel=nmel, kw={k: str(v) for k, v in kw.items()}, runs=recs), indent=1), newline="\n")
    return recs


def main():
    lower_priority()
    a = sys.argv[1:]; repo, dl, out = a[0], a[1], Path(a[2]); out.mkdir(parents=True, exist_ok=True)
    rest = a[3:]; sets = {}
    while "--set" in rest:
        i = rest.index("--set"); k, v = rest[i + 1].split("="); sets[k] = v; del rest[i:i + 2]
    modes = rest or ["all"]
    if modes == ["all"]: modes = ["ref", "stream", "search", "test", "sens"]
    for k, v in sets.items(): CONV[k] = type(CONV[k])(v) if not isinstance(CONV[k], str) else v
    setup(repo, dl)
    print("python", sys.version.split()[0], "PYTHONHASHSEED", os.environ.get("PYTHONHASHSEED"), "conventions", json.dumps(CONV), flush=True)
    kw = dict(edge=CONV["edge"])
    ref = None
    if "ref" in modes: ref = reference(out)
    if ref is None or not isinstance(ref, dict):
        pass
    refd = json.loads((out / "ref.json").read_text())["voynich"]
    refd = dict(style=refd["style"], rise=refd["rise"], cv={int(k): v for k, v in refd["cv"].items()})
    pub = None
    if "stream" in modes: pub, hits = stream_check(out)
    if "time" in modes:
        B.N_MEL = CONV["nmel_search"]; base = json.loads((FAB / "REGLAGES.json").read_text()); t0 = time.time()
        p, m = measure(base, 1, **kw); t1 = time.time(); rw, _ = make_row("t", p); t2 = time.time()
        print(f"one seed: fabricate+S79 measures {t1 - t0:.1f}s, page style and curve {t2 - t1:.1f}s", flush=True)
    if "search" in modes:
        trials, best = search(out, refd, kw)
    sj = json.loads((out / "search.json").read_text()) if (out / "search.json").exists() else None
    if "test" in modes or "sens" in modes:
        pubR = json.loads((out / "stream.json").read_text())["published"] if (out / "stream.json").exists() else None
        chosen = sj["trials"][sj["best"]]["settings"]
    if "test" in modes:
        test(out, refd, chosen, "chosen", kw, CONV["nmel_test"])
        if pubR and pubR != chosen: test(out, refd, pubR, "published", kw, CONV["nmel_test"])
    if "sens" in modes:
        test(out, refd, chosen, "chosen_nmel8", kw, 8)
        test(out, refd, chosen, "chosen_uniform", dict(edge=CONV["edge"], L=None), CONV["nmel_test"])


if __name__ == "__main__":
    main()
