"""T1806: build the sealed blind-decode benchmark. Plan: results/t1806/plan.md. Nothing printed holds plaintext.
Usage: PYTHONHASHSEED=0 python3.14 -B -s t1806_bench.py REPO BIBLES DL DATA PHASE [NAME]
  control latin900|pliny900   the plaintext swap against a stored text
  gen NAME                    one cipher (fresh1-3 generated; t535, pliny from stored records)
  noise                       the noisy copies of all five"""
import collections, csv, hashlib, json, os, random, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
OUTRES = RES / "t1806"
NWORDS, LETTERS, WINDOW = 23000, 56000, 40
FRESH = {"fresh1": ((8, 11), 1806), "fresh2": ((12, 19), 1807), "fresh3": ((33, 37), 1808)}
STORED = {"t535": RES / "t587/t535_B_units.jsonl", "pliny": RES / "t814/units/t580_pliny_B.jsonl"}
NAMES = tuple(FRESH) + tuple(STORED)
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(lines):
    return "".join(json.dumps(ln, separators=(",", ":")) + "\n" for ln in lines)


def cut(lines, n=NWORDS):
    out = []
    for ln in lines:
        if n <= 0: break
        out.append(ln[:n]); n -= len(ln)
    return out


def write_cipher(data, name, lines):
    lines = cut(lines)
    (data / "sealed").mkdir(parents=True, exist_ok=True); (data / "cipher").mkdir(exist_ok=True)
    (data / "sealed" / f"{name}.units.jsonl").write_text(dump(lines))
    (data / "sealed" / f"{name}.plain.txt").write_text("".join(u[2] for ln in lines for w in ln for u in w))
    (data / "cipher" / f"{name}.txt").write_text("".join(" ".join("".join(u[1] for u in w) for w in ln) + "\n" for ln in lines))
    return lines


def generator(repo, bib, dl, work):
    """T814's generator module, which wraps T580's without editing it."""
    work.mkdir(parents=True, exist_ok=True); (work / "grid").mkdir(exist_ok=True)
    sys.argv = ["t814_gen.py", str(repo), str(bib), str(HERE), str(dl), str(work), str(dl), "t580"]
    sys.path.insert(0, str(HERE))
    import t814_gen as T
    import mx
    mx.setup(str(repo), str(dl)); T.Q.DL = dl
    T.G.setup(work); T.G.E.place = T.wrap(T.G.E.place)
    return T


def make(T, raw, seed):
    """One T580 x .25, p_h .05 cipher of the first LETTERS letters of raw, with its unit records."""
    assert len(raw) >= LETTERS
    M = T.M
    M.U.UNITS["Latin"] = T.Q.units(raw[:LETTERS]); M.DESKS.clear(); M.R.step.cache_clear()
    X, truth = T.G.make(.25, "B", .05, seed)
    rec = T.records(X)
    letters = "".join(u[2] for ln in rec for w in ln for u in w)
    assert raw.startswith(letters), "unit letters are not the plaintext's prefix"
    return X, truth, rec


def raws(T):
    bible = T.Q.cipher_letters(T.Q.vx.bible("Latin"))
    return bible, T.Q.cipher_letters(T.pliny_books(20, 27))


def windows_found(plain, refs):
    mine = collections.Counter(plain[i:i + WINDOW] for i in range(len(plain) - WINDOW + 1))
    found = set()
    for r in refs:
        found.update(w for i in range(len(r) - WINDOW + 1) if (w := r[i:i + WINDOW]) in mine)
    return sum(mine[w] for w in found) / sum(mine.values())


def control(T, which):
    bible, pliny = raws(T)
    if which == "latin900":
        assert T.Q.units(bible[:LETTERS]) == T.M.U.UNITS["Latin"], "stock units differ"
        X, _, _ = make(T, bible, 900)
        mine, stored = T.F.dump(X), RES / "t580/B_seed900.lines.jsonl"
    else:
        _, _, rec = make(T, pliny, 900)
        mine, stored = dump(rec), STORED["pliny"]
    got = hashlib.sha256(mine.encode()).hexdigest()
    row = dict(control=which, stored=str(stored.relative_to(HERE.parent)), sha256=got, stored_sha256=sha(stored), identical=got == sha(stored))
    print(json.dumps(row), flush=True)
    return row["identical"]


