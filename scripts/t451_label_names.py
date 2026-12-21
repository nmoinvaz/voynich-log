"""T451: are Voynich labels abbreviated plant and star names? Rule, controls and data are in results/t451/plan.md (written first).
Plant names: Macer Floridus and Hortulus headings (Latin Wikisource). Star names: IAU-CSN, HR stars approved by 2017-09-05.
Names are abbreviated with T448's heavy rules (imported). Voynich labels: ZL and IT2a loci Lp+Lf (plants) and Ls (stars).
Compared on word-length CV and small-n end lock MF against the Voynich label value, with Timm's generator words of the same length
distribution as the alternative. Controls C1-C5 run first; if one fails the Voynich labels are not scored.
Usage: t451_label_names.py REPO BIBLES WORK DL OUT_DIR"""
import collections, json, math, random, re, statistics, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
from t448_abbreviated_latin import abbreviate, norm  # noqa: E402
from t402_end_lock import mf  # noqa: E402
from t390_star_labels import labels as t390_labels  # noqa: E402

SEED, DRAWS, BOOT, TIMM_REPS = 451, 2000, 1000, 200
FLOOR = .03
CLOSERS = set("ynrlmsg")
FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT2a": "voynich_20261028/data/IT2a-n.txt"}
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?(L\w?)>\s*(.*)")
CLASS = {"plants": ("Lp", "Lf"), "stars": ("Ls",)}


def ascii_lat(s): return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))


def plant_names(dl):
    out = []
    for f in ("macer.json", "hortulus.json"):
        txt = json.load(open(dl / "t451_plants" / f))["query"]["pages"][0]["revisions"][0]["slots"]["main"]["content"]
        for ln in txt.splitlines():
            m = re.match(r"==\s*[IVXL]+\.\s*(.+?)\s*\.?\s*==\s*$", ln)
            if m and "initium" not in m[1]:
                ws = tuple(w for w in map(norm, ascii_lat(m[1]).split()) if w)
                if ws: out.append(ws)
    return sorted(set(out))


def star_names(dl):
    out = set()
    for ln in open(dl / "t451_stars" / "IAU-CSN.txt", encoding="utf-8"):
        if ln.startswith(("#", "$")) or not ln.strip(): continue
        p = ln.split(); d = re.search(r"\d{4}-\d\d-\d\d", ln)
        if len(p) > 3 and p[2] == "HR" and d and d[0] <= "2017-09-05":
            w = norm(ascii_lat(p[0]))
            if w: out.add((w,))
    return sorted(out)


def vlabels(path, types, comma_splits=False):
    """Labels (list of words, each a glyph tuple) of the given locus types; labels with any non a-z character dropped."""
    out = []
    for raw in open(path, encoding="utf-8"):
        m = LOC.match(raw)
        if not m or m[3] not in types: continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]); t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        t = t.strip()
        if not re.fullmatch(r"[a-z.,]+", t) or not re.search("[a-z]", t): continue
        parts = re.split(r"[.,]" if comma_splits else r"\.", t if comma_splits else t.replace(",", ""))
        ws = [tuple(vx.glyphs(p)) for p in parts if p]
        if ws: out.append(ws)
    return out


def flat(lbls): return [w for l in lbls for w in l]


def cv(ws):
    n = [len(w) for w in ws]; return statistics.pstdev(n) / statistics.mean(n)


def mfn(ws, n, rnd, draws=DRAWS):
    ws = [w for w in ws if len(w) >= 2]
    if len(ws) <= n: return mf(ws)
    return statistics.mean(mf(rnd.sample(ws, n)) for _ in range(draws))


def boot_ci(ws, n, rnd, fn):
    v = sorted(fn([rnd.choice(ws) for _ in range(n)]) for _ in range(BOOT)); return v[int(.025 * BOOT)], v[int(.975 * BOOT)]


def band(t): return max(.25 * abs(t), FLOOR)
def ok(v, t): return abs(v - t) <= band(t)


def tops(ws, k=3):
    c = collections.Counter(ws); return sum(v for _, v in c.most_common(k)) / len(ws) if ws else float("nan")


