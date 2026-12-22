"""T536: T533's scribe on other plaintexts. Plan: results/t536/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t536_other_plaintexts.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, html, json, multiprocessing, os, random, re, statistics, sys, unicodedata
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t533_edge_card as K  # noqa: E402

M, E, S8, C, P, T8, vx = K.M, K.E, K.S8, K.C, K.P, K.T8, K.S8.vx
H, REV, SEEDS, LETTERS = .4, K.R_REV, range(620, 625), 56000
REGISTERED, EXPLORATORY = ("italian", "pliny"), ("pliny20",)
NAME = {"bible": "Latin Bible", "italian": "Italian Bible", "pliny": "Pliny", "pliny20": "Pliny 20 (exploratory)"}
ALPHABET = set("abcdefghilmnopqrstuvxyz")
TEXTS, MODELS = {}, {}


def runs(s):
    """Lowercased letter runs, as vx.bible cuts a verse."""
    return "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in unicodedata.normalize("NFC", s.lower())).split()


def cipher_letters(words):
    return "".join(c for c in M.N.cipher.clean_line(" ".join(words)) if c in "abcdefghijklmnopqrstuvwxyz")


def pliny(book=None):
    s = (DL / "pliny/phi0978.phi001.perseus-lat2.xml").read_text(encoding="utf-8")
    s = s[s.find(f'<div type="textpart" subtype="book" n="{book}">' if book else "<body"):]
    for tag in ("note", "bibl", "head"):
        s = re.sub(rf"<{tag}\b[^>]*/>", " ", s); s = re.sub(rf"<{tag}\b.*?</{tag}>", " ", s, flags=re.S)
    s = re.sub(r"</?hi\b[^>]*>", "", s)
    return runs(html.unescape(re.sub(r"<[^>]+>", " ", s)))


def regimen():
    d, out = DL / "regimen", []
    for p in (d / "pages.txt").read_text().split():
        for blk in re.findall(r"<p>(.*?)</p>", (d / p).read_text(encoding="latin-1"), flags=re.S | re.I):
            out += runs(html.unescape(re.sub(r"<[^>]+>", " ", blk)))
    return out


def model(words):
    """The reader's letter counts, from text kept apart from the plaintext."""
    s = M.N.cipher.clean_line(" ".join(words)).replace(" ", "").translate(M.F.NORM)
    tri = collections.Counter(s[i:i + 3] for i in range(len(s) - 2)); bi = collections.Counter()
    for k, v in tri.items(): bi[k[:2]] += v
    quad, ctx3 = collections.Counter(s[i:i + 4] for i in range(len(s) - 3)), collections.Counter()
    for k, v in quad.items(): ctx3[k[:3]] += v
    return tri, bi, len(set(s)), quad, ctx3


def units(s):
    random.seed(M.N.SEED); return M.N.cipher.respace_plaintext(s)


def use_text(name):
    lang = "Italian" if name == "italian" else "Latin"
    M.U.UNITS["Latin"] = TEXTS[name]
    M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3 = MODELS[lang]
    M.R.step.cache_clear(); M.DESKS.clear()


def read_job(job):
    name, L, seed = job
    use_text(name)
    T, x = K.made(L, H, REV, seed)
    if seed == SEEDS[0]:
        (OUT / f"{name}_{L}_seed{seed}.lines.jsonl").write_text(M.F.dump(T))
        (OUT / f"{name}_{L}_seed{seed}.layout.json").write_text(E.P.layout(T))
    return job, x


def score_job(job):
    name, L, seed = job
    use_text(name)
    T = K.text(L, H, REV, seed)[0]
    x = K.measure(T)
    x["misses"] = M.T448.misses(x["t448"], V[L]["t448"])
    x["slot"] = S8.score(S8.words_of(S8.lines_of(M.F.dump(T)))[:len(VOY[L])])
    return job, x


def key(job): return "|".join(map(str, job))