def gen_fresh(T, name, data):
    (first, last), seed = FRESH[name]
    raw = T.Q.cipher_letters(T.pliny_books(first, last))
    X, truth, rec = make(T, raw, seed)
    E, job = T.G.E, ("t572", 3, "B", .05, seed)
    checks = None
    ds = E.M.desks("revise", "B", E.RATE, seed)[0]
    checks = dict(recovered=E.read(X, truth, job, ds), bar=E.BAR, **E.checks(job, ds))
    sound = checks["recovered"] >= E.BAR and not (checks["shared"] or checks["edges_changed"] or checks["over_cap"])
    words = sum(map(len, rec))
    lines = write_cipher(data, name, rec)
    plain = (data / "sealed" / f"{name}.plain.txt").read_text()
    bible, pliny = raws(T)
    row = dict(name=name, books=f"{first}-{last}", seed=seed, words_generated=words, words=sum(map(len, lines)), lines=len(lines),
               units=sum(len(w) for ln in lines for w in ln), letters=len(plain), sound=sound, **checks,
               window_share=windows_found(plain, (bible, pliny[:LETTERS])))
    (data / "sealed" / f"{name}.gen.json").write_text(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return sound and row["window_share"] < .01


def gen_stored(name, data):
    lines = write_cipher(data, name, [json.loads(x) for x in STORED[name].read_text().splitlines()])
    row = dict(name=name, words=sum(map(len, lines)), lines=len(lines), units=sum(len(w) for ln in lines for w in ln),
               letters=len((data / "sealed" / f"{name}.plain.txt").read_text()))
    (data / "sealed" / f"{name}.gen.json").write_text(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return True


def rates(dl):
    """Space rates per Currier B word slot; only the language, space and inner columns are read."""
    c = collections.Counter()
    with open(dl / "t1802_consensus/consensus.tsv", encoding="utf-8", newline="") as f:
        rows = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        head = next(rows)
        lang, space, inner = (head.index(k) for k in ("language", "space", "inner"))
        for r in rows:
            if r[lang] != "B": continue
            c["words"] += 1; c["space_" + r[space]] += 1
            for item in filter(None, r[inner].split(";")):
                c["inner_" + item.rsplit(":", 1)[1]] += 1
    with open(RES / "t1802/counts.csv", newline="") as f:
        stored = next(r for r in csv.DictReader(f) if (r["section"], r["language"]) == ("all", "B"))
    keys = ("words", "space_some", "space_doubtful", "inner_some", "inner_doubtful")
    assert all(c[k] == int(stored[k]) for k in keys), "consensus counts differ from results/t1802/counts.csv"
    out = {k: c[k] for k in keys}
    out.update(p_some=c["space_some"] / c["words"], p_doubtful=c["space_doubtful"] / c["words"],
               p_inner=(c["inner_some"] + c["inner_doubtful"]) / c["words"])
    return out


def noisy(lines, name, p):
    """Cipher lines (lists of words) with spaces moved, and the counts of moves."""
    rnd, out, n = random.Random(f"1806-noise-{name}"), [], collections.Counter()
    for ln in lines:
        new, join = [], False
        for i, w in enumerate(ln):
            parts = [w]
            glyphs = GLYPH.findall(w)
            assert "".join(glyphs) == w
            n["slots"] += 1
            if len(glyphs) > 1 and rnd.random() < p["p_inner"]:
                k = rnd.randrange(1, len(glyphs))
                parts = ["".join(glyphs[:k]), "".join(glyphs[k:])]; n["inner_added"] += 1
            if join: new[-1] += parts.pop(0)
            new += parts; join = False
            if i < len(ln) - 1:
                n["spaces"] += 1
                u = rnd.random()
                if u < p["p_some"] + p["p_doubtful"]:
                    join = True; n["removed_some" if u < p["p_some"] else "removed_doubtful"] += 1
        assert "".join(new) == "".join(ln)
        out.append(new)
    return out, n


def noise(data, dl):
    p = rates(dl)
    moves = {}
    for name in NAMES:
        lines = [ln.split(" ") for ln in (data / "cipher" / f"{name}.txt").read_text().splitlines()]
        out, n = noisy(lines, name, p)
        (data / "cipher" / f"{name}_noisy.txt").write_text("".join(" ".join(ln) + "\n" for ln in out))
        moves[name] = dict(n, words_noisy=sum(map(len, out)))
    res = dict(rates=p, moves=moves)
    (data / "noise.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res), flush=True)
    return True


def main(argv):
    repo, bib, dl, data = (Path(a).resolve() for a in argv[:4])
    phase, name = argv[4], argv[5] if len(argv) > 5 else None
    assert os.environ.get("PYTHONHASHSEED") == "0"
    if phase == "noise": return noise(data, dl)
    if phase == "gen" and name in STORED: return gen_stored(name, data)
    T = generator(repo, bib, dl, data / "work" / (name or phase))
    return control(T, name) if phase == "control" else gen_fresh(T, name, data)


if __name__ == "__main__":
    try:
        ok = main(sys.argv[1:])
    except Exception as e:  # a traceback could quote plaintext
        frames, tb = [], e.__traceback__
        while tb:
            frames.append(f"{Path(tb.tb_frame.f_code.co_filename).name}:{tb.tb_lineno}"); tb = tb.tb_next
        print(f"error {type(e).__name__} at {' '.join(frames)}", file=sys.stderr)
        sys.exit(1)
    sys.exit(0 if ok else 3)