def final_stats(ws):
    f = collections.Counter(w[-1] for w in ws); n = sum(f.values())
    return {"top3_final": sum(v for _, v in f.most_common(3)) / n, "final_entropy": -sum(v / n * math.log2(v / n) for v in f.values()),
            "closer_share": sum(v for k, v in f.items() if k in CLOSERS) / n}


def hist(ws, top=12):
    c = collections.Counter(min(len(w), top) for w in ws); n = len(ws); return {k: round(c[k] / n, 3) for k in range(1, top + 1)}


def ks(a, b):
    xs = sorted(set(map(len, a)) | set(map(len, b)))
    return max(abs(sum(len(w) <= x for w in a) / len(a) - sum(len(w) <= x for w in b) / len(b)) for x in xs)


def describe(ws, label_words=None):
    d = {"n_words": len(ws), "mean_len": statistics.mean(map(len, ws)), "CV": cv(ws), "hist": hist(ws)}; d.update(final_stats(ws)); return d


def timm_like(lengths, pool, rnd):
    ks_ = sorted(pool)
    def pick(L):
        if L not in pool: L = min(ks_, key=lambda x: abs(x - L))
        return rnd.choice(pool[L])
    return [pick(L) for L in lengths]


def sets_for(names, rnd):
    """Plain, light and heavy word tuples (one per name word) and name structure."""
    ws = [w for nm in names for w in nm]
    return {"plain": [tuple(w) for w in ws], "light": [abbreviate(w, False) for w in ws], "heavy": [abbreviate(w, True) for w in ws]}


