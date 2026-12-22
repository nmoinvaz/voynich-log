"""T523: T491's sign-word score judged against meaningless generators. Plan and rule: results/t523/plan.md.
Usage: t523_signs_vs_generators.py REPO BIBLES WORK DL OUTDIR"""
import collections, hashlib, json, multiprocessing, random, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t461_naibbe_state as N  # noqa: E402
import t467_walk_junction as T7  # noqa: E402
import t491_tironian as T9  # noqa: E402

SIZES, REFS = ("A", "B"), T9.REFS
CELLS = [(L, n) for L in SIZES for n in REFS]
SEEDS = range(455, 460)
TIMM_SEEDS, TIMM_LINES, LETTERS = (19, 1, 2, 3, 4), 2800, 60000
GENS = {"timm": "Timm", "walk": "Sheet walk (T467)", "common": "Common-weighted (T503)", "naibbe": "Naibbe, random plaintext"}
TEXTS, REF = {}, {}


def timm_runs(repo, dl):
    """Build Timm's program from source in a temporary folder; return lines(seed, count) as lists of words."""
    src = dl / "timm_gen/repo/source/src/main"; work = Path(tempfile.mkdtemp())
    java = Path("/opt/homebrew/opt/openjdk/bin")
    subprocess.run([java / "javac", "-nowarn", "-encoding", "utf-8", "-d", work / "classes", *map(str, sorted(src.rglob("*.java")))],
                   check=True, cwd=work, capture_output=True)
    conf = (src / "resources/conf.properties").read_text(encoding="utf-8")

    def lines(seed, count):
        run = work / f"s{seed}_{count}"; (run / "generate").mkdir(parents=True)
        c = re.sub(r"(?m)^method\.random\.pseudo\.seed=.*$", f"method.random.pseudo.seed={seed}", conf)
        c = re.sub(r"(?m)^text\.lines_to_create=.*$", f"text.lines_to_create={count}", c)
        (run / "conf.properties").write_text(c, encoding="utf-8")
        subprocess.run([java / "java", "-Xmx1g", "-cp", work / "classes", "de.voynich.text.SelfCitationTextGenerator"],
                       check=True, cwd=run, capture_output=True)
        out = (run / "generate/generated_text.txt").read_text(encoding="utf-8").splitlines()
        return [["".join(vx.sc.TOK.findall(w)) for w in l.split()] for l in out if not l.startswith("#")]

    head = subprocess.run(["git", "-C", dl / "timm_gen/repo", "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    return lines, head, work


def digest(lines):
    return hashlib.sha256(json.dumps(lines).encode()).hexdigest()[:16]


def build_texts(repo, dl, out, data, checks):
    V = {L: SC.structure(L) for L in SIZES}
    glyph = lambda ws: [tuple(vx.glyphs(w)) for w in ws]

    lines, head, work = timm_runs(repo, dl)
    arch = vx.timm(); again = [w for l in lines(19, 1200) for w in l]
    checks["timm_commit"] = head
    checks["timm_seed19_is_archive_text"] = again == arch
    checks["timm_archive_words"] = len(arch)
    for seed in TIMM_SEEDS:
        ws = [w for l in lines(seed, TIMM_LINES) for w in l]
        if seed == 19:
            same = next((i for i, (a, b) in enumerate(zip(ws, arch)) if a != b), min(len(ws), len(arch)))
            checks["timm_seed19_long_run_shares_first_words"] = same
        g = glyph(ws)
        for L in SIZES:
            assert len(g) >= sum(data.lens[L]), (seed, len(g))
            TEXTS["timm", L, seed] = T9.cut(g, data.lens[L])
    shutil.rmtree(work)

    for L in SIZES:
        sk = SC.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg)
        tab = TW.table(SC.words(V[L])); link = T7.chart(V[L], tab[0])[0]
        for seed in SEEDS:
            pilot = T7.compose(tab, n, .4, "jump", seed, .5, link)[0]
            scale = SC.mean_len(pilot[:20000]) / SC.mean_len(SC.words(V[L]))
            ws, starts = T7.compose(tab, n, .4, "jump", seed, .5, link, sk, scale)
            T = TW.flat(T7.lay(ws, sk, starts))
            text = "".join(json.dumps([list(w) for w in l]) + "\n" for l in T)
            saved = out.parent / "t467" / f"{T7.name(L, .4, 'jump', .5, False, seed)}.lines.jsonl"
            if saved.exists():
                checks.setdefault("t467_equal_saved", {})[saved.name] = saved.read_text() == text
            TEXTS["walk", L, seed] = [[tuple(w) for w in l] for l in T]
            path = out.parent / "t503" / f"common_r020_{L}{'' if seed == 455 else f'_seed{seed}'}.lines.jsonl"
            TEXTS["common", L, seed] = [[tuple(w) for w in json.loads(l)] for l in path.open()]

    cipher, _ = N.load_archive(repo)
    letters = cipher.clean_line(" ".join(vx.bible("Latin")))
    freq = collections.Counter(letters); alphabet = sorted(freq)
    checks["latin_letter_frequencies"] = {a: round(freq[a] / len(letters), 5) for a in alphabet}
    cwd = Path.cwd()
    for seed in SEEDS:
        plain = "".join(random.Random(f"t523-{seed}").choices(alphabet, [freq[a] for a in alphabet], k=LETTERS))
        random.seed(seed)
        g = glyph(cipher.encrypt_naibbe(plain, cipher.naibbe_tables, cipher.placeholder_to_glyph))
        for L in SIZES:
            assert len(g) >= sum(data.lens[L]), (seed, len(g))
            T = TEXTS["naibbe", L, seed] = T9.cut(g, data.lens[L])
            it = iter(T)
            layout = [[[len(next(it)) for _ in para] for para in pg] for pg in V[L]]
            assert layout == [[[len(l) for l in para] for para in pg] for pg in V[L]]
            T9.save(T, out / f"naibbe_{L}_seed{seed}.lines.jsonl")
            (out / f"naibbe_{L}_seed{seed}.layout.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n")
    assert Path.cwd() == cwd

    for L in SIZES:
        TEXTS["voynich", L, 0] = [[tuple(g) for g in ws] for lang, _, ws, _, _ in T9.zl_lines(repo) if lang == L]


def relabel(src):
    vocab = sorted({w for l in src for w in l}); code = [(f"w{i}",) for i in range(len(vocab))]; random.Random(T9.SEED).shuffle(code)
    enc = dict(zip(vocab, code))
    return [[enc[w] for w in l] for l in src], {v: k for k, v in enc.items()}


def build_relabeled(data):
    """T491's Bible control, and the same made from Pliny. Each has the reference with the held-out slice removed."""
    dec = {}
    for L in SIZES:
        for book, words in (("Bible", data.bib), ("Pliny", data.pl)):
            src = T9.cut(words[T9.HELD:], data.lens[L]); used = sum(map(len, src))
            TEXTS["rel" + book, L, 0], dec[book, L] = relabel(src)
            REF["held" + book, L] = T9.profile(T9.cut(words[:T9.HELD] + words[T9.HELD + used:], data.lens[L], True))
        for book, words in (("Bible", data.bib), ("Pliny", data.pl)):
            REF[book, L] = T9.profile(T9.cut(words, data.lens[L], True))
    return dec


def score(job):
    """job: (text, size, seed, reference)."""
    kind, L, seed, ref = job
    lines = TEXTS[kind, L, seed]; S = T9.profile(lines); p, s, again = T9.match(S, REF[ref, L])
    T = REF[ref, L][0]
    return job, dict(S=s, words=sum(map(len, lines)), starts_at_best=again, sha=digest([[list(w) for w in l] for l in lines]),
                     pairs=[[" ".join(S[0][i]), " ".join(T[p[i]])] for i in range(T9.K)])


def key(job):
    return "_".join(map(str, job))


def run(pool, jobs, res):
    t = time.time()
    for job, r in pool.imap_unordered(score, [j for j in jobs if key(j) not in res["jobs"] or
                                              res["jobs"][key(j)]["sha"] != digest([[list(w) for w in l] for l in TEXTS[j[:3]]])]):
        res["jobs"][key(job)] = r
        res["path"].write_text(json.dumps(res["jobs"]))
        print(key(job), f"S {r['S']:.3f} starts {r['starts_at_best']} ({time.time() - t:.0f} s)", file=sys.stderr, flush=True)


if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    mx.setup(repo, dl); out.mkdir(parents=True, exist_ok=True)
    path = out / "scores.json"
    res = {"path": path, "jobs": json.loads(path.read_text()) if path.exists() else {}}
    data = T9.Data(repo, dl); checks = {}
    build_texts(repo, dl, out, data, checks)
    dec = build_relabeled(data)
    print({k: v for k, v in checks.items() if k != "latin_letter_frequencies"}, file=sys.stderr, flush=True)
    (out / "checks.json").write_text(json.dumps(checks, indent=1) + "\n")
    if not (checks["timm_seed19_is_archive_text"] and all(checks["t467_equal_saved"].values())):
        sys.exit("a text check failed: nothing scored")
    T9.LIB = T9.build()
    pool = multiprocessing.get_context("fork").Pool(2)
    R = res["jobs"]
    S = lambda kind, L, seed, ref: R[key((kind, L, seed, ref))]["S"]
    seeds = lambda g: TIMM_SEEDS if g == "timm" else SEEDS

    run(pool, [(g, L, seed, n) for g in GENS for seed in seeds(g) for L, n in CELLS], res)
    run(pool, [("rel" + b, L, 0, ref) for b in REFS for L in SIZES for ref in ("held" + b, *[x for x in REFS if x != b])], res)

    vals = {(g, L, n): [S(g, L, seed, n) for seed in seeds(g)] for g in GENS for L, n in CELLS}
    null = {c: np.array([x for g in GENS for x in vals[(g, *c)]]) for c in CELLS}
    q = {c: dict(n=len(x), mean=float(x.mean()), q10=float(np.quantile(x, .1)), q90=float(np.quantile(x, .9)),
                 q99=float(np.quantile(x, .99)), max=float(x.max())) for c, x in null.items()}

    md = ["## T523: sign words judged against meaningless text", "", "### Checks", "",
          f"- Timm built from source at commit {checks['timm_commit'][:12]}; seed 19 reproduces the archive text "
          f"({checks['timm_archive_words']:,} words): {checks['timm_seed19_is_archive_text']}. The {TIMM_LINES}-line run shares its first "
          f"{checks['timm_seed19_long_run_shares_first_words']:,} words.",
          f"- Regenerated T467 texts equal the {len(checks['t467_equal_saved'])} saved ones: {all(checks['t467_equal_saved'].values())}.",
          "", "### S of the generators (5 runs each)", "",
          "| Generator | Size | Reference | Words | S, five runs | Median |", "|---|---|---|---:|---|---:|"]
    for g, label in GENS.items():
        for L, n in CELLS:
            v = vals[g, L, n]; words = R[key((g, L, seeds(g)[0], n))]["words"]
            md.append(f"| {label} | {L} | {n} | {words:,} | {' '.join(f'{x:.3f}' for x in v)} | {np.median(v):.3f} |")
    md += ["", "### The null (20 values per cell)", "", "| Size | Reference | Mean | q10 | q90 | q99 | Max |", "|---|---|---:|---:|---:|---:|---:|"]
    md += [f"| {L} | {n} | {d['mean']:.3f} | {d['q10']:.3f} | {d['q90']:.3f} | {d['q99']:.3f} | {d['max']:.3f} |" for (L, n), d in q.items()]

    md += ["", "### Control 1: relabeled Latin Bible against the Bible null", "", "| Size | S | Null q99 | Null max | Recovered of 30 | Passes |",
           "|---|---:|---:|---:|---:|---|"]
    c1 = True
    for L in SIZES:
        r = R[key(("relBible", L, 0, "heldBible"))]; hit = sum(" ".join(dec["Bible", L][(a,)]) == b for a, b in r["pairs"]) / T9.K
        ok = r["S"] > q[L, "Bible"]["q99"]; c1 &= ok
        md.append(f"| {L} | {r['S']:.3f} | {q[L, 'Bible']['q99']:.3f} | {q[L, 'Bible']['max']:.3f} | {hit:.0%} | {'yes' if ok else 'no'} |")

    md += ["", "### Control 2: each generator against the other three", "",
           "| Held out | Size | Reference | Its median S | Others' q99 | Runs above it | Passes |", "|---|---|---|---:|---:|---:|---|"]
    c2, held = True, {}
    for g, label in GENS.items():
        for L, n in CELLS:
            others = [x for h in GENS if h != g for x in vals[h, L, n]]; top = float(np.quantile(others, .99))
            med = float(np.median(vals[g, L, n])); above = sum(x > top for x in vals[g, L, n]); ok = med <= top; c2 &= ok
            held[f"{g}_{L}_{n}"] = dict(median=med, q99=top, above=above, passes=bool(ok))
            md.append(f"| {label} | {L} | {n} | {med:.3f} | {top:.3f} | {above} of 5 | {'yes' if ok else 'no'} |")

    md += ["", "### Descriptive: relabeled Latin as text and reference", "",
           "| Text | Reference | Size | S | Recovered of 30 | Null q99 | Above |", "|---|---|---|---:|---:|---:|---|"]
    for b in REFS:
        for L in SIZES:
            for ref in ("held" + b, *[x for x in REFS if x != b]):
                r = R[key(("rel" + b, L, 0, ref))]; n = ref.removeprefix("held")
                hit = sum(" ".join(dec[b, L][(a,)]) == w for a, w in r["pairs"]) / T9.K
                md.append(f"| Relabeled {b} | {n}{' (rest of the book)' if ref.startswith('held') else ''} | {L} | {r['S']:.3f} | "
                          f"{f'{hit:.0%}' if n == b else '-'} | {q[L, n]['q99']:.3f} | {'yes' if r['S'] > q[L, n]['q99'] else 'no'} |")

    md += ["", f"Control 1 passes: {c1}. Control 2 passes: {c2}.", ""]
    voynich = {}
    if c1 and c2:
        run(pool, [("voynich", L, 0, n) for L, n in CELLS], res)
        voynich = {f"{L}_{n}": S("voynich", L, 0, n) for L, n in CELLS}
        above = [voynich[f"{L}_{n}"] > q[L, n]["q99"] for L, n in CELLS]
        inside = [q[L, n]["q10"] <= voynich[f"{L}_{n}"] <= q[L, n]["q90"] for L, n in CELLS]
        verdict = "favored" if all(above) else "refuted" if all(inside) else "undecided"
        md += ["### Voynich", "", "| Size | Reference | Words | S | Null q10-q90 | Null q99 | Above q99 | Inside 80% |",
               "|---|---|---:|---:|---|---:|---|---|"]
        for (L, n), a, i in zip(CELLS, above, inside):
            d = q[L, n]; r = R[key(("voynich", L, 0, n))]
            md.append(f"| {L} | {n} | {r['words']:,} | {r['S']:.3f} | {d['q10']:.3f} to {d['q90']:.3f} | {d['q99']:.3f} | "
                      f"{'yes' if a else 'no'} | {'yes' if i else 'no'} |")
    else:
        verdict = "control-failed"
        md.append("The Voynich is not scored.")
    md += ["", f"Verdict: **{verdict}**"]
    (out / "t523.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    summary = dict(null={f"{L}_{n}": d for (L, n), d in q.items()}, generators={f"{g}_{L}_{n}": v for (g, L, n), v in vals.items()},
                   relabeled={k: R[k]["S"] for k in R if k.startswith("rel")}, held_out=held, voynich=voynich,
                   control1=bool(c1), control2=bool(c2), verdict=verdict)
    (out / "t523.json").write_text(json.dumps(summary, indent=1) + "\n")