V, VOY = {}, {}

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    DL = Path(sys.argv[4]).resolve()
    M.R.setup(); C.hook(); M.F.place = P.place; M.Desk.use = K.use
    OUT = M.U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent; M.OUT = OUT
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, T8.edits, E.EDGE = True, E.edits, True
    res = {}
    md = ["## T536 controls", ""]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def save(): (OUT / "t536.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict); sys.exit()

    raw = {"bible": vx.bible("Latin"), "italian": vx.bible("Italian"), "pliny": pliny(), "pliny20": pliny(20), "regimen": regimen()}
    full = {n: cipher_letters(w) for n, w in raw.items()}
    assert all(set(s) <= ALPHABET for s in full.values())
    say("### Plaintexts", "", "| Plaintext | Letters available | Used | First 200 letters |", "|---|---:|---:|---|",
        *(f"| {NAME.get(n, 'Regimen Salernitanum')} | {len(s):,} | " + (f"{LETTERS:,}" if len(s) >= LETTERS else "none (too short)")
          + f" | `{s[:200]}` |" for n, s in full.items()))
    res["letters"] = {n: len(s) for n, s in full.items()}
    assert len(full["regimen"]) < LETTERS
    TEXTS.update({n: units(full[n][:LETTERS]) for n in NAME})
    assert TEXTS["bible"] == M.U.UNITS["Latin"]
    MODELS.update(Latin=(M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3), Italian=model(raw["italian"][20000:]))
    assert model(raw["bible"][20000:]) == MODELS["Latin"]

    say("", "### 1. T533's Latin Bible seed 600 reproduced", "", "| Section | Lines | Layout | Reader |", "|---|---|---|---:|")
    ok = True
    for L in "BA":
        use_text("bible")
        T, x = K.made(L, H, REV, 600)
        old = RES / "t533" / f"{L}_seed600"
        same = [M.F.dump(T) == Path(f"{old}.lines.jsonl").read_text(), E.P.layout(T) == Path(f"{old}.layout.json").read_text()]
        ok &= all(same); res.setdefault("reproduced", {})[L] = same
        say(f"| {L} | " + " | ".join("byte-identical" if s else "DIFFERS" for s in same) + f" | {x['recovered']:.2%} |")
    if not ok: stop("control-failed")

    say("", "### T518's own controls", "")
    res["slot_controls"] = S8.controls()
    say(*S8.md[1:])
    if not res["slot_controls"]: stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)

    def jobs(f, js):
        for j, x in pool.imap_unordered(f, js, 1):
            res.setdefault("runs", {}).setdefault(key(j), {}).update(x); save()
            print(f.__name__, j, {k: x[k] for k in ("recovered", "near", "misses", "shared", "edges_changed") if k in x}, file=sys.stderr, flush=True)

    js = [(n, L, i) for n in (*REGISTERED, *EXPLORATORY) for L in "BA" for i in SEEDS]
    jobs(read_job, js)
    R = res["runs"]
    say("", "### 2. Reader and tables, every text", "",
        "| Plaintext | Section | Seed | Recovered | Shared spellings | Entries with an edge changed |", "|---|---|---:|---:|---:|---:|",
        *(f"| {NAME[n]} | {L} | {i} | {(x := R[key((n, L, i))])['recovered']:.2%} | {x['shared']} | {x['edges_changed']} |" for n, L, i in js))
    bad = [j for j in js if R[key(j)]["recovered"] < .99 or R[key(j)]["shared"] or R[key(j)]["edges_changed"]]
    res["bad"] = bad
    say("", f"Texts failing: {bad or 'none'}")
    if any(j[0] in REGISTERED for j in bad): stop("control-failed")

    V.update({L: K.measure(M.U.V[L]) for L in "AB"})
    VOY.update({L: list(S8.SC.words(S8.SC.structure(L))) for L in "AB"})
    for L in "AB": V[L]["slot"] = S8.score(VOY[L])
    res["voynich"] = V
    jobs(score_job, [j for j in js if j not in bad])

    med = {n: {L: statistics.median(len(R[key((n, L, i))]["misses"]) for i in SEEDS) for L in "BA"}
           for n in (*REGISTERED, *EXPLORATORY) if not any(j[0] == n for j in bad)}
    res["median_misses"] = med
    if any(med[n]["B"] >= 5 for n in REGISTERED): stop("refuted")
    stop("undecided")  # the herbal text is too short, so "every plaintext" cannot be met