if __name__ == "__main__":
    repo, dl, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]); outd.mkdir(parents=True, exist_ok=True)
    mx.setup(sys.argv[1], sys.argv[4]); rnd = random.Random(SEED)
    NAMES = {"plants": plant_names(dl), "stars": star_names(dl)}
    SETS = {k: sets_for(v, rnd) for k, v in NAMES.items()}
    timm_pool = collections.defaultdict(list)
    for w in vx.timm():
        g = tuple(vx.glyphs(w))
        if g: timm_pool[len(g)].append(g)
    md = ["## T451 controls", "", f"Plant names {len(NAMES['plants'])} ({sum(len(n) > 1 for n in NAMES['plants'])} with 2+ words); "
          f"star names {len(NAMES['stars'])}.", ""]
    ctl = []
    # C1
    for k in NAMES:
        p = statistics.mean(map(len, SETS[k]["plain"])); h = statistics.mean(map(len, SETS[k]["heavy"])); l = statistics.mean(map(len, SETS[k]["light"]))
        cut = 1 - h / p; ctl.append((f"C1 {k}: mean signs plain {p:.2f}, light {l:.2f}, heavy {h:.2f}; heavy shortens {cut:+.1%}", cut >= .20))
    # C2, C3
    N_C = 60
    A = [w for w in SC.words(SC.structure("A")) if len(w) >= 2]
    bib = [w for w in map(norm, vx.bible("Latin")) if w][:30000]
    bp = [tuple(w) for w in bib]; bh = [abbreviate(w, True) for w in bib]
    mA, mP, mH = (mfn(x, N_C, rnd) for x in (A, bp, bh))
    ctl.append((f"C2 n={N_C}: MF Voynich A text {mA:.3f} minus plain Latin Bible {mP:.3f} = {mA - mP:+.3f}", mA - mP >= .25))
    ctl.append((f"C3 n={N_C}: Bible MF heavy {mH:.3f} minus plain {mP:.3f} = {mH - mP:+.3f}", mH - mP >= .03))
    # C4
    for k in NAMES:
        base = SETS[k]["plain"]; n = len([w for w in base if len(w) >= 2])
        b, y = mfn(base, n, rnd), mfn([w + ("y",) for w in base], n, rnd)
        ctl.append((f"C4 {k}: MF plain {b:.3f}, with final y {y:.3f} ({y - b:+.3f}), n={n}", y - b >= .10))
    # C5
    c5 = {}
    for tr, f in FILES.items():
        mine = len(vlabels(repo / f, ("Ls",))); old = sum(1 for x in t390_labels(repo / f) if x[2] == "Ls"); c5[tr] = (mine, old)
    ctl.append((f"C5 Ls labels parsed: ZL {c5['ZL'][0]} (T390 {c5['ZL'][1]}), IT2a {c5['IT2a'][0]} (T390 {c5['IT2a'][1]}); T390 reported 74 and 76",
                c5["ZL"][0] == c5["ZL"][1] == 74 and c5["IT2a"][0] == c5["IT2a"][1] == 76))
    allok = all(o for _, o in ctl)
    md += [f"- {t}: {'pass' if o else 'FAIL'}" for t, o in ctl] + ["", f"Controls pass: {allok}", ""]
    (outd / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not allok:
        (outd / "t451.md").write_text("\n".join(md) + "\nVerdict: control-failed (Voynich labels not scored)\n"); print("control-failed; stop"); sys.exit(0)

    # --- scoring
    out = md[:]; R = {}
    cells = {}
    for tr, f in FILES.items():
        for cl, types in CLASS.items():
            lb = vlabels(repo / f, types); vw = flat(lb); vw2 = [w for w in vw if len(w) >= 2]
            nm = SETS[cl]["plain"]; nn = len([w for w in nm if len(w) >= 2]); n = min(len(vw2), nn)
            tMF, tCV = mfn(vw, n, rnd), cv(vw)
            ciMF = boot_ci(vw2, n, rnd, mf); ciCV = boot_ci(vw, len(vw), rnd, cv)
            noisy = (ciMF[1] - ciMF[0]) / 2 > band(tMF) or (ciCV[1] - ciCV[0]) / 2 > band(tCV)
            c = {"n": n, "n_labels": len(lb), "t": {"MF": tMF, "CV": tCV, "MF_ci": ciMF, "CV_ci": ciCV, "noisy": noisy}}
            c["voynich"] = describe(vw)
            c["voynich"]["two_word_share"] = sum(len(l) >= 2 for l in lb) / len(lb)
            lb_c = vlabels(repo / f, types, comma_splits=True); c["voynich"]["two_word_share_comma_split"] = sum(len(l) >= 2 for l in lb_c) / len(lb_c)
            sec = [l[1] for l in lb if len(l) >= 2]; fst = [l[0] for l in lb if len(l) >= 2]
            c["voynich"]["second_top3"] = tops(sec); c["voynich"]["first_top3"] = tops(fst); c["voynich"]["n_two_word"] = len(sec)
            c["voynich"]["first_mean_len_two_word"] = statistics.mean(map(len, fst)) if fst else None
            c["voynich"]["second_mean_len_two_word"] = statistics.mean(map(len, sec)) if sec else None
            for v in ("plain", "light", "heavy"):
                ws = SETS[cl][v]; d = describe(ws); d["MF"] = mfn(ws, n, rnd); d["ks_vs_voynich"] = ks(ws, vw)
                d["match_MF"], d["match_CV"] = ok(d["MF"], tMF), ok(d["CV"], tCV); c[v] = d
            for label, lens in (("timm_heavy", [len(w) for w in SETS[cl]["heavy"]]), ("timm_voynich_len", [len(w) for w in vw])):
                mfs, cvs = [], []
                for _ in range(TIMM_REPS):
                    ws = timm_like(lens, timm_pool, rnd); mfs.append(mfn(ws, n, rnd, draws=20)); cvs.append(cv(ws))
                d = {"MF": statistics.mean(mfs), "CV": statistics.mean(cvs)}; d["match_MF"], d["match_CV"] = ok(d["MF"], tMF), ok(d["CV"], tCV); c[label] = d
            nm_struct = NAMES[cl]; c["names_two_word_share"] = sum(len(x) >= 2 for x in nm_struct) / len(nm_struct)
            cells[f"{cl}|{tr}"] = c; print(cl, tr, "done", flush=True)
    # Voynich A and B paragraph targets (T448 values) for reference
    para = {}
    for L in "AB":
        pw = [w for w in SC.words(SC.structure(L)) if len(w) >= 2]; para[L] = {"MF": mfn(pw, 60, rnd), "CV": cv(SC.words(SC.structure(L)))}
    # decision
    moved_any, all_fav = False, True; dec = {}
    for key, c in cells.items():
        t = c["t"]; mv = [m for m in ("MF", "CV") if not c["plain"][f"match_{m}"] and c["heavy"][f"match_{m}"]]
        heavy_both = c["heavy"]["match_MF"] and c["heavy"]["match_CV"]; plain_both = c["plain"]["match_MF"] and c["plain"]["match_CV"]
        beats_timm = abs(c["heavy"]["MF"] - t["MF"]) <= abs(c["timm_heavy"]["MF"] - t["MF"])
        fav = heavy_both and not plain_both and beats_timm and not t["noisy"]
        dec[key] = {"moved": mv, "heavy_both": heavy_both, "plain_both": plain_both, "beats_timm": beats_timm, "noisy": t["noisy"], "favored": fav}
        moved_any |= bool(mv); all_fav &= fav
    verdict = "favored" if all_fav else ("refuted" if not moved_any else "undecided")
    # report
    def f3(x): return f"{x:.3f}"
    for key, c in cells.items():
        cl, tr = key.split("|"); t = c["t"]; v = c["voynich"]
        out += [f"### {cl}, {tr} (n = {c['n']} words for MF; Voynich labels {c['n_labels']}, words {v['n_words']})", "",
                f"Voynich target: MF {f3(t['MF'])} (95% {f3(t['MF_ci'][0])} to {f3(t['MF_ci'][1])}, band ±{band(t['MF']):.3f}), CV {f3(t['CV'])} "
                f"(95% {f3(t['CV_ci'][0])} to {f3(t['CV_ci'][1])}, band ±{band(t['CV']):.3f}); noisy: {t['noisy']}", "",
                "| Set | Mean signs | CV | MF | KS vs Voynich length | top-3 final share | closer share | in band MF | in band CV |", "|---|---:|---:|---:|---:|---:|---:|:-:|:-:|",
                f"| Voynich {tr} {cl} | {v['mean_len']:.2f} | {f3(v['CV'])} | {f3(t['MF'])} | - | {f3(v['top3_final'])} | {f3(v['closer_share'])} | - | - |"]
        for s in ("plain", "light", "heavy"):
            d = c[s]; out.append(f"| names {s} | {d['mean_len']:.2f} | {f3(d['CV'])} | {f3(d['MF'])} | {f3(d['ks_vs_voynich'])} | {f3(d['top3_final'])} | {f3(d['closer_share'])} | {'yes' if d['match_MF'] else 'no'} | {'yes' if d['match_CV'] else 'no'} |")
        for s, lab in (("timm_heavy", "Timm words, heavy-name lengths"), ("timm_voynich_len", "Timm words, Voynich label lengths")):
            d = c[s]; out.append(f"| {lab} | - | {f3(d['CV'])} | {f3(d['MF'])} | - | - | - | {'yes' if d['match_MF'] else 'no'} | {'yes' if d['match_CV'] else 'no'} |")
        sh = v["second_top3"]
        out += ["", f"Two-word share: Voynich {v['two_word_share']:.1%} (comma-split {v['two_word_share_comma_split']:.1%}); names {c['names_two_word_share']:.1%}. "
                f"Voynich two-word labels {v['n_two_word']}: first words mean {v['first_mean_len_two_word'] or 0:.1f} signs, second {v['second_mean_len_two_word'] or 0:.1f}; "
                f"top-3 types cover {v['first_top3']:.0%} of first words and {sh:.0%} of second words.", "",
                f"Decision cell: moved into band {dec[key]['moved'] or 'none'}; heavy in band on both {dec[key]['heavy_both']}; plain in band on both {dec[key]['plain_both']}; "
                f"heavy MF as close as Timm {dec[key]['beats_timm']}; noisy {dec[key]['noisy']}; cell favored {dec[key]['favored']}", ""]
    out += ["### Reference: T448 paragraph text at n = 60", "", f"A: MF {f3(para['A']['MF'])}, CV {f3(para['A']['CV'])}; B: MF {f3(para['B']['MF'])}, CV {f3(para['B']['CV'])}", "",
            "### Verdict", "", f"Verdict: {verdict}"]
    (outd / "t451.md").write_text("\n".join(out) + "\n"); print("\n".join(out))
    json.dump({"cells": cells, "decision": dec, "paragraph": para, "verdict": verdict, "controls": [(t, o) for t, o in ctl]}, open(outd / "t451.json", "w"), indent=1, default=str)
